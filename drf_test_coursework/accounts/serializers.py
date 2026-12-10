from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import PatientProfile


class RegisterSerializer(serializers.ModelSerializer):
    """Регистрация нового пациента: создаёт User и сразу его профиль."""
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, label=_('Повтор пароля'))
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    birth_date = serializers.DateField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'password', 'password2',
                  'first_name', 'last_name', 'email', 'phone', 'birth_date']
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
        }

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password2': _('Пароли не совпадают.')})

        # стандартные проверки Django: пароль не слишком простой, не похож на логин и т.д.
        temp_user = User(username=attrs.get('username'), email=attrs.get('email', ''),
                         first_name=attrs.get('first_name', ''), last_name=attrs.get('last_name', ''))
        try:
            validate_password(attrs['password'], user=temp_user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({'password': list(error.messages)})
        return attrs

    def create(self, validated_data):
        # эти поля не относятся к модели User - забираем их отдельно
        validated_data.pop('password2')
        phone = validated_data.pop('phone', '')
        birth_date = validated_data.pop('birth_date', None)

        # create_user сам хеширует пароль
        user = User.objects.create_user(**validated_data)
        PatientProfile.objects.create(user=user, phone=phone, birth_date=birth_date)
        return user


class MeSerializer(serializers.ModelSerializer):
    """
    Личный кабинет: данные текущего пользователя.
    Поля телефона и даты рождения лежат в профиле, поэтому указываем source.
    """
    phone = serializers.CharField(source='profile.phone', max_length=20, required=False, allow_blank=True)
    birth_date = serializers.DateField(source='profile.birth_date', required=False, allow_null=True)
    # названия групп - чтобы клиент мог показать роль сотрудника
    groups = serializers.SlugRelatedField(many=True, read_only=True, slug_field='name')

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email',
                  'phone', 'birth_date', 'is_staff', 'groups']
        read_only_fields = ['id', 'username', 'is_staff', 'groups']

    def update(self, instance, validated_data):
        # данные профиля приходят вложенным словарём {'profile': {...}}
        profile_data = validated_data.pop('profile', {})

        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()

        profile = instance.profile
        for field, value in profile_data.items():
            setattr(profile, field, value)
        profile.save()
        return instance


class PatientSerializer(serializers.ModelSerializer):
    """Пациент в списке для администратора."""
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    full_name = serializers.CharField(read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    date_joined = serializers.DateTimeField(source='user.date_joined', read_only=True)
    # считается во view через annotate
    appointments_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = PatientProfile
        fields = ['id', 'user_id', 'username', 'full_name', 'email', 'phone',
                  'birth_date', 'date_joined', 'appointments_count']

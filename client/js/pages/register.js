/**
 * Регистрация пациента. После успешной регистрации сразу входим и открываем кабинет.
 */
import { register } from '../auth.js';
import { initPage } from '../components/layout.js';
import { setFlash } from '../components/notify.js';
import { t } from '../i18n.js';
import { clearFormErrors, showFormErrors } from '../utils.js';

initPage();

const form = document.getElementById('register-form');

form.addEventListener('submit', async event => {
    event.preventDefault();
    clearFormErrors(form);

    // собираем все поля формы в объект { username: '...', password: '...', ... }
    const data = Object.fromEntries(new FormData(form));
    if (!data.birth_date) data.birth_date = null;  // пустую дату сервер не примет как строку

    // простая проверка до отправки на сервер
    if (data.password !== data.password2) {
        showFormErrors(form, { data: { password2: [t('Пароли не совпадают.')] } });
        return;
    }

    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
        await register(data);
        setFlash(t('Регистрация прошла успешно! Теперь можно записаться на приём.'));
        window.location.href = 'cabinet.html';
    } catch (error) {
        showFormErrors(form, error);
        button.disabled = false;
    }
});

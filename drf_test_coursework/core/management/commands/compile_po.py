"""
Сборка переводов: locale/<язык>/LC_MESSAGES/django.po  ->  django.mo

Стандартная команда compilemessages требует программу GNU gettext (msgfmt),
которой на Windows обычно нет. Эта команда делает то же самое на чистом Python.

Использование:
    python manage.py compile_po

После правки .po-файлов команду нужно запустить ещё раз и перезапустить сервер.
"""
import ast
import struct

from django.conf import settings
from django.core.management.base import BaseCommand


def read_po(path):
    """
    Читает .po-файл и возвращает словарь {msgid: msgstr}.

    Записи в файле разделяются пустой строкой. Пропускаем пустые переводы
    и записи с пометкой fuzzy (так же делает msgfmt).
    Для множественного числа (msgid_plural) ключ и перевод хранятся так же,
    как в формате .mo: части склеены через символ \\0.
    """
    messages = {}
    entry = {}       # текущая запись: msgid, msgid_plural, msgstr[0], msgstr[1] ...
    section = None   # куда дописывать строки-продолжения "..."
    fuzzy = False

    def save():
        if 'msgid' not in entry or fuzzy:
            return
        if 'msgid_plural' in entry:
            forms = [entry[key] for key in sorted(k for k in entry if k.startswith('msgstr['))]
            if forms and all(forms):
                messages[entry['msgid'] + '\0' + entry['msgid_plural']] = '\0'.join(forms)
        elif entry.get('msgstr'):
            messages[entry['msgid']] = entry['msgstr']

    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()

        if not line:
            # пустая строка - конец записи
            save()
            entry, section, fuzzy = {}, None, False
        elif line.startswith('#,') and 'fuzzy' in line:
            fuzzy = True
        elif line.startswith('#'):
            continue                                   # обычный комментарий
        elif line.startswith('"'):
            entry[section] += ast.literal_eval(line)   # продолжение длинной строки
        else:
            # строки вида: msgid "..."  /  msgid_plural "..."  /  msgstr "..."  /  msgstr[0] "..."
            section, text = line.split(' ', 1)
            entry[section] = ast.literal_eval(text)

    save()
    return messages


def write_mo(messages, path):
    """
    Записывает словарь переводов в бинарный формат .mo (формат GNU gettext):
    заголовок, таблица оригиналов, таблица переводов, затем сами строки.
    """
    keys = sorted(messages)
    ids = strs = b''
    offsets = []
    for key in keys:
        key_bytes, value_bytes = key.encode('utf-8'), messages[key].encode('utf-8')
        offsets.append((len(ids), len(key_bytes), len(strs), len(value_bytes)))
        ids += key_bytes + b'\0'
        strs += value_bytes + b'\0'

    header_size = 7 * 4
    keys_start = header_size + 16 * len(keys)     # после двух таблиц по 8 байт на строку
    values_start = keys_start + len(ids)

    key_table, value_table = [], []
    for id_offset, id_length, str_offset, str_length in offsets:
        key_table += [id_length, keys_start + id_offset]
        value_table += [str_length, values_start + str_offset]

    output = struct.pack('<7I', 0x950412de, 0, len(keys), header_size, header_size + 8 * len(keys), 0, 0)
    output += struct.pack(f'<{len(key_table + value_table)}I', *(key_table + value_table))
    output += ids + strs
    path.write_bytes(output)


class Command(BaseCommand):
    help = 'Собирает файлы переводов .po в .mo без установки GNU gettext'

    def handle(self, *args, **options):
        for locale_dir in settings.LOCALE_PATHS:
            for po_file in sorted(locale_dir.glob('*/LC_MESSAGES/django.po')):
                messages = read_po(po_file)
                mo_file = po_file.with_suffix('.mo')
                write_mo(messages, mo_file)
                language = po_file.parent.parent.name
                # минус 1 - служебная запись с пустым msgid (заголовок файла)
                self.stdout.write(f'{language}: {len(messages) - 1} переводов -> {mo_file.name}')
        self.stdout.write(self.style.SUCCESS('Готово'))

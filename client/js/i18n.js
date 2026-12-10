/**
 * Мультиязычность клиента: русский, узбекский и английский.
 *
 * Работает так же, как переводы в Django (locale/uz/LC_MESSAGES/django.po):
 *  - в коде пишем русский текст:          t('Главная')
 *  - перевод ищется в словаре языка:      js/locale/uz.js -> 'Bosh sahifa'
 *  - если перевода нет - остаётся русский текст
 *
 * В HTML переводимый текст помечаем атрибутом data-i18n (как {% translate %} в шаблонах):
 *     <h1 data-i18n>Врачи клиники</h1>
 *     <input data-i18n-placeholder placeholder="Поиск по фамилии">
 *
 * Выбранный язык хранится в localStorage и отправляется на сервер
 * в заголовке Accept-Language - поэтому ошибки от API приходят на том же языке.
 */
import en from './locale/en.js';
import uz from './locale/uz.js';

const LANGUAGE_KEY = 'clinic_language';

export const LANGUAGES = [
    { code: 'ru', label: 'RU' },
    { code: 'uz', label: 'UZ' },
    { code: 'en', label: 'EN' },
];

// словаря для русского нет: тексты в коде уже на русском
const DICTIONARIES = { uz, en };

// формат дат для каждого языка (используется в utils.formatDate; узбекские даты utils собирает сам)
const DATE_LOCALES = { ru: 'ru-RU', uz: 'uz-Latn-UZ', en: 'en-GB' };

/** Склонение русских слов: plural(3, 'отзыв', 'отзыва', 'отзывов') -> 'отзыва' */
export function plural(n, one, few, many) {
    const mod10 = n % 10;
    const mod100 = n % 100;
    if (mod10 === 1 && mod100 !== 11) return one;
    if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
    return many;
}

/** Текущий язык: сохранённый пользователем или русский по умолчанию */
export function getLanguage() {
    const saved = localStorage.getItem(LANGUAGE_KEY);
    return LANGUAGES.some(language => language.code === saved) ? saved : 'ru';
}

/** Сменить язык и перерисовать страницу */
export function setLanguage(code) {
    localStorage.setItem(LANGUAGE_KEY, code);
    window.location.reload();
}

export function getDateLocale() {
    return DATE_LOCALES[getLanguage()];
}

/**
 * Перевод строки.
 * t('Здравствуйте, {name}!', { name: 'Анна' }) -> 'Salom, Анна!'
 */
export function t(text, params = {}) {
    const dictionary = DICTIONARIES[getLanguage()] || {};
    let result = dictionary[text] ?? text;

    for (const [key, value] of Object.entries(params)) {
        result = result.replaceAll(`{${key}}`, value);
    }
    return result;
}

/**
 * Число со словом в правильной форме.
 * tCount(5, 'врач', 'врача', 'врачей') -> '5 врачей' / '5 ta shifokor' / '5 doctors'
 *
 * В словаре ключ - три русские формы через «|», значение - [одна штука, много]:
 *     'врач|врача|врачей': ['doctor', 'doctors']
 */
export function tCount(n, one, few, many) {
    const forms = (DICTIONARIES[getLanguage()] || {})[`${one}|${few}|${many}`];
    if (!forms) {
        return `${n} ${plural(n, one, few, many)}`;   // русский язык
    }
    return `${n} ${n === 1 ? forms[0] : forms[1] ?? forms[0]}`;
}

/** Нормализуем текст из HTML: убираем переносы строк и лишние пробелы */
function cleanText(text) {
    return text.trim().replace(/\s+/g, ' ');
}

/**
 * Перевести все помеченные элементы страницы.
 * Исходный русский текст сохраняется в data-i18n, чтобы его всегда можно было найти в словаре.
 */
export function translatePage() {
    document.documentElement.lang = getLanguage();

    document.querySelectorAll('[data-i18n]').forEach(element => {
        if (!element.dataset.i18n) {
            element.dataset.i18n = cleanText(element.textContent);
        }
        element.textContent = t(element.dataset.i18n);
    });

    document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
        if (!element.dataset.i18nPlaceholder) {
            element.dataset.i18nPlaceholder = element.placeholder;
        }
        element.placeholder = t(element.dataset.i18nPlaceholder);
    });
}

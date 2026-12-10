/**
 * Небольшие вспомогательные функции, которые нужны на разных страницах.
 */
import { getDateLocale, getLanguage } from './i18n.js';

/**
 * Экранирование текста перед вставкой в innerHTML.
 * Без этого пациент мог бы написать в отзыве <script> и он бы выполнился у других (XSS).
 */
export function escapeHtml(text) {
    return String(text ?? '')
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')
        .replaceAll('>', '&gt;')
        .replaceAll('"', '&quot;')
        .replaceAll("'", '&#39;');
}

// Узбекские названия месяцев и дней недели задаём сами:
// во многих браузерах нет узбекских данных для toLocaleDateString, и дата выглядит как «M12 18».
const UZ_MONTHS = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun',
    'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'];
const UZ_WEEKDAYS = ['Ya', 'Du', 'Se', 'Ch', 'Pa', 'Ju', 'Sh'];  // с воскресенья, как getDay()

/** '2026-12-15' -> '15 декабря 2026' / '15-dekabr, 2026' / '15 December 2026' */
export function formatDate(isoDate) {
    if (!isoDate) return '';
    const date = new Date(isoDate + 'T00:00:00');
    if (getLanguage() === 'uz') {
        return `${date.getDate()}-${UZ_MONTHS[date.getMonth()]}, ${date.getFullYear()}`;
    }
    return date.toLocaleDateString(getDateLocale(), { day: 'numeric', month: 'long', year: 'numeric' });
}

/** '2026-12-15' -> 'вт, 15 декабря' / 'Se, 15-dekabr' / 'Tue, 15 December' */
export function formatDateShort(isoDate) {
    const date = new Date(isoDate + 'T00:00:00');
    if (getLanguage() === 'uz') {
        return `${UZ_WEEKDAYS[date.getDay()]}, ${date.getDate()}-${UZ_MONTHS[date.getMonth()]}`;
    }
    return date.toLocaleDateString(getDateLocale(), { weekday: 'short', day: 'numeric', month: 'long' });
}

/** Дата в формате YYYY-MM-DD (для <input type="date">) по местному времени */
export function toIsoDate(date) {
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${date.getFullYear()}-${month}-${day}`;
}

/** Параметр из адресной строки: getParam('doctor') для booking.html?doctor=3 */
export function getParam(name) {
    return new URLSearchParams(window.location.search).get(name);
}

/** Звёзды рейтинга: 4 -> ★★★★☆ */
export function starsHtml(rating) {
    const full = Math.round(rating || 0);
    return `<span class="stars">${'★'.repeat(full)}<span class="stars-empty">${'★'.repeat(5 - full)}</span></span>`;
}

/**
 * Показать ошибки сервера под полями формы.
 * DRF отвечает {"time": ["Это время уже занято"]} - ищем в форме поле name="time".
 * Ошибки, для которых поля нет, показываем общим блоком .alert-error.
 */
export function showFormErrors(form, error) {
    clearFormErrors(form);
    const data = error.data && typeof error.data === 'object' ? error.data : {};
    const general = [];

    for (const [field, messages] of Object.entries(data)) {
        const text = [].concat(messages).join(' ');
        const input = form.querySelector(`[name="${field}"]`);
        if (input && input.closest('.field')) {
            const wrapper = input.closest('.field');
            wrapper.classList.add('invalid');
            wrapper.insertAdjacentHTML('beforeend', `<small class="field-error">${escapeHtml(text)}</small>`);
        } else {
            general.push(text);
        }
    }

    // если ошибок по полям нет вообще - показываем текст самой ошибки
    if (!Object.keys(data).length) general.push(error.message);

    if (general.length) {
        form.insertAdjacentHTML('afterbegin',
            `<div class="alert alert-error">${escapeHtml(general.join(' '))}</div>`);
    }
}

export function clearFormErrors(form) {
    form.querySelectorAll('.field-error, .alert-error').forEach(el => el.remove());
    form.querySelectorAll('.field.invalid').forEach(el => el.classList.remove('invalid'));
}

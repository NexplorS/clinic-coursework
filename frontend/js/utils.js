/**
 * Небольшие вспомогательные функции, которые нужны на разных страницах.
 */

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

/** '2026-12-15' -> '15 декабря 2026' */
export function formatDate(isoDate) {
    if (!isoDate) return '';
    const date = new Date(isoDate + 'T00:00:00');
    return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' });
}

/** '2026-12-15' -> 'пн, 15 декабря' */
export function formatDateShort(isoDate) {
    const date = new Date(isoDate + 'T00:00:00');
    return date.toLocaleDateString('ru-RU', { weekday: 'short', day: 'numeric', month: 'long' });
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

/** Склонение слов: plural(3, 'отзыв', 'отзыва', 'отзывов') -> 'отзыва' */
export function plural(n, one, few, many) {
    const mod10 = n % 10;
    const mod100 = n % 100;
    if (mod10 === 1 && mod100 !== 11) return one;
    if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
    return many;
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

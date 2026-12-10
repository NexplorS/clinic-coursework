/**
 * Светлая и тёмная тема (как в проекте AutoSalon).
 * Выбор запоминается в localStorage, цвета меняются через CSS-переменные (body.dark-theme).
 */
import { t } from '../i18n.js';

const THEME_KEY = 'clinic_theme';

function isDark() {
    return document.body.classList.contains('dark-theme');
}

/** Включить сохранённую тему - вызывается при загрузке каждой страницы */
export function applySavedTheme() {
    if (localStorage.getItem(THEME_KEY) === 'dark') {
        document.body.classList.add('dark-theme');
    }
}

/** Кнопка ☾ / ☀ для шапки */
export function themeButtonHtml() {
    const title = isDark() ? t('Светлая тема') : t('Тёмная тема');
    return `<button class="theme-button" id="theme-btn" type="button" title="${title}" aria-label="${title}">${isDark() ? '☀' : '☾'}</button>`;
}

export function enableThemeButton(button) {
    button.addEventListener('click', () => {
        document.body.classList.toggle('dark-theme');
        localStorage.setItem(THEME_KEY, isDark() ? 'dark' : 'light');

        const title = isDark() ? t('Светлая тема') : t('Тёмная тема');
        button.textContent = isDark() ? '☀' : '☾';
        button.title = title;
        button.setAttribute('aria-label', title);
    });
}

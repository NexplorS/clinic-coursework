/**
 * Шапка сайта: логотип, меню, выбор языка, тема и блок пользователя.
 * Меню одно на все страницы, активный пункт подсвечивается автоматически.
 */
import { CLINIC_NAME } from '../config.js';
import { currentUser, isLoggedIn, logout } from '../auth.js';
import { getLanguage, LANGUAGES, setLanguage, t } from '../i18n.js';
import { escapeHtml } from '../utils.js';
import { enableThemeButton, themeButtonHtml } from './theme.js';

const LINKS = [
    { href: '/', text: 'Главная' },
    { href: '/doctors/', text: 'Врачи' },
    { href: '/booking/', text: 'Записаться' },
    { href: '/events/', text: 'События' },
    { href: '/promotions/', text: 'Акции' },
    { href: '/album/', text: 'Альбом' },
];

/** Адрес текущей страницы, например '/doctors/' (маршруты страниц - в drf_test_coursework/clinic/urls.py) */
function currentPage() {
    return window.location.pathname;
}

/** Выпадающий список RU / UZ / EN (как в шапке проекта AutoSalon) */
function languageSelect() {
    const options = LANGUAGES
        .map(({ code, label }) => `<option value="${code}" ${code === getLanguage() ? 'selected' : ''}>${label}</option>`)
        .join('');
    return `<select class="language-select" id="language-select" aria-label="${t('Язык')}">${options}</select>`;
}

function userBlock() {
    if (!isLoggedIn()) {
        return `
            <a class="btn btn-outline btn-small" href="/login/">${t('Вход')}</a>
            <a class="btn btn-small" href="/register/">${t('Регистрация')}</a>`;
    }

    const user = currentUser();
    const name = user ? (user.first_name || user.username) : t('Кабинет');
    return `
        <a class="btn btn-outline btn-small" href="/cabinet/">👤 ${escapeHtml(name)}</a>
        <button class="btn btn-danger btn-small" id="logout-btn" type="button">${t('Выйти')}</button>`;
}

export function renderHeader() {
    const header = document.getElementById('header');
    const page = currentPage();

    const links = LINKS
        .map(link => `<a href="${link.href}" class="${link.href === page ? 'active' : ''}">${t(link.text)}</a>`)
        .join('');

    header.className = 'site-header';
    header.innerHTML = `
        <div class="container">
            <a class="logo" href="/"><span class="logo-mark">✚</span>${t(CLINIC_NAME)}</a>
            <button class="menu-toggle" type="button" aria-label="${t('Меню')}">☰</button>
            <nav class="nav">${links}</nav>
            <div class="header-tools">${languageSelect()}${themeButtonHtml()}</div>
            <div class="header-user">${userBlock()}</div>
        </div>`;

    // кнопка меню на телефоне
    header.querySelector('.menu-toggle').addEventListener('click', () => header.classList.toggle('open'));

    // смена языка - страница перезагружается и рисуется на новом языке
    header.querySelector('#language-select').addEventListener('change', event => setLanguage(event.target.value));

    enableThemeButton(header.querySelector('#theme-btn'));

    const logoutButton = header.querySelector('#logout-btn');
    if (logoutButton) {
        logoutButton.addEventListener('click', logout);
    }
}

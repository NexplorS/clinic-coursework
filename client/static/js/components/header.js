/**
 * Боковое меню сайта (чёрная панель слева): логотип, ссылки на страницы,
 * блок пользователя, выбор языка и тема.
 * Меню одно на все страницы, активный пункт подсвечивается автоматически.
 * На телефоне панель превращается в полоску сверху, а ссылки прячутся под кнопку ☰.
 */
import { CLINIC_NAME } from '../config.js';
import { currentUser, isLoggedIn, logout } from '../auth.js';
import { getLanguage, LANGUAGES, setLanguage, t } from '../i18n.js';
import { escapeHtml } from '../utils.js';
import { icon } from './icons.js';
import { enableThemeButton, themeButtonHtml } from './theme.js';

const LINKS = [
    { href: '/', text: 'Главная', icon: 'home' },
    { href: '/doctors/', text: 'Врачи', icon: 'doctors' },
    { href: '/booking/', text: 'Записаться', icon: 'booking' },
    { href: '/events/', text: 'События', icon: 'events' },
    { href: '/promotions/', text: 'Акции', icon: 'promotions' },
    { href: '/album/', text: 'Альбом', icon: 'album' },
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

/** Внизу панели: гость видит «Вход» и «Регистрация», вошедший - своё имя (ссылка в кабинет) и «Выйти» */
function userBlock(page) {
    if (!isLoggedIn()) {
        return `
            <a class="btn btn-light btn-block" href="/login/">${t('Вход')}</a>
            <a class="btn btn-ghost btn-block" href="/register/">${t('Регистрация')}</a>`;
    }

    const user = currentUser();
    const name = user ? (user.first_name || user.username) : t('Кабинет');
    return `
        <a class="user-card ${page === '/cabinet/' ? 'active' : ''}" href="/cabinet/">
            <span class="avatar">${escapeHtml(name.charAt(0).toUpperCase())}</span>
            <span><strong>${escapeHtml(name)}</strong><small>${t('Личный кабинет')}</small></span>
        </a>
        <button class="btn btn-ghost btn-block btn-small" id="logout-btn" type="button">${t('Выйти')}</button>`;
}

export function renderHeader() {
    const header = document.getElementById('header');
    const page = currentPage();

    const links = LINKS
        .map(link => `
            <a href="${link.href}" class="${link.href === page ? 'active' : ''}">
                ${icon(link.icon)}<span>${t(link.text)}</span>
            </a>`)
        .join('');

    header.className = 'site-header';
    header.innerHTML = `
        <div class="sidebar-top">
            <a class="logo" href="/">${icon('logo')}<span>${t(CLINIC_NAME)}</span></a>
            <button class="menu-toggle" type="button" aria-label="${t('Меню')}">${icon('menu')}</button>
        </div>
        <nav class="nav">${links}</nav>
        <div class="sidebar-bottom">
            <div class="header-user">${userBlock(page)}</div>
            <div class="header-tools">${languageSelect()}${themeButtonHtml()}</div>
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

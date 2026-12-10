/**
 * Шапка сайта: логотип, меню и блок пользователя.
 * Меню одно на все страницы, активный пункт подсвечивается автоматически.
 */
import { CLINIC_NAME } from '../config.js';
import { currentUser, isLoggedIn, logout } from '../auth.js';
import { escapeHtml } from '../utils.js';

const LINKS = [
    { href: 'index.html', text: 'Главная' },
    { href: 'doctors.html', text: 'Врачи' },
    { href: 'booking.html', text: 'Записаться' },
    { href: 'events.html', text: 'События' },
    { href: 'promotions.html', text: 'Акции' },
    { href: 'album.html', text: 'Альбом' },
];

/** Имя текущей страницы: '/frontend/doctors.html' -> 'doctors.html' */
function currentPage() {
    return window.location.pathname.split('/').pop() || 'index.html';
}

function userBlock() {
    if (!isLoggedIn()) {
        return `
            <a class="btn btn-outline btn-small" href="login.html">Вход</a>
            <a class="btn btn-small" href="register.html">Регистрация</a>`;
    }

    const user = currentUser();
    const name = user ? (user.first_name || user.username) : 'Кабинет';
    return `
        <a class="btn btn-outline btn-small" href="cabinet.html">👤 ${escapeHtml(name)}</a>
        <button class="btn btn-danger btn-small" id="logout-btn" type="button">Выйти</button>`;
}

export function renderHeader() {
    const header = document.getElementById('header');
    const page = currentPage();

    const links = LINKS
        .map(link => `<a href="${link.href}" class="${link.href === page ? 'active' : ''}">${link.text}</a>`)
        .join('');

    header.className = 'site-header';
    header.innerHTML = `
        <div class="container">
            <a class="logo" href="index.html"><span class="logo-mark">✚</span>${CLINIC_NAME}</a>
            <button class="menu-toggle" type="button" aria-label="Меню">☰</button>
            <nav class="nav">${links}</nav>
            <div class="header-user">${userBlock()}</div>
        </div>`;

    // кнопка меню на телефоне
    header.querySelector('.menu-toggle').addEventListener('click', () => header.classList.toggle('open'));

    const logoutButton = header.querySelector('#logout-btn');
    if (logoutButton) {
        logoutButton.addEventListener('click', logout);
    }
}

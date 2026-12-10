/**
 * Общая подготовка каждой страницы:
 * шапка, подвал, сообщение с прошлой страницы и проверка входа.
 */
import { isLoggedIn } from '../auth.js';
import { renderFooter } from './footer.js';
import { renderHeader } from './header.js';
import { showFlash } from './notify.js';

/**
 * @param {object} options
 * @param {boolean} options.auth - страница только для вошедших (кабинет, запись)
 */
export function initPage({ auth = false } = {}) {
    if (auth && !isLoggedIn()) {
        redirectToLogin();
        return false;
    }

    renderHeader();
    renderFooter();
    showFlash();
    return true;
}

/** Отправить на страницу входа, а после входа вернуть обратно */
export function redirectToLogin() {
    const page = window.location.pathname.split('/').pop() + window.location.search;
    window.location.href = `login.html?next=${encodeURIComponent(page)}`;
}

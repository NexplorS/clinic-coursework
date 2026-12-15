/**
 * Общая подготовка каждой страницы:
 * тема, перевод текста страницы, шапка, подвал, сообщение с прошлой страницы и проверка входа.
 */
import { isLoggedIn } from '../auth.js';
import { CLINIC_NAME } from '../config.js';
import { t, translatePage } from '../i18n.js';
import { renderFooter } from './footer.js';
import { renderHeader } from './header.js';
import { showFlash } from './notify.js';
import { applySavedTheme } from './theme.js';

/**
 * @param {object} options
 * @param {boolean} options.auth - страница только для вошедших (кабинет, запись)
 */
export function initPage({ auth = false } = {}) {
    if (auth && !isLoggedIn()) {
        redirectToLogin();
        return false;
    }

    applySavedTheme();
    translatePage();
    // в <title> страницы лежит только её название: «Врачи» -> «Врачи — Клиника «Здоровье»»
    document.title = `${t(document.title)} — ${t(CLINIC_NAME)}`;

    renderHeader();
    renderFooter();
    showFlash();
    return true;
}

/** Отправить на страницу входа, а после входа вернуть обратно */
export function redirectToLogin() {
    const page = window.location.pathname + window.location.search;   // например /booking/?doctor=3
    window.location.href = `/login/?next=${encodeURIComponent(page)}`;
}

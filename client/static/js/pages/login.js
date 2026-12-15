/**
 * Страница входа. После входа возвращаем пользователя туда, откуда он пришёл (?next=...).
 */
import { isLoggedIn, login } from '../auth.js';
import { initPage } from '../components/layout.js';
import { setFlash } from '../components/notify.js';
import { t } from '../i18n.js';
import { clearFormErrors, getParam, showFormErrors } from '../utils.js';

/** Куда перейти после входа. Разрешаем только наши страницы, чтобы нельзя было подсунуть чужой сайт. */
function nextPage() {
    const next = getParam('next') || '';
    // подходит '/', '/cabinet/', '/booking/?doctor=3'; не подходит '//чужой-сайт.com' и 'https://...'
    return /^\/([a-z]+\/)?(\?[\w=&-]*)?$/.test(next) ? next : '/cabinet/';
}

if (isLoggedIn()) {
    window.location.href = nextPage();
}

initPage();

const form = document.getElementById('login-form');

form.addEventListener('submit', async event => {
    event.preventDefault();
    clearFormErrors(form);

    const username = form.username.value.trim();
    const password = form.password.value;
    if (!username || !password) {
        showFormErrors(form, { data: { detail: t('Введите логин и пароль.') } });
        return;
    }

    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
        const user = await login(username, password);
        setFlash(t('Здравствуйте, {name}!', { name: user.first_name || user.username }));
        window.location.href = nextPage();
    } catch (error) {
        showFormErrors(form, error);
        button.disabled = false;
    }
});

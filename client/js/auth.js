/**
 * Регистрация, вход и выход пользователя.
 */
import { api } from './api.js';
import { clearTokens, getRefreshToken, getSavedUser, saveTokens, saveUser } from './tokens.js';

/** Вошёл ли пользователь (есть refresh-токен) */
export function isLoggedIn() {
    return Boolean(getRefreshToken());
}

/** Текущий пользователь из кэша (для шапки) */
export function currentUser() {
    return getSavedUser();
}

/** Загрузить данные пользователя с сервера и обновить кэш */
export async function loadCurrentUser() {
    const user = await api.get('/auth/me/');
    saveUser(user);
    return user;
}

/** Вход: получаем пару JWT-токенов и сразу загружаем профиль */
export async function login(username, password) {
    const tokens = await api.post('/auth/login/', { username, password }, { auth: false });
    saveTokens(tokens.access, tokens.refresh);
    return loadCurrentUser();
}

/** Регистрация: создаём пациента и сразу входим под ним */
export async function register(data) {
    await api.post('/auth/register/', data, { auth: false });
    return login(data.username, data.password);
}

/** Выход: удаляем токены и возвращаемся на главную */
export function logout() {
    clearTokens();
    window.location.href = 'index.html';
}

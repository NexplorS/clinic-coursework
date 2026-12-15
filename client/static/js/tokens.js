/**
 * Хранение JWT-токенов в localStorage.
 *
 * access  - короткий токен (2 часа), отправляется с каждым запросом в заголовке Authorization
 * refresh - длинный токен (1 день), нужен только чтобы получить новый access
 * Срок жизни задаётся на сервере: SIMPLE_JWT в drf_test_coursework/clinic/settings.py
 */
const ACCESS_KEY = 'clinic_access';
const REFRESH_KEY = 'clinic_refresh';
const USER_KEY = 'clinic_user';

export function getAccessToken() {
    return localStorage.getItem(ACCESS_KEY);
}

export function getRefreshToken() {
    return localStorage.getItem(REFRESH_KEY);
}

export function saveTokens(access, refresh) {
    localStorage.setItem(ACCESS_KEY, access);
    if (refresh) {
        localStorage.setItem(REFRESH_KEY, refresh);
    }
}

export function clearTokens() {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
    localStorage.removeItem(USER_KEY);
}

// Данные пользователя кэшируем, чтобы шапка сразу показывала имя без лишнего запроса
export function getSavedUser() {
    const json = localStorage.getItem(USER_KEY);
    return json ? JSON.parse(json) : null;
}

export function saveUser(user) {
    localStorage.setItem(USER_KEY, JSON.stringify(user));
}

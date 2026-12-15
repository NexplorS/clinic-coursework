/**
 * Подключение к API.
 *
 * Все запросы к серверу идут через функцию request():
 *  1. подставляет адрес сервера из config.js
 *  2. добавляет JWT-токен в заголовок Authorization и язык в заголовок Accept-Language
 *  3. если access-токен истёк (ответ 401) - получает новый по refresh-токену и повторяет запрос
 *  4. превращает ответ в JSON, а ошибки - в ApiError с понятным текстом
 */
import { API_URL } from './config.js';
import { getLanguage, t } from './i18n.js';
import { clearTokens, getAccessToken, getRefreshToken, saveTokens } from './tokens.js';

/** Ошибка от сервера: status - HTTP-код, data - тело ответа (ошибки по полям) */
export class ApiError extends Error {
    constructor(status, data) {
        super(errorToText(data) || t('Ошибка сервера ({status})', { status }));
        this.status = status;
        this.data = data;
    }
}

/**
 * DRF возвращает ошибки в разном виде:
 *   {"detail": "текст"}  или  {"time": ["текст"], "date": ["текст"]}
 * Собираем из них одну строку для показа пользователю.
 */
function errorToText(data) {
    if (!data) return '';
    if (typeof data === 'string') return data;
    if (data.detail) return data.detail;

    return Object.values(data)
        .flat()
        .filter(message => typeof message === 'string')
        .join(' ');
}

/** Получить новый access-токен по refresh-токену. Возвращает true, если получилось. */
async function refreshAccessToken() {
    const refresh = getRefreshToken();
    if (!refresh) return false;

    const response = await fetch(`${API_URL}/auth/refresh/`, {
        method: 'POST',
        credentials: 'omit',
        headers: { 'Content-Type': 'application/json', 'Accept-Language': getLanguage() },
        body: JSON.stringify({ refresh }),
    });

    if (!response.ok) {
        // refresh тоже истёк - пользователю нужно войти заново
        clearTokens();
        return false;
    }

    const data = await response.json();
    saveTokens(data.access);
    return true;
}

/**
 * Основная функция запроса.
 * @param {string} path   - путь после /api/v1, например '/doctors/'
 * @param {object} options - method, body (объект -> JSON), auth (отправлять ли токен)
 */
export async function request(path, { method = 'GET', body = null, auth = true, retry = true } = {}) {
    const headers = {
        'Content-Type': 'application/json',
        // сервер ответит на этом языке (LocaleMiddleware в Django)
        'Accept-Language': getLanguage(),
    };

    const token = getAccessToken();
    if (auth && token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    let response;
    try {
        response = await fetch(API_URL + path, {
            method,
            headers,
            body: body ? JSON.stringify(body) : null,
            // cookie не отправляем: сайт работает только по JWT-токену.
            // Иначе вход в админку в этом же браузере мешал бы запросам сайта (проверка CSRF).
            credentials: 'omit',
        });
    } catch {
        // сервер выключен или CORS не пустил запрос
        throw new ApiError(0, { detail: t('Нет связи с сервером. Проверьте, что Django запущен.') });
    }

    // Токен истёк - обновляем и повторяем запрос один раз.
    // Если обновить не вышло, токены уже удалены и запрос уйдёт как от гостя.
    if (response.status === 401 && auth && retry && token) {
        await refreshAccessToken();
        return request(path, { method, body, auth, retry: false });
    }

    // 204 No Content - например, после DELETE
    if (response.status === 204) return null;

    const data = await response.json().catch(() => null);
    if (!response.ok) {
        throw new ApiError(response.status, data);
    }
    return data;
}

/** Короткие функции для всех HTTP-методов */
export const api = {
    get: (path) => request(path),
    post: (path, body, options = {}) => request(path, { ...options, method: 'POST', body }),
    put: (path, body) => request(path, { method: 'PUT', body }),
    patch: (path, body) => request(path, { method: 'PATCH', body }),
    delete: (path) => request(path, { method: 'DELETE' }),
};

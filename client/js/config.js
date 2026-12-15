/**
 * Настройки клиента.
 * Если Django запущен на другом адресе или порту - поменять только здесь.
 *
 * Сайт можно открыть двумя способами:
 *  - через Django: http://127.0.0.1:8000/site/  -> API на том же адресе (CORS не нужен)
 *  - отдельным сервером (Live Server, python -m http.server 5500) -> API на порту 8000
 */
export const API_URL = location.pathname.startsWith('/site/')
    ? `${location.origin}/api/v1`
    : 'http://127.0.0.1:8000/api/v1';

// Название клиники - используется в шапке и заголовках (переводится через t())
export const CLINIC_NAME = 'Клиника «Здоровье»';

/**
 * Список записей доски объявлений с пагинацией.
 * Один компонент на страницы «События» и «Акции» - отличается только kind.
 */
import { api } from '../api.js';
import { t } from '../i18n.js';
import { escapeHtml } from '../utils.js';
import { renderPagination } from './pagination.js';
import { postCard } from './postCard.js';

/**
 * @param {string} kind - 'event' | 'promo' | 'news'
 * @param {HTMLElement} listElement - куда выводить карточки
 * @param {HTMLElement} paginationElement - куда выводить кнопки страниц
 * @param {string} emptyText - текст, если записей нет (по-русски, переводится здесь)
 */
export function initPostList(kind, listElement, paginationElement, emptyText) {
    async function load(page = 1) {
        listElement.innerHTML = `<p class="loading">${t('Загрузка…')}</p>`;
        try {
            const data = await api.get(`/announcements/?kind=${kind}&page=${page}`);

            listElement.innerHTML = data.results.length
                ? data.results.map(postCard).join('')
                : `<div class="empty">${t(emptyText)}</div>`;

            renderPagination(paginationElement, data, load);
        } catch (error) {
            listElement.innerHTML = `<div class="alert alert-error">${escapeHtml(error.message)}</div>`;
        }
    }

    load();
}

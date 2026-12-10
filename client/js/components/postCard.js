/**
 * Карточка записи с доски объявлений: событие, акция или объявление.
 */
import { t } from '../i18n.js';
import { escapeHtml, formatDate } from '../utils.js';

/** Строка с датами - зависит от вида записи */
function dateLine(post) {
    if (post.kind === 'event' && post.date) {
        return `📅 ${formatDate(post.date)}`;
    }
    if (post.kind === 'promo') {
        if (post.date && post.end_date) {
            return t('Действует с {start} по {end}', { start: formatDate(post.date), end: formatDate(post.end_date) });
        }
        if (post.end_date) return t('Действует до {end}', { end: formatDate(post.end_date) });
    }
    // у обычных объявлений показываем дату публикации
    return formatDate(post.created_at.slice(0, 10));
}

/** kind_display («Акция» / «Aksiya» / «Promotion») уже переведён сервером по заголовку Accept-Language */
export function postCard(post) {
    return `
        <article class="card">
            ${post.image ? `<img class="card-image" src="${escapeHtml(post.image)}" alt="">` : ''}
            <div class="card-body">
                <span class="badge badge-${post.kind}">${escapeHtml(post.kind_display)}</span>
                <h3>${escapeHtml(post.title)}</h3>
                <div class="post-date">${dateLine(post)}</div>
                <p class="post-text">${escapeHtml(post.text)}</p>
            </div>
        </article>`;
}

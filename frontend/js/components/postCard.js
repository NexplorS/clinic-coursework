/**
 * Карточка записи с доски объявлений: событие, акция или объявление.
 */
import { escapeHtml, formatDate } from '../utils.js';

/** Строка с датами - зависит от вида записи */
function dateLine(post) {
    if (post.kind === 'event' && post.date) {
        return `📅 ${formatDate(post.date)}`;
    }
    if (post.kind === 'promo') {
        if (post.date && post.end_date) return `Действует с ${formatDate(post.date)} по ${formatDate(post.end_date)}`;
        if (post.end_date) return `Действует до ${formatDate(post.end_date)}`;
    }
    // у обычных объявлений показываем дату публикации
    return formatDate(post.created_at.slice(0, 10));
}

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

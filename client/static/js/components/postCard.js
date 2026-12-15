/**
 * Карточка записи с доски объявлений: событие, акция или объявление.
 */
import { t } from '../i18n.js';
import { escapeHtml, formatDate } from '../utils.js';

/** Строка с датами - зависит от вида записи */
function dateLine(post) {
    if (post.kind === 'event' && post.date) {
        return formatDate(post.date);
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

/**
 * kind_display («Акция» / «Aksiya» / «Promotion») уже переведён сервером по заголовку Accept-Language.
 * compact: true - короткий вариант для главной (без картинки, текст обрезается до трёх строк).
 */
export function postCard(post, { compact = false } = {}) {
    const image = !compact && post.image
        ? `<img class="post-image" src="${escapeHtml(post.image)}" alt="" loading="lazy">` : '';

    return `
        <article class="post ${compact ? 'post-compact' : ''}">
            <div class="post-meta">
                <span class="post-kind post-kind-${post.kind}">${escapeHtml(post.kind_display)}</span>
                <span class="post-date">${dateLine(post)}</span>
            </div>
            <div class="post-body">
                <h3>${escapeHtml(post.title)}</h3>
                <p class="post-text">${escapeHtml(post.text)}</p>
            </div>
            ${image}
        </article>`;
}

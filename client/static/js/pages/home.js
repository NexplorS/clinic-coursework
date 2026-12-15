/**
 * Домашняя страница: объявления, ближайшие события, акции и несколько врачей.
 */
import { api } from '../api.js';
import { doctorCard, enableReviewLinks } from '../components/doctorCard.js';
import { initPage } from '../components/layout.js';
import { postCard } from '../components/postCard.js';
import { t, tCount } from '../i18n.js';
import { escapeHtml } from '../utils.js';

initPage();

/** Загрузить данные и вывести карточки в блок. Ошибка в одном блоке не ломает остальные.
 *  emptyText пишем по-русски - он переводится здесь же. */
async function fillSection(elementId, path, renderCard, emptyText) {
    const element = document.getElementById(elementId);
    try {
        const data = await api.get(path);
        element.innerHTML = data.results.length
            ? data.results.map(item => renderCard(item)).join('')
            : `<div class="empty">${t(emptyText)}</div>`;
        return data;
    } catch (error) {
        element.innerHTML = `<div class="alert alert-error">${escapeHtml(error.message)}</div>`;
        return null;
    }
}

const shortPost = post => postCard(post, { compact: true });

fillSection('news', '/announcements/?kind=news&page_size=3', shortPost, 'Объявлений пока нет');
fillSection('events', '/announcements/?kind=event&page_size=3', shortPost, 'Скоро здесь появятся события');
fillSection('promos', '/announcements/?kind=promo&page_size=3', shortPost, 'Сейчас акций нет');

const doctorsData = await fillSection('doctors', '/doctors/?page_size=4',
    doctor => doctorCard(doctor, { showDescription: false }), 'Список врачей пока пуст');

if (doctorsData) {
    const count = doctorsData.count;
    document.getElementById('doctors-count').textContent = tCount(count, 'врач', 'врача', 'врачей');
}

enableReviewLinks(document.getElementById('doctors'));

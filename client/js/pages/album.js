/**
 * Альбом клиники: сетка фото с пагинацией, по клику фото открывается крупно.
 */
import { api } from '../api.js';
import { initPage } from '../components/layout.js';
import { openModal } from '../components/modal.js';
import { renderPagination } from '../components/pagination.js';
import { t } from '../i18n.js';
import { escapeHtml } from '../utils.js';

initPage();

const grid = document.getElementById('album');
const pagination = document.getElementById('pagination');
let photos = [];  // фото текущей страницы - нужны, чтобы открыть выбранное в окне

async function loadAlbum(page = 1) {
    grid.innerHTML = `<p class="loading">${t('Загрузка…')}</p>`;
    try {
        const data = await api.get(`/album/?page=${page}`);
        photos = data.results;

        grid.innerHTML = photos.length
            ? photos.map((photo, index) => `
                <button class="album-item" type="button" data-index="${index}">
                    <img src="${escapeHtml(photo.image)}" alt="${escapeHtml(photo.title)}" loading="lazy">
                    <span>${escapeHtml(photo.title)}</span>
                </button>`).join('')
            : `<div class="empty">${t('В альбоме пока нет фотографий')}</div>`;

        renderPagination(pagination, data, loadAlbum);
    } catch (error) {
        grid.innerHTML = `<div class="alert alert-error">${escapeHtml(error.message)}</div>`;
    }
}

grid.addEventListener('click', event => {
    const item = event.target.closest('[data-index]');
    if (!item) return;

    const photo = photos[item.dataset.index];
    openModal(`
        <img src="${escapeHtml(photo.image)}" alt="${escapeHtml(photo.title)}">
        <h2 class="modal-photo-title">${escapeHtml(photo.title)}</h2>
        <p class="muted">${escapeHtml(photo.description)}</p>`);
});

loadAlbum();

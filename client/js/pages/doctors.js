/**
 * Список врачей: поиск, фильтр по специальности, пагинация и отзывы.
 */
import { api } from '../api.js';
import { doctorCard, enableReviewLinks } from '../components/doctorCard.js';
import { initPage } from '../components/layout.js';
import { renderPagination } from '../components/pagination.js';
import { t } from '../i18n.js';
import { escapeHtml } from '../utils.js';

initPage();

const list = document.getElementById('doctors-list');
const pagination = document.getElementById('pagination');
const searchInput = document.getElementById('search');
const specialtySelect = document.getElementById('specialty');

/** Специальности для выпадающего списка */
async function loadSpecialties() {
    const specialties = await api.get('/specialties/');
    specialtySelect.insertAdjacentHTML('beforeend', specialties
        .map(s => `<option value="${s.id}">${escapeHtml(s.name)}</option>`)
        .join(''));
}

/** Врачи с учётом поиска, фильтра и номера страницы */
async function loadDoctors(page = 1) {
    const params = new URLSearchParams({ page });
    if (searchInput.value.trim()) params.set('search', searchInput.value.trim());
    if (specialtySelect.value) params.set('specialty', specialtySelect.value);

    list.innerHTML = `<p class="loading">${t('Загрузка…')}</p>`;
    try {
        const data = await api.get(`/doctors/?${params}`);
        list.innerHTML = data.results.length
            ? data.results.map(doctor => doctorCard(doctor)).join('')
            : `<div class="empty">${t('Врачи не найдены. Попробуйте изменить поиск.')}</div>`;
        renderPagination(pagination, data, loadDoctors);
    } catch (error) {
        list.innerHTML = `<div class="alert alert-error">${escapeHtml(error.message)}</div>`;
        pagination.innerHTML = '';
    }
}

// поиск запускаем не на каждую букву, а когда пользователь перестал печатать (0.3 сек)
let searchTimer;
searchInput.addEventListener('input', () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => loadDoctors(1), 300);
});
specialtySelect.addEventListener('change', () => loadDoctors(1));

enableReviewLinks(list);
loadSpecialties().catch(() => {});
loadDoctors();

/**
 * Карточка врача и окно с отзывами о нём.
 */
import { api } from '../api.js';
import { t, tCount } from '../i18n.js';
import { escapeHtml, formatDate, starsHtml } from '../utils.js';
import { openModal } from './modal.js';

function ratingLine(doctor) {
    if (!doctor.reviews_count) {
        return `<div class="rating-line muted">${t('Пока нет оценок')}</div>`;
    }
    return `
        <div class="rating-line">
            ${starsHtml(doctor.rating)}
            <span>${doctor.rating}</span>
            <button class="link-button" type="button" data-reviews="${doctor.id}">${tCount(doctor.reviews_count, 'оценка', 'оценки', 'оценок')}</button>
        </div>`;
}

/** HTML карточки врача */
export function doctorCard(doctor, { showDescription = true } = {}) {
    const photo = doctor.photo
        ? `<img class="doctor-photo" src="${escapeHtml(doctor.photo)}" alt="${escapeHtml(doctor.full_name)}">`
        : '<div class="doctor-photo"></div>';

    return `
        <article class="doctor">
            ${photo}
            <div class="doctor-body">
                <div class="doctor-specialty">${escapeHtml(doctor.specialty_name)}</div>
                <h3 class="doctor-name">${escapeHtml(doctor.full_name)}</h3>
                <div class="doctor-meta">
                    ${t('Стаж')} ${tCount(doctor.experience, 'год', 'года', 'лет')}
                    ${doctor.cabinet ? ` · ${t('кабинет')} ${escapeHtml(doctor.cabinet)}` : ''}
                    · ${doctor.work_start}–${doctor.work_end}
                </div>
                ${ratingLine(doctor)}
                ${showDescription && doctor.description
                    ? `<p class="doctor-about">${escapeHtml(doctor.description)}</p>` : ''}
                <div class="card-actions">
                    <a class="btn btn-small" href="/booking/?doctor=${doctor.id}">${t('Записаться')}</a>
                </div>
            </div>
        </article>`;
}

/** Открыть окно с отзывами о враче (GET /api/v1/doctors/{id}/reviews/) */
export async function showDoctorReviews(doctorId) {
    const content = openModal(`<p class="loading">${t('Загружаем отзывы…')}</p>`);
    try {
        const [doctor, reviews] = await Promise.all([
            api.get(`/doctors/${doctorId}/`),
            api.get(`/doctors/${doctorId}/reviews/?page_size=50`),
        ]);

        const items = reviews.results.map(review => `
            <div class="review-item">
                ${starsHtml(review.rating)}
                <strong>${escapeHtml(review.patient_name)}</strong>
                <span class="muted"> · ${formatDate(review.appointment_date)}</span>
                ${review.comment ? `<p>${escapeHtml(review.comment)}</p>` : ''}
            </div>`).join('');

        content.innerHTML = `
            <h2>${t('Отзывы')}: ${escapeHtml(doctor.full_name)}</h2>
            <p class="muted">${escapeHtml(doctor.specialty_name)} · ${t('средняя оценка')} ${doctor.rating ?? '—'}</p>
            ${items || `<p class="muted">${t('Отзывов пока нет.')}</p>`}`;
    } catch (error) {
        content.innerHTML = `<div class="alert alert-error">${escapeHtml(error.message)}</div>`;
    }
}

/** Один обработчик на весь список: клик по «N оценок» открывает отзывы */
export function enableReviewLinks(container) {
    container.addEventListener('click', event => {
        const button = event.target.closest('[data-reviews]');
        if (button) showDoctorReviews(button.dataset.reviews);
    });
}

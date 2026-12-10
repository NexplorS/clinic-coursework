/**
 * Карточка записи на приём в личном кабинете.
 *  - предстоящий приём: кнопки «Перенести» и «Отменить»
 *  - прошедший приём: оценка или форма, чтобы её поставить
 *
 * Сами кнопки обрабатывает страница cabinet.js (через data-атрибуты).
 */
import { t } from '../i18n.js';
import { escapeHtml, formatDateShort, starsHtml } from '../utils.js';

/** Форма оценки: 5 звёзд + комментарий */
export function reviewForm(appointmentId, review = null) {
    const rating = review ? review.rating : 0;
    const stars = [1, 2, 3, 4, 5]
        .map(n => `<button type="button" data-star="${n}" class="${n <= rating ? 'on' : ''}" aria-label="${n}">★</button>`)
        .join('');

    return `
        <form class="review-form" data-appointment="${appointmentId}" data-review-id="${review ? review.id : ''}">
            <div class="star-input">${stars}</div>
            <input type="hidden" name="rating" value="${rating}">
            <textarea name="comment" placeholder="${t('Комментарий (необязательно)')}">${escapeHtml(review ? review.comment : '')}</textarea>
            <button class="btn btn-small" type="submit">${review ? t('Сохранить') : t('Оценить приём')}</button>
            ${review ? `<button class="btn btn-outline btn-small" type="button" data-cancel-edit>${t('Отмена')}</button>` : ''}
        </form>`;
}

function reviewBlock(appointment) {
    const review = appointment.review;
    if (!review) {
        return `<div class="review-box"><strong>${t('Оцените приём')}</strong>${reviewForm(appointment.id)}</div>`;
    }
    return `
        <div class="review-box" data-review-box="${appointment.id}">
            <div class="rating-line">
                ${t('Ваша оценка')}: ${starsHtml(review.rating)}
                <button class="link-button" type="button" data-edit-review="${appointment.id}">${t('изменить')}</button>
            </div>
            ${review.comment ? `<p>${escapeHtml(review.comment)}</p>` : ''}
        </div>`;
}

export function appointmentCard(appointment) {
    const past = appointment.is_past;

    const actions = past ? reviewBlock(appointment) : `
        <div class="card-actions">
            <a class="btn btn-outline btn-small" href="booking.html?edit=${appointment.id}">${t('Перенести')}</a>
            <button class="btn btn-danger btn-small" type="button" data-cancel="${appointment.id}">${t('Отменить запись')}</button>
        </div>`;

    return `
        <article class="appointment ${past ? 'past' : ''}" data-id="${appointment.id}">
            <div class="appointment-top">
                <div>
                    <div class="appointment-when">${formatDateShort(appointment.date)}, ${appointment.time}</div>
                    <div>${escapeHtml(appointment.doctor_name)} — ${escapeHtml(appointment.doctor_specialty)}</div>
                </div>
                <div class="muted">${appointment.doctor_cabinet ? `${t('Кабинет')} ${escapeHtml(appointment.doctor_cabinet)}` : ''}</div>
            </div>
            <p class="appointment-reason">${t('Причина')}: ${escapeHtml(appointment.reason)}</p>
            ${actions}
        </article>`;
}

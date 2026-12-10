/**
 * Личный кабинет пациента.
 *  - предстоящие приёмы: перенести (booking.html?edit=) или отменить (DELETE)
 *  - история посещений: поставить оценку (POST) или изменить её (PATCH)
 *  - мои данные: изменить профиль (PUT /api/v1/auth/me/)
 */
import { api } from '../api.js';
import { loadCurrentUser } from '../auth.js';
import { appointmentCard, reviewForm } from '../components/appointmentCard.js';
import { renderHeader } from '../components/header.js';
import { initPage, redirectToLogin } from '../components/layout.js';
import { showMessage } from '../components/notify.js';
import { renderPagination } from '../components/pagination.js';
import { t } from '../i18n.js';
import { clearFormErrors, escapeHtml, showFormErrors } from '../utils.js';

const pageReady = initPage({ auth: true });

const upcomingList = document.getElementById('upcoming-list');
const historyList = document.getElementById('history-list');
const profileForm = document.getElementById('profile-form');

// записи истории текущей страницы - нужны, чтобы открыть форму изменения оценки
let historyItems = [];
let historyPage = 1;
let upcomingPage = 1;

/** Общая обработка ошибок: истёк вход - на страницу входа, иначе сообщение */
function handleError(error) {
    if (error.status === 401) {
        redirectToLogin();
    } else {
        showMessage(error.message, 'error');
    }
}

// ---------------------------------------- ВКЛАДКИ ----------------------------------------

function openTab(name) {
    document.querySelectorAll('.tab').forEach(tab => tab.classList.toggle('active', tab.dataset.tab === name));
    document.querySelectorAll('[data-panel]').forEach(panel => panel.classList.toggle('hidden', panel.dataset.panel !== name));
    // запоминаем вкладку в адресе: cabinet.html#history
    history.replaceState(null, '', `#${name}`);
}

document.querySelectorAll('.tab').forEach(tab => tab.addEventListener('click', () => openTab(tab.dataset.tab)));

// ---------------------------------------- ПРОФИЛЬ ----------------------------------------

function fillProfile(user) {
    document.getElementById('greeting').textContent =
        t('Здравствуйте, {name}! Здесь ваши записи и история посещений.', { name: user.first_name || user.username });

    for (const field of ['last_name', 'first_name', 'username', 'email', 'phone', 'birth_date']) {
        profileForm[field].value = user[field] ?? '';
    }

    // сотрудникам показываем их роль
    if (user.is_staff) {
        const roles = user.groups.length ? user.groups.join(', ') : t('суперпользователь');
        const box = document.getElementById('role-box');
        box.innerHTML = `<strong>${t('Вы вошли как сотрудник клиники.')}</strong> ${t('Роль')}: ${escapeHtml(roles)}.
            ${t('Пациентов, врачей, объявления и альбом можно редактировать в админ-панели Django.')}`;
        box.classList.remove('hidden');
    }
}

profileForm.addEventListener('submit', async event => {
    event.preventDefault();
    clearFormErrors(profileForm);

    // PUT - отправляем все редактируемые поля целиком
    const data = {
        last_name: profileForm.last_name.value.trim(),
        first_name: profileForm.first_name.value.trim(),
        email: profileForm.email.value.trim(),
        phone: profileForm.phone.value.trim(),
        birth_date: profileForm.birth_date.value || null,
    };

    try {
        await api.put('/auth/me/', data);
        const user = await loadCurrentUser();  // обновляем кэш, чтобы имя в шапке поменялось
        fillProfile(user);
        renderHeader();
        showMessage(t('Данные сохранены'), 'success');
    } catch (error) {
        if (error.status === 401) return redirectToLogin();
        showFormErrors(profileForm, error);
    }
});

// ---------------------------------------- ПРЕДСТОЯЩИЕ ПРИЁМЫ ----------------------------------------

async function loadUpcoming(page = upcomingPage) {
    upcomingPage = page;
    try {
        const data = await api.get(`/appointments/upcoming/?page=${page}`);
        upcomingList.innerHTML = data.results.length
            ? data.results.map(appointmentCard).join('')
            : `<div class="empty">${t('У вас нет предстоящих приёмов.')} <a href="booking.html">${t('Записаться')}</a></div>`;
        renderPagination(document.getElementById('upcoming-pagination'), data, loadUpcoming);
    } catch (error) {
        handleError(error);
    }
}

// Отмена записи (DELETE)
upcomingList.addEventListener('click', async event => {
    const button = event.target.closest('[data-cancel]');
    if (!button) return;

    if (!confirm(t('Отменить запись? Время освободится для других пациентов.'))) return;

    button.disabled = true;
    try {
        await api.delete(`/appointments/${button.dataset.cancel}/`);
        showMessage(t('Запись отменена'), 'success');
        // если на странице была последняя запись - переходим на предыдущую страницу
        const isLastOnPage = upcomingList.querySelectorAll('.appointment').length === 1;
        loadUpcoming(isLastOnPage && upcomingPage > 1 ? upcomingPage - 1 : upcomingPage);
    } catch (error) {
        button.disabled = false;
        handleError(error);
    }
});

// ---------------------------------------- ИСТОРИЯ ПОСЕЩЕНИЙ И ОЦЕНКИ ----------------------------------------

async function loadHistory(page = historyPage) {
    historyPage = page;
    try {
        const data = await api.get(`/appointments/history/?page=${page}`);
        historyItems = data.results;
        historyList.innerHTML = historyItems.length
            ? historyItems.map(appointmentCard).join('')
            : `<div class="empty">${t('Здесь появятся приёмы, на которых вы уже были.')}</div>`;
        renderPagination(document.getElementById('history-pagination'), data, loadHistory);
    } catch (error) {
        handleError(error);
    }
}

historyList.addEventListener('click', event => {
    // клик по звезде - выставляем оценку в скрытое поле
    const star = event.target.closest('[data-star]');
    if (star) {
        const form = star.closest('form');
        const value = Number(star.dataset.star);
        form.rating.value = value;
        form.querySelectorAll('[data-star]').forEach(s => s.classList.toggle('on', Number(s.dataset.star) <= value));
        return;
    }

    // «изменить» - показываем форму с текущей оценкой
    const editButton = event.target.closest('[data-edit-review]');
    if (editButton) {
        const appointment = historyItems.find(a => String(a.id) === editButton.dataset.editReview);
        const box = editButton.closest('.review-box');
        box.innerHTML = reviewForm(appointment.id, appointment.review);
        return;
    }

    // «отмена» в форме изменения - просто перерисовываем историю
    if (event.target.closest('[data-cancel-edit]')) {
        loadHistory();
    }
});

// Отправка оценки: новая - POST /appointments/{id}/review/, изменение - PATCH /reviews/{id}/
historyList.addEventListener('submit', async event => {
    const form = event.target.closest('.review-form');
    if (!form) return;
    event.preventDefault();

    const rating = Number(form.rating.value);
    if (!rating) {
        showMessage(t('Выберите оценку от 1 до 5 звёзд'), 'error');
        return;
    }

    const body = { rating, comment: form.comment.value.trim() };
    try {
        if (form.dataset.reviewId) {
            await api.patch(`/reviews/${form.dataset.reviewId}/`, body);
            showMessage(t('Оценка изменена'), 'success');
        } else {
            await api.post(`/appointments/${form.dataset.appointment}/review/`, body);
            showMessage(t('Спасибо за оценку!'), 'success');
        }
        loadHistory();
    } catch (error) {
        handleError(error);
    }
});

// ---------------------------------------- ЗАПУСК ----------------------------------------

async function start() {
    // вкладка из адреса (cabinet.html#history), по умолчанию - предстоящие приёмы
    const tab = window.location.hash.slice(1);
    openTab(['upcoming', 'history', 'profile'].includes(tab) ? tab : 'upcoming');

    try {
        fillProfile(await loadCurrentUser());
    } catch (error) {
        return handleError(error);
    }
    loadUpcoming();
    loadHistory();
}

if (pageReady) start();

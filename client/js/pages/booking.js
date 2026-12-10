/**
 * Запись на приём и перенос записи.
 *
 * booking.html             - новая запись              (POST  /api/v1/appointments/)
 * booking.html?doctor=3    - новая запись к врачу №3
 * booking.html?edit=15     - перенос записи №15        (PATCH /api/v1/appointments/15/)
 *
 * Порядок: выбрать врача -> выбрать дату -> сервер отдаёт свободное время -> выбрать время -> причина.
 */
import { api } from '../api.js';
import { initPage, redirectToLogin } from '../components/layout.js';
import { setFlash } from '../components/notify.js';
import { t } from '../i18n.js';
import { clearFormErrors, escapeHtml, getParam, showFormErrors, toIsoDate } from '../utils.js';

const DAYS_AHEAD = 60;  // как APPOINTMENT_DAYS_AHEAD в настройках Django

const pageReady = initPage({ auth: true });

const form = document.getElementById('booking-form');
const doctorSelect = document.getElementById('doctor');
const dateInput = document.getElementById('date');
const timeInput = document.getElementById('time');
const slotsBox = document.getElementById('slots');
const preview = document.getElementById('doctor-preview');
const submitButton = document.getElementById('submit-btn');

const editId = getParam('edit');
let doctors = [];
let editing = null;  // запись, которую переносим (в режиме ?edit=)

/** Ограничиваем выбор даты: с сегодня и не дальше чем на 60 дней */
function setupDateInput() {
    const today = new Date();
    const last = new Date();
    last.setDate(today.getDate() + DAYS_AHEAD);
    dateInput.min = toIsoDate(today);
    dateInput.max = toIsoDate(last);
}

/** Врачи в выпадающем списке, сгруппированные по специальности */
async function loadDoctors() {
    const data = await api.get('/doctors/?page_size=100');
    doctors = data.results;

    const groups = {};
    for (const doctor of doctors) {
        (groups[doctor.specialty_name] ??= []).push(doctor);
    }

    doctorSelect.innerHTML = `<option value="">— ${t('выберите врача')} —</option>` +
        Object.entries(groups).map(([specialty, list]) => `
            <optgroup label="${escapeHtml(specialty)}">
                ${list.map(d => `<option value="${d.id}">${escapeHtml(d.full_name)}</option>`).join('')}
            </optgroup>`).join('');
}

/** Маленькая карточка выбранного врача */
function showDoctorPreview() {
    const doctor = doctors.find(d => String(d.id) === doctorSelect.value);
    if (!doctor) {
        preview.innerHTML = '';
        return;
    }
    preview.innerHTML = `
        <div class="doctor-preview">
            ${doctor.photo ? `<img src="${escapeHtml(doctor.photo)}" alt="">` : ''}
            <div>
                <strong>${escapeHtml(doctor.full_name)}</strong><br>
                <span class="muted">${escapeHtml(doctor.specialty_name)} · ${t('кабинет')} ${escapeHtml(doctor.cabinet || '—')}
                · ${t('приём')} ${doctor.work_start}–${doctor.work_end}</span>
            </div>
        </div>`;
}

/** Свободное время врача на выбранную дату (GET /api/v1/doctors/{id}/free-slots/?date=) */
async function loadSlots() {
    timeInput.value = '';
    if (!doctorSelect.value || !dateInput.value) {
        slotsBox.innerHTML = `<p class="muted">${t('Сначала выберите врача и дату')}</p>`;
        return;
    }

    slotsBox.innerHTML = `<p class="loading">${t('Ищем свободное время…')}</p>`;
    try {
        const data = await api.get(`/doctors/${doctorSelect.value}/free-slots/?date=${dateInput.value}`);
        const slots = data.slots;

        // при переносе текущее время записи занято ей самой - добавляем его в список
        if (editing && String(editing.doctor) === doctorSelect.value && editing.date === dateInput.value
            && !slots.includes(editing.time)) {
            slots.push(editing.time);
            slots.sort();
        }

        if (!slots.length) {
            const day = new Date(dateInput.value + 'T00:00:00').getDay();
            const text = day === 0
                ? t('В воскресенье клиника не работает. Выберите другой день.')
                : t('На этот день свободного времени нет. Выберите другой день.');
            slotsBox.innerHTML = `<p class="muted">${text}</p>`;
            return;
        }

        slotsBox.innerHTML = slots
            .map(time => `<button type="button" class="slot" data-time="${time}">${time}</button>`)
            .join('');

        // при переносе сразу подсвечиваем текущее время
        if (editing) selectSlot(editing.time);
    } catch (error) {
        slotsBox.innerHTML = `<div class="alert alert-error">${escapeHtml(error.message)}</div>`;
    }
}

function selectSlot(time) {
    const button = slotsBox.querySelector(`[data-time="${time}"]`);
    if (!button) return;
    slotsBox.querySelectorAll('.slot').forEach(slot => slot.classList.remove('selected'));
    button.classList.add('selected');
    timeInput.value = time;
}

/** Режим переноса: загружаем запись и заполняем форму */
async function loadAppointmentForEdit() {
    editing = await api.get(`/appointments/${editId}/`);
    if (editing.is_past) {
        setFlash(t('Прошедший приём перенести нельзя.'), 'error');
        window.location.href = 'cabinet.html';
        return;
    }

    document.getElementById('booking-title').textContent = t('Перенос записи');
    document.getElementById('booking-subtitle').textContent =
        t('Выберите новое время или другого врача. Старое время освободится автоматически.');
    submitButton.textContent = t('Сохранить изменения');

    doctorSelect.value = editing.doctor;
    dateInput.value = editing.date;
    form.reason.value = editing.reason;
}

/** Отправка формы: POST - новая запись, PATCH - перенос */
form.addEventListener('submit', async event => {
    event.preventDefault();
    clearFormErrors(form);

    const data = {
        doctor: Number(doctorSelect.value),
        date: dateInput.value,
        time: timeInput.value,
        reason: form.reason.value.trim(),
    };

    // проверяем на клиенте, чтобы не гонять лишний запрос
    const errors = {};
    if (!data.doctor) errors.doctor = [t('Выберите врача.')];
    if (!data.date) errors.date = [t('Выберите дату.')];
    if (!data.time) errors.time = [t('Выберите время приёма.')];
    if (!data.reason) errors.reason = [t('Напишите причину посещения.')];
    if (Object.keys(errors).length) {
        showFormErrors(form, { data: errors });
        return;
    }

    submitButton.disabled = true;
    try {
        if (editing) {
            await api.patch(`/appointments/${editing.id}/`, data);
            setFlash(t('Запись перенесена.'));
        } else {
            await api.post('/appointments/', data);
            setFlash(t('Вы записаны на приём! Запись появилась в личном кабинете.'));
        }
        window.location.href = 'cabinet.html';
    } catch (error) {
        if (error.status === 401) return redirectToLogin();
        showFormErrors(form, error);
        submitButton.disabled = false;
        // время могли занять, пока пациент заполнял форму - обновляем список
        if (error.data && error.data.time) loadSlots();
    }
});

slotsBox.addEventListener('click', event => {
    const button = event.target.closest('.slot');
    if (button) selectSlot(button.dataset.time);
});

doctorSelect.addEventListener('change', () => {
    showDoctorPreview();
    loadSlots();
});
dateInput.addEventListener('change', loadSlots);

/** Запуск страницы */
async function start() {
    setupDateInput();
    try {
        await loadDoctors();
        if (editId) {
            await loadAppointmentForEdit();
        } else if (getParam('doctor')) {
            doctorSelect.value = getParam('doctor');
        }
        showDoctorPreview();
        await loadSlots();
    } catch (error) {
        if (error.status === 401) return redirectToLogin();
        form.insertAdjacentHTML('afterbegin', `<div class="alert alert-error">${escapeHtml(error.message)}</div>`);
    }
}

if (pageReady) start();

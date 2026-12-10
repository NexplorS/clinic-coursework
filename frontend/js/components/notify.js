/**
 * Всплывающие сообщения в правом верхнем углу.
 * showMessage('Вы записаны!', 'success')
 */
import { escapeHtml } from '../utils.js';

const FLASH_KEY = 'clinic_flash';

function getContainer() {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    return container;
}

/** type: 'info' | 'success' | 'error' */
export function showMessage(text, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = escapeHtml(text);
    getContainer().appendChild(toast);

    // через 4 секунды сообщение исчезает само
    setTimeout(() => toast.remove(), 4000);
}

/**
 * Сообщение, которое покажется на СЛЕДУЮЩЕЙ странице
 * (например «Вы записаны» после перехода из формы записи в кабинет).
 */
export function setFlash(text, type = 'success') {
    sessionStorage.setItem(FLASH_KEY, JSON.stringify({ text, type }));
}

export function showFlash() {
    const json = sessionStorage.getItem(FLASH_KEY);
    if (json) {
        sessionStorage.removeItem(FLASH_KEY);
        const { text, type } = JSON.parse(json);
        showMessage(text, type);
    }
}

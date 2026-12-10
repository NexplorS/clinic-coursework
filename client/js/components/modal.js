/**
 * Модальное окно (используется для фото альбома и отзывов о враче).
 * openModal('<h2>Заголовок</h2>...')  - закрывается крестиком, кликом по фону или Esc.
 */
import { t } from '../i18n.js';

let overlay = null;

function onKeyDown(event) {
    if (event.key === 'Escape') closeModal();
}

export function openModal(html) {
    closeModal();

    overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
        <div class="modal" role="dialog" aria-modal="true">
            <button class="modal-close" type="button" aria-label="${t('Закрыть')}">×</button>
            <div class="modal-content">${html}</div>
        </div>`;

    overlay.addEventListener('click', event => {
        // клик по тёмному фону или по крестику
        if (event.target === overlay || event.target.classList.contains('modal-close')) {
            closeModal();
        }
    });
    document.addEventListener('keydown', onKeyDown);
    document.body.appendChild(overlay);

    return overlay.querySelector('.modal-content');
}

export function closeModal() {
    if (overlay) {
        overlay.remove();
        overlay = null;
        document.removeEventListener('keydown', onKeyDown);
    }
}

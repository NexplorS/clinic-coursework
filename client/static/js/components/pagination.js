/**
 * Кнопки страниц под списком.
 * Сервер отдаёт total_pages и current_page (см. drf_test_coursework/core/paginators.py).
 *
 * renderPagination(container, data, page => loadDoctors(page))
 */
import { t } from '../i18n.js';

export function renderPagination(container, data, onPageChange) {
    container.innerHTML = '';
    if (!data || data.total_pages <= 1) return;

    const { current_page: current, total_pages: total } = data;
    const wrapper = document.createElement('div');
    wrapper.className = 'pagination';

    const addButton = (text, page, { disabled = false, isCurrent = false } = {}) => {
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = text;
        button.disabled = disabled;
        if (isCurrent) button.classList.add('current');
        button.addEventListener('click', () => {
            onPageChange(page);
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
        wrapper.appendChild(button);
    };

    addButton(`← ${t('Назад')}`, current - 1, { disabled: current === 1 });
    for (let page = 1; page <= total; page++) {
        addButton(String(page), page, { disabled: page === current, isCurrent: page === current });
    }
    addButton(`${t('Вперёд')} →`, current + 1, { disabled: current === total });

    container.appendChild(wrapper);
}

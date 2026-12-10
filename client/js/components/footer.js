/**
 * Подвал сайта: контакты и часы работы клиники.
 */
import { CLINIC_NAME } from '../config.js';

export function renderFooter() {
    const footer = document.getElementById('footer');
    footer.className = 'site-footer';
    footer.innerHTML = `
        <div class="container footer-grid">
            <div>
                <h4>${CLINIC_NAME}</h4>
                <p>Многопрофильная клиника для взрослых и детей</p>
            </div>
            <div>
                <h4>Часы работы</h4>
                <p>Пн–Сб: 8:00 – 20:00</p>
                <p>Воскресенье — выходной</p>
            </div>
            <div>
                <h4>Контакты</h4>
                <p>ул. Садовая, 12</p>
                <p>+7 (700) 123-45-67</p>
            </div>
        </div>`;
}

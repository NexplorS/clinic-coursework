/**
 * Подвал сайта: контакты и часы работы клиники.
 */
import { CLINIC_NAME } from '../config.js';
import { t } from '../i18n.js';

export function renderFooter() {
    const footer = document.getElementById('footer');
    footer.className = 'site-footer';
    footer.innerHTML = `
        <div class="container footer-grid">
            <div>
                <h4>${t(CLINIC_NAME)}</h4>
                <p>${t('Многопрофильная клиника для взрослых и детей')}</p>
            </div>
            <div>
                <h4>${t('Часы работы')}</h4>
                <p>${t('Пн–Сб: 8:00 – 20:00')}</p>
                <p>${t('Воскресенье — выходной')}</p>
            </div>
            <div>
                <h4>${t('Контакты')}</h4>
                <p>${t('ул. Садовая, 12')}</p>
                <p>+7 (700) 123-45-67</p>
            </div>
        </div>`;
}

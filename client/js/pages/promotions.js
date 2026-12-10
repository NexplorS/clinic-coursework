/**
 * Акции клиники - записи доски объявлений с kind=promo.
 */
import { initPage } from '../components/layout.js';
import { initPostList } from '../components/postList.js';

initPage();

initPostList(
    'promo',
    document.getElementById('posts'),
    document.getElementById('pagination'),
    'Сейчас акций нет, загляните позже',
);

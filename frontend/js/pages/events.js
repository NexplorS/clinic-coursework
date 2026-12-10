/**
 * События в клинике - записи доски объявлений с kind=event.
 */
import { initPage } from '../components/layout.js';
import { initPostList } from '../components/postList.js';

initPage();

initPostList(
    'event',
    document.getElementById('posts'),
    document.getElementById('pagination'),
    'Скоро здесь появятся события клиники',
);

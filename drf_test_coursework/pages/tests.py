"""
Тесты страниц сайта: каждая страница открывается, подключает свой CSS и JS из static.
"""
from django.contrib.staticfiles import finders
from django.test import TestCase
from django.urls import reverse

PAGES = {
    'home': 'index.html',
    'doctors': 'doctors.html',
    'booking': 'booking.html',
    'events': 'events.html',
    'promotions': 'promotions.html',
    'album': 'album.html',
    'login': 'login.html',
    'register': 'register.html',
    'cabinet': 'cabinet.html',
}


class PagesTests(TestCase):

    def test_every_page_opens(self):
        for name, template in PAGES.items():
            with self.subTest(page=name):
                response = self.client.get(reverse(f'pages:{name}'))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)
                self.assertContains(response, '/static/css/style.css')

    def test_home_is_site_root(self):
        self.assertEqual(reverse('pages:home'), '/')
        self.assertContains(self.client.get('/'), '/static/js/pages/home.js')

    def test_static_files_are_found(self):
        for path in ['css/style.css', 'js/config.js', 'js/pages/home.js']:
            with self.subTest(path=path):
                self.assertIsNotNone(finders.find(path))

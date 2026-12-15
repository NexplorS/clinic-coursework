"""
Хранилище static с «версией» в адресе файла.

{% static 'css/style.css' %} -> /static/css/style.css?v=1797349812
Число - время последнего изменения файла. Поменяли style.css -> поменялся адрес ->
браузер обязан скачать файл заново и не может показать старую копию из кэша.
"""
import os

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import StaticFilesStorage


class VersionedStaticFilesStorage(StaticFilesStorage):

    def url(self, name):
        url = super().url(name)
        path = finders.find(name)   # где файл лежит на диске (client/static/... или static админки)
        if path:
            url = f'{url}?v={int(os.path.getmtime(path))}'
        return url

"""
Своя команда runserver: та же, что у Django, но CSS и JS отдаются с заголовком
Cache-Control: no-cache.

Зачем: без этого заголовка браузер может держать старый style.css в кэше,
и после изменения стилей сайт показывается «наполовину старым».
С no-cache браузер каждый раз спрашивает сервер, не изменился ли файл
(если не изменился - сервер отвечает коротким 304, файл берётся из кэша).

Чтобы Django взял эту команду, а не стандартную, приложение pages
стоит в INSTALLED_APPS раньше django.contrib.staticfiles.
"""
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.contrib.staticfiles.management.commands.runserver import Command as StaticFilesRunserver


class NoCacheStaticFilesHandler(StaticFilesHandler):
    """Раздаёт файлы из static так же, как Django, и добавляет запрет кэша."""

    def serve(self, request):
        response = super().serve(request)
        response['Cache-Control'] = 'no-cache'
        return response


class Command(StaticFilesRunserver):
    def get_handler(self, *args, **options):
        handler = super().get_handler(*args, **options)
        # стандартный обработчик статики меняем на наш (только в режиме разработки, как у Django)
        if isinstance(handler, StaticFilesHandler):
            return NoCacheStaticFilesHandler(handler.application)
        return handler

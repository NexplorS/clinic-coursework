"""
Классы пагинации.

Кроме стандартных полей count / next / previous / results
отдаём ещё номер текущей страницы и общее количество страниц -
так клиенту проще нарисовать кнопки 1, 2, 3 ...
"""
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardResultsSetPagination(PageNumberPagination):
    """Пагинация по умолчанию: 6 объектов на страницу, можно поменять через ?page_size="""
    page_size = 6
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'count': self.page.paginator.count,
            'total_pages': self.page.paginator.num_pages,
            'current_page': self.page.number,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data,
        })


class AlbumPagination(StandardResultsSetPagination):
    """Для альбома удобнее 9 фото (сетка 3 x 3)."""
    page_size = 9

"""
Промежуточный слой, который автоматически проверяет JWT-токены во всех входящих HTTP-запросах и
добавляет аутентифицированного пользователя в объект request.
"""

from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from .utils.jwt import verify_token, get_user_from_token



class JWTAuthenticationMiddleware(MiddlewareMixin):

    """
     Middleware для jwt-аутентификации,
     проверяет токен в заголовке Authorization
    """

    def process_request(self, request):

        # пропускаем публичные endpoints
        if request.path in ['/api/users/register/', '/api/users/login/']:
            request.user = None
            return None

        # Проверяем заголовок
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            request.user = None
            return None

        # Извлекаем токен
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            request.user = None
            return None

        token = parts[1]

        # Получаем пользователя
        user = get_user_from_token(token)
        if user:
            request.user = user
        else:
            request.user = None

        return None


""" Кастомные утилиты для JWT-токенов """
from datetime import timezone

from django.contrib.auth import get_user_model   # получаем модель пользователя

from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.exceptions import TokenError, AuthenticationFailed
from MyApp.models import JWTToken

import logging   # для логирования



# создание объекта логгера
logger = logging.getLogger(__name__)

User = get_user_model()

def create_token(user: User) -> dict:

    """ Функция для создания access и refresh токенов """

    if not user.is_active:
        raise AuthenticationFailed('Пользователь не активен')

    refresh = RefreshToken.for_user(user)

    # Получаем jti
    jti = str(refresh['jti'])

    # Получаем exp (expiration time) из refresh токена (Unix timestamp)
    exp_timestamp = refresh['exp']

    from datetime import datetime
    expires_at = datetime.fromtimestamp(exp_timestamp, tz=timezone.utc)

    JWTToken.objects.create(
        jti=jti,
        user=user,
        expires_at=expires_at,
        is_blacklisted=False
    )

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token)
    }

def verify_token(token: str) -> bool:

    """ Функция для проверки валидности токена """

    try:
        # проверяем валидность токена
        valid_token = AccessToken(token)

        return True

    except TokenError as error:
        logger.error(f'Не удалось провести проверку токена {error}')
        return False

def get_user_from_token(token: str):

    """ Получаем информацию о пользователе из токена """

    try:
        access_token = AccessToken(token)
        user_id = access_token.payload.get('user_id')

        if user_id is None:
            logger.error('В токене отсутствует id пользователя')
            return None

        return User.objects.get(id=user_id)

    except TokenError as error:
        logger.error(f'Ошибка токена: {error}')
        return None
    except User.DoesNotExist:
        logger.error(f'Пользователя с id={user_id} нет в базе данных')
        return None






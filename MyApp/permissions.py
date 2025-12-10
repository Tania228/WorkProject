from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied

from MyApp.models import UserRole, AccessRule


class RBACPermission(permissions.BasePermission):

    """
    Класс разрешения для пользователей
    Если пользователь аутентифицирован и имеет доступ к ресурсу: status code = 200
    Если авторизация отсутствует или некорректна: status code = 401
    Если пользователь определен, но запрашиваемый ресурс ему не доступен: status code = 403
    """

    # конвертируем HTTP-методы в действия
    def _get_action(self, method):
        mapping = {
            'GET': 'read',
            'POST': 'create',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete'
        }
        return mapping.get(method.upper(), 'access')

    # проверка авторизации и активен ли пользователь
    def has_permission(self, request, view):
        if not request.user:
            return False
        if not request.user.is_authenticated or not request.user.is_active:
            return False

        # получаем информацию о том, к какому ресурсу обращается пользователь
        resource = getattr(view, 'resource_name', None)
        if not resource:
            return True

        # определяем действие по HTTP-методу
        action = self._get_action(request.method)

        # проверяем доступ через AccessRule
        has_access = AccessRule.objects.filter(
            role__user_roles__user=request.user,
            resource=resource,
            action=action,
            allowed=True
        ).exists()

        if not has_access:
            raise PermissionDenied({
                'error': 'Forbidden',
                'message': f'У вас не доступа к {resource}'
            })

        return True


class AdminOnlyPermission(permissions.BasePermission):

    """
    Класс разрешения для администратора
    Если пользователь является администратором, то может менять и получать правила
    """

    def has_permission(self, request, view):

        # проверка авторизации и активен ли пользователь
        if not request.user:
            return False
        if not request.user.is_authenticated or not request.user.is_active:
            return False

        # проверка, является ли пользователь администратором
        is_admin = UserRole.objects.filter(
            user=request.user,
            role__name='admin'
        ).exists()

        if not is_admin:
            raise PermissionDenied("Для этого действия требуются права администратора")

        return True








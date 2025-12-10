import pytest
from rest_framework.test import APIRequestFactory
from MyApp.permissions import RBACPermission, AdminOnlyPermission
from unittest.mock import Mock


@pytest.mark.django_db
class TestRBACPermission:
    def test_user_has_read_access(self, regular_user):
        """ Пользователь имеет доступ на чтение products """
        permission = RBACPermission()
        factory = APIRequestFactory()

        request = factory.get('/api/mocks/get_products/')
        request.user = regular_user

        view = Mock()
        view.resource_name = 'products'

        assert permission.has_permission(request, view) is True

    def test_user_no_access_to_protected_resource(self, regular_user):
        """ Пользователь не имеет доступа к неразрешенному ресурсу """
        permission = RBACPermission()
        factory = APIRequestFactory()

        request = factory.post('/api/some-protected/')
        request.user = regular_user

        view = Mock()
        view.resource_name = 'admin_panel'

        from rest_framework.exceptions import PermissionDenied
        with pytest.raises(PermissionDenied):
            permission.has_permission(request, view)

    def test_anonymous_user(self):
        """ Анонимный пользователь не имеет доступа """
        permission = RBACPermission()
        factory = APIRequestFactory()

        request = factory.get('/api/mocks/get_products/')
        request.user = None

        view = Mock()
        view.resource_name = 'products'

        assert permission.has_permission(request, view) is False


@pytest.mark.django_db
class TestAdminOnlyPermission:
    def test_admin_has_access(self, admin_user):
        """ Администратор имеет доступ """
        permission = AdminOnlyPermission()
        factory = APIRequestFactory()

        request = factory.get('/api/admin/')
        request.user = admin_user

        view = Mock()

        assert permission.has_permission(request, view) is True

    def test_regular_user_no_admin_access(self, regular_user):
        """ Обычный пользователь не имеет админских прав """
        permission = AdminOnlyPermission()
        factory = APIRequestFactory()

        request = factory.get('/api/admin/')
        request.user = regular_user

        view = Mock()

        from rest_framework.exceptions import PermissionDenied
        with pytest.raises(PermissionDenied):
            permission.has_permission(request, view)


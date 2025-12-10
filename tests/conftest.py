import pytest
from rest_framework.test import APIClient
from MyApp.models import User, UserRole, Role, AccessRule


@pytest.fixture
def api_client():
    """ Фикстура для клиента API """
    return APIClient()


@pytest.fixture
def regular_user():
    """ Обычный пользователь с ролью 'user'"""
    user = User.objects.create(
        email='user@test.com',
        first_name='Regular',
        last_name='User',
        is_active=True
    )
    user.set_password('user123')
    user.save()

    role, _ = Role.objects.get_or_create(name=Role.USER)
    UserRole.objects.create(user=user, role=role)

    AccessRule.objects.get_or_create(
        role=role,
        action='read',
        resource='products',
        allowed=True
    )

    return user


@pytest.fixture
def admin_user():
    """Администратор с полным доступом"""
    user = User.objects.create(
        email='admin@test.com',
        first_name='Admin',
        last_name='User',
        is_active=True
    )
    user.set_password('admin123')
    user.save()

    role, _ = Role.objects.get_or_create(name=Role.ADMIN)
    UserRole.objects.create(user=user, role=role)

    for action in ['create', 'read', 'update', 'delete']:
        AccessRule.objects.get_or_create(
            role=role,
            action=action,
            resource='products',
            allowed=True
        )

    return user

import pytest
from MyApp.models import User, Role, AccessRule
from django.utils import timezone


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        """Создание пользователя"""
        user = User.objects.create(
            email='test@example.com',
            first_name='John',
            last_name='Doe'
        )
        user.set_password('password123')
        user.save()

        assert user.email == 'test@example.com'
        assert user.is_active is True
        assert user.is_superuser is False
        assert user.password_hash is not None

    def test_password_verification(self):
        """Проверка хеширования и верификации пароля"""
        user = User.objects.create(email='test@example.com')
        user.set_password('secret123')
        user.save()

        assert user.verify_password('secret123') is True
        assert user.verify_password('wrongpassword') is False

    def test_soft_delete(self):
        """Мягкое удаление пользователя"""
        user = User.objects.create(email='test@example.com')
        user.delete_acc()

        assert user.is_active is False
        assert user.deleted_at is not None
        assert user.deleted_at <= timezone.now()


@pytest.mark.django_db
class TestRoleModel:
    def test_role_creation(self):
        """Создание роли"""
        role = Role.objects.create(name='manager')

        assert role.name == 'manager'
        assert str(role) == 'manager'

    def test_role_choices(self):
        """Проверка стандартных ролей"""
        assert Role.USER == 'user'
        assert Role.ADMIN == 'admin'
        assert (Role.ADMIN, 'Администратор') in Role.ROLE_CHOICES


@pytest.mark.django_db
class TestAccessRuleModel:
    def test_access_rule_creation(self, regular_user):
        """Создание правила доступа"""
        role = Role.objects.get(name=Role.USER)

        AccessRule.objects.filter(
            role=role,
            action='read',
            resource='products'
        ).delete()

        rule = AccessRule.objects.create(
            role=role,
            action='read',
            resource='products',
            allowed=True
        )
        assert rule.id is not None

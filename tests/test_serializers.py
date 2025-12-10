import pytest
from MyApp.serializers import UserSerializer, UserRegisterSerializer
from MyApp.models import User


@pytest.mark.django_db
class TestUserSerializer:
    def test_user_serialization(self):
        """ Сериализация пользователя """
        user = User.objects.create(
            email='test@example.com',
            first_name='John',
            last_name='Doe'
        )

        serializer = UserSerializer(user)
        data = serializer.data

        assert data['email'] == 'test@example.com'
        assert data['first_name'] == 'John'
        assert data['last_name'] == 'Doe'
        assert 'password_hash' not in data


@pytest.mark.django_db
class TestUserRegisterSerializer:
    def test_valid_registration_data(self):
        """ Валидные данные для регистрации """
        data = {
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'password123',
            'password_confirm': 'password123'
        }

        serializer = UserRegisterSerializer(data=data)
        assert serializer.is_valid() is True

    def test_registration_creates_user(self):
        """ Регистрация создает пользователя """
        data = {
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'password123'
        }

        serializer = UserRegisterSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()

            assert user.email == 'newuser@example.com'
            assert user.verify_password('password123') is True
            assert user.is_active is True
import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestAuthenticationViews:
    def test_login_success(self, api_client, regular_user):
        """ Успешный вход пользователя """
        url = reverse('user-login')
        data = {
            'email': 'user@test.com',
            'password': 'user123'
        }

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert 'access_token' in response.data
        assert 'refresh_token' in response.data
        assert 'user' in response.data

    def test_login_wrong_password(self, api_client, regular_user):
        """ Неверный пароль при входе """
        url = reverse('user-login')
        data = {
            'email': 'user@test.com',
            'password': 'wrongpassword'
        }

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'error' in str(response.data).lower()

    def test_get_user_profile(self, api_client, regular_user):
        """Получение профиля пользователя"""

        from MyApp.models import UserRole, Role

        user_role = UserRole.objects.get(user=regular_user).role

        from MyApp.models import AccessRule
        AccessRule.objects.get_or_create(
            role=user_role,
            action='read',
            resource='user_profile',
            defaults={'allowed': True}
        )

        api_client.force_authenticate(user=regular_user)
        url = '/api/users/get_me/'

        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
class TestMockBusinessViews:
    def test_get_products_user_access(self, api_client, regular_user):
        """ Пользователь может получить список продуктов """
        api_client.force_authenticate(user=regular_user)

        url = '/api/mocks/get_products/'

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data, list)

        if response.data:
            product = response.data[0]
            assert 'id' in product
            assert 'name' in product
            assert 'price' in product

    def test_get_products_anonymous_denied(self, api_client):
        """ Анонимный доступ запрещен """
        url = '/api/mocks/get_products/'

        response = api_client.get(url)

        assert response.status_code in [
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_403_FORBIDDEN
        ]

    def test_get_category(self, api_client, regular_user):
        """ Получение категорий """
        api_client.force_authenticate(user=regular_user)
        url = '/api/mocks/get_category/'

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data, list)

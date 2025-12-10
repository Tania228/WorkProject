from rest_framework_simplejwt.exceptions import TokenError

from rest_framework.viewsets import ModelViewSet
from rest_framework.viewsets  import ViewSet
from rest_framework.decorators import action, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status

from .serializers import UserSerializer, UserRegisterSerializer, UserUpdateSerializer, LoginSerializer, RoleSerializer, AccessRuleSerializer
from .permissions import RBACPermission, AdminOnlyPermission
from .utils.jwt import create_token, verify_token, get_user_from_token
from .models import User, Role, UserRole, AccessRule


class UserViewSet(ModelViewSet):

    queryset = User.objects.filter(is_active=True)
    serializer_class = UserSerializer

    permission_classes = [RBACPermission]
    resource_name = 'user_profile'

    @action(methods=['post'], detail=False, permission_classes=[])
    def register(self, request):

        """
        Регистрация нового пользователя
        Доступ разрешен всем
        """

        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            return Response({
                'message': 'Пользователь успешно зарегистрирован',
                'id': user.id,
                'email': user.email,
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['post'], detail=False, permission_classes=[])
    def login(self, request):

        """
        Вход пользователя в аккаунт
        """

        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            # получаем данные
            user = serializer.validated_data['user']

            # создаем токен
            token = create_token(user)

            # возвращаем токен клиенту
            return Response({
                'user': UserSerializer(user).data,
                'access_token': token['access'],
                'refresh_token': token['refresh'],
                'message': 'Вход выполнен!'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['post'], detail=False, permission_classes=[RBACPermission])
    def logout(self, request):

        """
        Выход пользователя из аккаунта с инвалидацией refresh-токена
        """

        try:
            refresh_token = request.data.get('refresh')

            if not refresh_token:
                return Response({'error': 'Токен отсутствует'}, status=status.HTTP_400_BAD_REQUEST)

            # инвалидируем refresh-токен
            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response({'message': 'Выход выполнен, Refresh-токен инвалидирован'}, status=status.HTTP_200_OK)

        except TokenError as e:
            return Response({'error': f'Неверный токен {e}'}, status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['get'], detail=False, permission_classes=[RBACPermission])
    def get_me(self, request):

         """
          Вывод данных о пользователе
         """

         resource_name = 'user_profile'

         if not request.user or not request.user.is_authenticated:
             return Response(
                 {'error': 'Требуется аутентификация'},
                 status=status.HTTP_401_UNAUTHORIZED
             )

         return Response(UserSerializer(request.user).data)

    @action(methods=['put', 'patch'], detail=False, permission_classes=[RBACPermission])
    def update_profile(self, request):

        """
        Обновление профиля пользователя
        """

        serializer = UserUpdateSerializer(
            instance=request.user,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['post'], detail=False, permission_classes=[RBACPermission])
    def soft_delete_profile(self, request):

        """
        Удаление профиля пользователя
        """

        user = request.user
        user.delete_acc()

        refresh_token = request.data.get('refresh')
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
                token_message = "Токен инвалидирован"
            except TokenError:
                token_message = "Не удалось инвалидировать токен (уже невалиден)"
        else:
            token_message = "Refresh токен не предоставлен"

        return Response({
            'message': 'Аккаунт деактивирован',
            'token_status': token_message,
            'is_active': False,
            'deleted_at': user.deleted_at
        }, status=status.HTTP_200_OK)


class AdminViewSet(ModelViewSet):

    """
    Управление правами доступа (AccessRule)
    Только для администратора
     """

    permission_classes = [AdminOnlyPermission]

    queryset = AccessRule.objects.all()
    serializer_class = AccessRuleSerializer


def add_resource_name(resource):
    """ Декоратор для добавления resource_name к методу """
    def decorator(func):
        func.resource_name = resource
        return func
    return decorator

class MockBusinessViewSet(ViewSet):

    """ Объекты для демонстрации данной системы """

    @action(methods=['get'], detail=False, permission_classes=[RBACPermission])
    @add_resource_name('products')
    def get_products(self, request):

        products = [
            {'id': 1, 'name': 'Монитор', 'price': '10000'},
            {'id': 2, 'name': 'Клавиатура', 'price': '5000'},
            {'id': 3, 'name': 'Беспроводная мышь', 'price': '3000'},
        ]

        return Response(products)

    @action(methods=['get'], detail=False, permission_classes=[RBACPermission])
    @add_resource_name('category')
    def get_category(self, request):

        category = [
            {'id': 1, 'name': 'Техника'},
            {'id': 2, 'name': 'Аксессуары к технике'},
        ]

        return Response(category)

    @action(methods=['post'], detail=False, permission_classes=[RBACPermission])
    @add_resource_name('cart')
    def create_cart(self, request):

        product_id = request.data.get('id')
        product_name = request.data.get('name')
        product_price = request.data.get('price')

        cart = {
            'message': 'Заказ оформлен',
            'id': product_id,
            'name': product_name,
            'price': product_price
        }

        return Response(cart)










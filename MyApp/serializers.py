from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from rest_framework.serializers import Serializer

from .models import User, Role, UserRole, AccessRule



class UserSerializer(ModelSerializer):

    """ Сериализатор для вывода данных клиенту (get-запрос) """

    class Meta:
        model = User
        fields = ['id', 'first_name', 'last_name', 'patronymic', 'email', 'is_active']
        read_only_fields = ['id', 'is_active']


class UserRegisterSerializer(ModelSerializer):

    """ Сериализатор для ввода и отправки данных клиентом (put/post-запрос) """

    # дополнительные поля для пароля
    password = serializers.CharField(write_only=True, required=True)
    password_confirm = serializers.CharField(write_only=True, required=True)

    # роль пользователя

    # проверка, что пароли совпадают
    def validate(self, data: dict) -> dict:
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password': 'Пароли не совпадают'})
        return data

    def create(self, validated_data: dict) -> User:
        # Извлекаем пароли
        password = validated_data.pop('password')
        validated_data.pop('password_confirm')

        user = User(**validated_data)

        user.set_password(password)
        user.save()

        role_user, created = Role.objects.get_or_create(name=Role.USER)
        UserRole.objects.create(user=user, role=role_user)

        return user

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'patronymic', 'email', 'password', 'password_confirm']


class UserUpdateSerializer(ModelSerializer):

    """ Сериализатор для обновления информации """

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'patronymic']


class LoginSerializer(Serializer):

    """ Сериализатор для входа """

    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True, style={'input_type': 'password'})

    # функция для валидации данных
    def validate(self, data: dict) -> dict:

        # берем e-mail и пароль из данных
        email = data.get('email')
        password = data.get('password')

        try:
            # ищем активного пользователя по email
            user = User.objects.get(email=email, is_active=True)
        except User.DoesNotExist:
            raise serializers.ValidationError({'email': 'Пользователь не найден'})

        # проверяем пароль через метод модели
        if not user.verify_password(password):
            raise serializers.ValidationError({'password': 'Неверный пароль'})

        data['user'] = user
        return data


class RoleSerializer(ModelSerializer):

    """ Сериализатор для ролей """

    class Meta:
        model = Role
        fields = ['id', 'name']
        read_only_fields = ['id']


class AccessRuleSerializer(ModelSerializer):

    """ Сераилизатор для правил доступа к ресурсам """

    class Meta:
        model = AccessRule
        fields = ['id', 'role', 'action', 'resource', 'allowed']
from django.db import models
import bcrypt
from django.utils import timezone



class User(models.Model):

    """ Пользователь системы """

    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=100)
    patronymic = models.CharField(max_length=100, blank=True)

    email = models.EmailField(max_length=256, unique=True, db_index=True)
    password_hash = models.CharField(max_length=256)

    is_active = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        indexes = [
            # для быстрого поиска пользователя при логине
            models.Index(fields=['email', 'is_active']),
        ]

    def __str__(self):
        return self.email

    @property
    def is_anonymous(self):
        return False

    @property
    def is_authenticated(self):
        return True

    def get_username(self):
        return self.email

    def set_password(self, raw_password: str) -> None:

        """
        Функция хэширует пароль, используя bcrypt и сохраняет результат
        """

        # проверка, что поле заполнено
        if not raw_password:
            raise ValueError('Поле не может быть пустым!')

        # генерируем случайную соль
        salt = bcrypt.gensalt(rounds=12)

        # хэшируем пароль с солью и конвертируем байты в строку для хранения в бд
        self.password_hash = bcrypt.hashpw(raw_password.encode('utf-8'), salt).decode('utf-8')

    def verify_password(self, raw_password: str) -> bool:

        """
        Проверка пароля с защитой от timing-атак;
        Возвращает True только если пароль верен и хэш валиден
        """

        # проверка: существуют ли пароль или хэш
        if not raw_password or not self.password_hash:

            # пустая операция для маскировки времени выполнения, чтобы проверки занимали одинаковое время
            bcrypt.checkpw(b"dummy", bcrypt.hashpw(b"dummy", bcrypt.gensalt()))
            return False

        try:
            # основная проверка пароля
            return bcrypt.checkpw(
                raw_password.encode('utf-8'),
                self.password_hash.encode('utf-8')
            )
        except (ValueError, TypeError, UnicodeDecodeError):
            # если хэш поврежден или неверного формата, все равно делаем фиктивную проверку
            bcrypt.checkpw(b"dummy", bcrypt.hashpw(b"dummy", bcrypt.gensalt()))
            return False

    # мягкое удаление аккаунта
    def delete_acc(self) -> None:
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save()


class Role(models.Model):

    """ Набор разрешений для определенного пользователя """

    # Константы для стандартных ролей
    ADMIN = 'admin'
    USER = 'user'

    ROLE_CHOICES = [
        (ADMIN, 'Администратор'),
        (USER, 'Пользователь'),
    ]

    name = models.CharField(max_length=100, unique=True, choices=ROLE_CHOICES, default=USER)

    def __str__(self):
        return self.name


class UserRole(models.Model):

    """ Связь пользователя с ролью """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles')

    # ограничение уникальности полей
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'role'],
                name='unique_user_role'
            )
        ]


class AccessRule(models.Model):

    """ Модель для хранения правил доступа к ресурсам """

    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    action = models.CharField(max_length=50)
    resource = models.CharField(max_length=100)
    allowed = models.BooleanField(default=True)

    class Meta:
        unique_together = ['role', 'action', 'resource']

    def __str__(self):
        return f'{self.role} может {self.action} с {self.resource}'


class JWTToken(models.Model):

    """ Класс для хранения токенов с возможностью инвалидации """

    jti = models.CharField(max_length=100, primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tokens')
    expires_at = models.DateTimeField()
    is_blacklisted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return "JWT token"

    # проверка на то, действителен ли токен
    def is_valid(self) -> bool:
        now = timezone.now()
        return not self.is_blacklisted and self.expires_at > now

    # инвалидация токена
    def blacklist(self) -> None:
        self.is_blacklisted = True
        self.save()


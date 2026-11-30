# MyApp - Django RBAC система

Правила задаются для пары «ресурс и действие». Например, роль с разрешением `read` может выполнить `GET` для ресурса, а для `POST` потребуется отдельное разрешение `create`.

## Описание
Система управления доступом на основе ролей (RBAC) с Django REST Framework.

## Установка

### 1. Клонирование и настройка окружения
```
git clone <репозиторий>
cd WorkProject
python -m venv .venv
# Для Windows:
.venv\Scripts\activate
# Для Linux/Mac:
source .venv/bin/activate
```

### 2. Установка зависимостей
```
pip install -r requirements.txt
```

### 3. Настройка базы данных
```
python manage.py migrate
python manage.py createsuperuser
```

### 4. Запуск сервера
```
python manage.py runserver
```

## Структура проекта
```
WorkProject/
├── MyApp/          # Основное приложение
│   ├── models.py       # Модели User, Role, AccessRule
│   ├── permissions.py  # RBACPermission
│   ├── views.py        # API представления
│   └── urls.py         # Маршруты API
├── core/           # Настройки проекта
├── tests/          # Тесты
├── requirements.txt
└── README.md
```

## Основные модели

### User
- Расширяет AbstractUser
- Связь с Role через UserRole
- Основные поля: email, password, first_name, last_name

### Role
- name: admin, user, manager (выбор из списка)
- description: описание роли

### AccessRule
- role: связь с Role
- resource: строка, идентификатор ресурса
- action: read, create, update, delete
- allowed: boolean, разрешен доступ или нет

### UserRole
- Связывает User и Role
- Один пользователь - одна роль

## Система проверки доступа

### RBACPermission
Класс проверки прав доступа:

1. Проверяет аутентификацию пользователя
2. Определяет ресурс из view.resource_name
3. Определяет действие по HTTP-методу (GET=read, POST=create и т.д.)
4. Ищет правило доступа в AccessRule
5. Разрешает или запрещает доступ

## API Endpoints

### Аутентификация
- POST /api/auth/login/ - вход в систему
- POST /api/auth/register/ - регистрация

### Пользователи
- GET /api/users/get_me/ - получение профиля текущего пользователя

## Пример использования в View
```python
class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [RBACPermission]
    resource_name = 'order_management'
    
    # Остальная логика...
```

## Тестирование
```
# Запуск всех тестов
pytest

# Подробный вывод
pytest -v

# Конкретный тестовый файл
pytest tests/test_models.py
```

## Настройки в settings.py
```python
INSTALLED_APPS = [
    'MyApp',
    'rest_framework',
    'rest_framework_simplejwt',
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

AUTH_USER_MODEL = 'MyApp.User'
```

## Управление доступом

### Создание ролей и правил
```python
# Создание роли
admin_role = Role.objects.create(name='admin')

# Создание правила доступа
AccessRule.objects.create(
    role=admin_role,
    resource='user_management',
    action='read',
    allowed=True
)
```

### Назначение роли пользователю
```python
UserRole.objects.create(user=user, role=admin_role)
```

## Развертывание

### Требования
- Python 3.8+
- PostgreSQL (рекомендуется) или SQLite


### Шаги развертывания
1. Установить зависимости
2. Настроить переменные окружения (.env файл)
3. Настроить базу данных
4. Собрать статику
5. Настроить веб-сервер

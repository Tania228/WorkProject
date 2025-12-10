from django.core.management.base import BaseCommand
from MyApp.models import User, Role, UserRole, AccessRule


class Command(BaseCommand):

    """ Команды для заполнения БД тестовыми данными """

    def handle(self, *args, **options):
        try:

            # создаем пользователя
            test_user = User.objects.create(
                first_name= 'Alexey',
                last_name = 'Ivanov',
                patronymic = 'Sergeevich',
                email = 'ivanov08@mail.ru'
            )
            test_user.set_password('ivan333')
            test_user.save()

            user_role_obj = Role.objects.get_or_create(name=Role.USER)[0]
            user_role = UserRole.objects.create(
                user=test_user,
                role=user_role_obj
            )

            # создаем админа
            test_admin = User.objects.create(
                first_name='Sergey',
                last_name='Popov',
                patronymic='Aleksandrovich',
                email='popov67@mail.ru'
            )
            test_admin.set_password('pop222')
            test_admin.save()

            admin_role_obj = Role.objects.get_or_create(name=Role.ADMIN)[0]
            admin_role = UserRole.objects.create(
                user=test_admin,
                role=admin_role_obj
            )

            # Правила для админа (все разрешено)
            AccessRule.objects.get_or_create(
                role=admin_role_obj,
                action='create',
                resource='products'
            )
            AccessRule.objects.get_or_create(
                role=admin_role_obj,
                action='read',
                resource='products'
            )
            AccessRule.objects.get_or_create(
                role=admin_role_obj,
                action='update',
                resource='products'
            )
            AccessRule.objects.get_or_create(
                role=admin_role_obj,
                action='delete',
                resource='products'
            )

            # Правила для пользователя (только чтение)
            AccessRule.objects.get_or_create(
                role=user_role_obj,
                action='read',
                resource='products'
            )

            self.stdout.write(self.style.SUCCESS('Данные успешно добавлены в базу данных!'))

        except Exception:
            self.stdout.write(self.style.ERROR('При добавлении данных в базу данных произошла ошибка!'))





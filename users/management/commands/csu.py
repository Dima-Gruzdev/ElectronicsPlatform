from django.core.management import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Создает суперпользователя admin@mail.ru'

    def handle(self, *args, **options):
        email = "admin@mail.ru"
        password = "490193108"

        if User.objects.filter(email=email).exists():
            self.stdout.write(
                self.style.WARNING(f'Пользователь {email} уже существует')
            )
            return

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password
        )

        user.is_active = True
        user.is_staff = True
        user.is_superuser = True
        user.save()

        self.stdout.write(
            self.style.SUCCESS(f'Суперпользователь {email} создан успешно')
        )

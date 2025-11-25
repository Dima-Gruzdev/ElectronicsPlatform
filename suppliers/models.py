from django.db import models

from django.core.validators import MinValueValidator
from decimal import Decimal


class Contact(models.Model):
    email = models.EmailField(verbose_name="Email")
    country = models.CharField(max_length=100, verbose_name="Страна")
    city = models.CharField(max_length=100, verbose_name="Город")
    street = models.CharField(max_length=200, verbose_name="Улица")
    house_number = models.CharField(max_length=10, verbose_name="Номер дома")

    class Meta:
        verbose_name = "Контакт"
        verbose_name_plural = "Контакты"

    def __str__(self):
        return f"{self.city}, {self.street} {self.house_number}"


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название")
    model = models.CharField(max_length=100, verbose_name="Модель")
    release_date = models.DateField(verbose_name="Дата выхода на рынок")

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"

    def __str__(self):
        return f"{self.name} ({self.model})"


class Supplier(models.Model):
    LEVEL_CHOICES = [
        (0, 'Завод'),
        (1, 'Розничная сеть'),
        (2, 'Индивидуальный предприниматель'),
    ]

    name = models.CharField(max_length=200, verbose_name="Название", unique=True)
    contact = models.OneToOneField(Contact, on_delete=models.CASCADE, verbose_name="Контакт")
    products = models.ManyToManyField(Product, blank=True, verbose_name="Продукты")
    supplier = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Поставщик",
        related_name='sub_suppliers'
    )
    debt = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Задолженность"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    level = models.IntegerField(choices=LEVEL_CHOICES, verbose_name="Уровень", editable=False)
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    class Meta:
        verbose_name = "Поставщик"
        verbose_name_plural = "Поставщики"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if self.supplier is None:
            self.level = 0
        else:
            self.level = min(self.supplier.level + 1, 2)  # Ограничение до 2-го уровня
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_hierarchy_level(self):
        """Возвращает уровень иерархии"""
        if self.supplier is None:
            return 0
        elif self.supplier.level == 0:
            return 1
        else:
            return 2

    @property
    def supplier_name(self):
        """Имя поставщика"""
        return self.supplier.name if self.supplier else None

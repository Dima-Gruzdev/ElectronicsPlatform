from django.core.exceptions import ValidationError


def validate_supplier_hierarchy(value, instance=None):
    """Проверяет, что поставщик не создает циклическую зависимость"""
    if value is None:
        return

    current = value
    visited = set()

    while current is not None:
        if current.pk in visited:
            raise ValidationError("Циклическая зависимость: поставщик не может быть сам себе поставщиком.")
        visited.add(current.pk)

        if current == instance:
            raise ValidationError("Циклическая зависимость: поставщик не может быть сам себе поставщиком.")

        current = current.supplier


def validate_supplier_level(value, instance=None):
    """Проверяет, что уровень поставщика корректен"""
    if value is None:
        return

    if instance and value == instance:
        raise ValidationError("Поставщик не может быть сам себе поставщиком.")

    if value.level == 2:
        raise ValidationError("Индивидуальный предприниматель не может быть поставщиком.")

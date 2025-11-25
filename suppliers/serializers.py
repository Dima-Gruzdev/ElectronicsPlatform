from rest_framework import serializers
from .models import Supplier, Contact, Product


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = '__all__'
        extra_kwargs = {
            'email': {'help_text': 'Email для связи'},
            'country': {'help_text': 'Страна расположения'},
            'city': {'help_text': 'Город'},
            'street': {'help_text': 'Улица'},
            'house_number': {'help_text': 'Номер дома'},
        }

    def validate_email(self, value):
        """Проверяем уникальность email"""
        if Contact.objects.filter(email=value).exclude(pk=self.instance.pk if self.instance else None).exists():
            raise serializers.ValidationError("Контакт с таким email уже существует.")
        return value


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'
        extra_kwargs = {
            'name': {'help_text': 'Название продукта'},
            'model': {'help_text': 'Модель продукта'},
            'release_date': {'help_text': 'Дата выхода продукта на рынок'},
        }

    def validate(self, data):
        """Проверяем, что продукт не дублируется"""
        name = data.get('name')
        model = data.get('model')

        if Product.objects.filter(name=name, model=model).exclude(
                pk=self.instance.pk if self.instance else None).exists():
            raise serializers.ValidationError("Продукт с таким названием и моделью уже существует.")

        return data


class SupplierSerializer(serializers.ModelSerializer):
    contact = ContactSerializer()
    products = ProductSerializer(many=True, required=False)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    sub_suppliers_count = serializers.SerializerMethodField()

    class Meta:
        model = Supplier
        fields = [
            'id', 'name', 'contact', 'products', 'supplier',
            'debt', 'created_at', 'level', 'is_active',
            'supplier_name', 'sub_suppliers_count'
        ]
        read_only_fields = ('debt', 'created_at', 'level', 'sub_suppliers_count')

    def get_sub_suppliers_count(self, obj):
        """Возвращает количество подчиненных поставщиков"""
        return obj.sub_suppliers.count()

    def validate_supplier(self, value):
        """Проверяем, что нет циклической зависимости"""
        if value is None:
            return value

        if value == self.instance:
            raise serializers.ValidationError("Поставщик не может быть сам себе поставщиком.")

        current = value
        visited = set()

        while current is not None:
            if current.pk in visited:
                raise serializers.ValidationError(
                    "Циклическая зависимость: поставщик не может быть сам себе поставщиком.")
            visited.add(current.pk)

            if current == self.instance:
                raise serializers.ValidationError(
                    "Циклическая зависимость: поставщик не может быть сам себе поставщиком.")

            current = current.supplier

        return value

    def create(self, validated_data):
        contact_data = validated_data.pop('contact')
        products_data = validated_data.pop('products', [])

        contact = Contact.objects.create(**contact_data)
        supplier = Supplier.objects.create(contact=contact, **validated_data)

        for product_data in products_data:
            product, created = Product.objects.get_or_create(**product_data)
            supplier.products.add(product)

        return supplier

    def update(self, instance, validated_data):
        contact_data = validated_data.pop('contact', None)
        products_data = validated_data.pop('products', None)

        if contact_data:
            contact = instance.contact
            for attr, value in contact_data.items():
                setattr(contact, attr, value)
            contact.save()

        if products_data is not None:
            instance.products.clear()
            for product_data in products_data:
                product, created = Product.objects.get_or_create(**product_data)
                instance.products.add(product)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance

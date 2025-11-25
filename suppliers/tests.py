from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Supplier, Contact, Product


class SupplierModelTest(TestCase):
    def setUp(self):
        self.contact = Contact.objects.create(
            email='test@example.com',
            country='Россия',
            city='Москва',
            street='Тестовая',
            house_number='1'
        )

        self.product = Product.objects.create(
            name='Тестовый продукт',
            model='TM1',
            release_date='2023-01-01'
        )

    def test_supplier_creation(self):
        """Тест создания поставщика"""
        supplier = Supplier.objects.create(
            name='Тестовый завод',
            contact=self.contact,
            debt=100.00
        )

        self.assertEqual(supplier.name, 'Тестовый завод')
        self.assertEqual(supplier.level, 0)  # Завод
        self.assertEqual(str(supplier), 'Тестовый завод')

    def test_supplier_hierarchy(self):
        """Тест иерархии поставщиков"""
        factory = Supplier.objects.create(
            name='Завод',
            contact=self.contact,
            debt=0
        )

        retail = Supplier.objects.create(
            name='Розничная сеть',
            contact=self.contact,
            supplier=factory,
            debt=0
        )

        self.assertEqual(factory.level, 0)
        self.assertEqual(retail.level, 1)


class SupplierAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            is_active=True
        )
        self.client.force_authenticate(user=self.user)

    def test_create_supplier(self):
        """Тест создания поставщика через API"""
        url = reverse('supplier-list')
        data = {
            'name': 'Новый поставщик',
            'contact': {
                'email': 'new@example.com',
                'country': 'Россия',
                'city': 'Москва',
                'street': 'Новая',
                'house_number': '5'
            }
        }

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Supplier.objects.count(), 1)

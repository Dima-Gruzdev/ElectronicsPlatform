from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema
from .models import Supplier
from .serializers import SupplierSerializer
from .permissions import IsActiveEmployee


class SupplierFilter(filters.FilterSet):
    country = filters.CharFilter(field_name='contact__country', lookup_expr='icontains')
    city = filters.CharFilter(field_name='contact__city', lookup_expr='icontains')

    class Meta:
        model = Supplier
        fields = ['country', 'city', 'level']


@extend_schema(
    description="CRUD операции для поставщиков электроники",
    tags=["Suppliers"]
)
class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.select_related('contact', 'supplier__contact').prefetch_related('products')
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated, IsActiveEmployee]
    filter_backends = [DjangoFilterBackend]
    filterset_class = SupplierFilter

    def get_queryset(self):
        queryset = Supplier.objects.select_related('contact', 'supplier__contact').prefetch_related('products')

        if self.action == 'list':
            queryset = queryset.only(
                'id', 'name', 'debt', 'level', 'created_at', 'is_active',
                'contact__city', 'contact__country',
                'supplier__name'
            )

        return queryset

    @extend_schema(
        description="Очистка задолженности поставщика",
        responses={200: {'type': 'object', 'properties': {'message': {'type': 'string'}}}}
    )
    @action(detail=True, methods=['post'], url_path='clear-debt')
    def clear_debt(self, request, pk=None):
        supplier = self.get_object()
        supplier.debt = 0
        supplier.save(update_fields=['debt'])
        return Response({'message': 'Задолженность очищена'}, status=200)

    @extend_schema(
        description="Получение иерархии поставщиков",
        responses={200: {'type': 'object'}}
    )
    @action(detail=False, methods=['get'], url_path='hierarchy')
    def hierarchy(self, request):
        suppliers = Supplier.objects.select_related('contact', 'supplier').all()

        hierarchy = {
            'factories': [],
            'retail_networks': [],
            'individual_entrepreneurs': []
        }

        for supplier in suppliers:
            if supplier.level == 0:
                hierarchy['factories'].append({
                    'id': supplier.id,
                    'name': supplier.name,
                    'debt': str(supplier.debt),
                    'city': supplier.contact.city,
                    'children': []
                })
            elif supplier.level == 1:
                hierarchy['retail_networks'].append({
                    'id': supplier.id,
                    'name': supplier.name,
                    'debt': str(supplier.debt),
                    'city': supplier.contact.city,
                    'supplier': supplier.supplier_name
                })
            else:
                hierarchy['individual_entrepreneurs'].append({
                    'id': supplier.id,
                    'name': supplier.name,
                    'debt': str(supplier.debt),
                    'city': supplier.contact.city,
                    'supplier': supplier.supplier_name
                })

        return Response(hierarchy)

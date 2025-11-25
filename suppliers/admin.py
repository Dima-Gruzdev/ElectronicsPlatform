from django.contrib import admin
from .models import Supplier, Contact, Product


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['email', 'country', 'city', 'street', 'house_number']
    search_fields = ['city', 'email']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'model', 'release_date']
    search_fields = ['name', 'model']


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact', 'supplier', 'debt', 'level', 'created_at']
    list_filter = ['contact__city', 'contact__country', 'level']
    search_fields = ['name', 'contact__city', 'contact__country']
    readonly_fields = ['created_at']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('contact', 'supplier')

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context['title'] = 'Сети по продаже электроники'
        return super().changelist_view(request, extra_context=extra_context)

    actions = ['clear_debt']

    def clear_debt(self, request, queryset):
        """Admin action для очистки задолженности"""
        updated_count = queryset.update(debt=0)
        self.message_user(
            request,
            f'Успешно очищена задолженность у {updated_count} поставщиков.'
        )

    clear_debt.short_description = "Очистить задолженность у выбранных поставщиков"

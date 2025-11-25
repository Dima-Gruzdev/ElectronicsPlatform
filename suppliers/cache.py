from django.core.cache import cache


def get_supplier_list_cache_key(filters=None):
    """Генерирует ключ для кэша списка поставщиков"""
    cache_key = 'supplier_list'
    if filters:
        cache_key += f'_{hash(str(sorted(filters.items())))}'
    return cache_key


def invalidate_supplier_cache():
    """Инвалидирует кэш поставщиков"""
    cache.delete('supplier_list')

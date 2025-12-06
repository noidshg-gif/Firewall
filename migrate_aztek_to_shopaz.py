import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mywebsite.settings')
django.setup()

from home.models import Store, Product

# Migrim nga Aztek në Shopaz
aztek_store = Store.objects.filter(name='Aztek').first()

if aztek_store:
    # Krijo ose merr Shopaz store
    shopaz_store, created = Store.objects.get_or_create(
        name='Shopaz',
        defaults={
            'website': 'http://shopaz.com',
            'is_active': True
        }
    )
    
    # Përditëso produktet
    products_count = Product.objects.filter(store=aztek_store).count()
    Product.objects.filter(store=aztek_store).update(store=shopaz_store)
    
    print(f'Updated {products_count} products from Aztek to Shopaz')
    print(f'Shopaz store created: {created}')
    
    # Fshi Aztek store
    aztek_store.delete()
    print('Deleted Aztek store')
else:
    print('Aztek store not found - might already be migrated')

# Verifikoj
shopaz_count = Product.objects.filter(store__name='Shopaz').count()
print(f'\nTotal products in Shopaz store: {shopaz_count}')


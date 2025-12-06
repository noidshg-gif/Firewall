import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mywebsite.settings')
django.setup()

from home.models import Product, Store

stores = ['Neptun', 'Aztek']
for store_name in stores:
    store = Store.objects.get(name=store_name)
    products = Product.objects.filter(store=store, name__icontains='iPhone')[:3]
    print(f'\n{store_name} products:')
    for p in products:
        print(f'  {p.name[:50]} - {p.product_url}')


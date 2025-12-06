import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mywebsite.settings')
django.setup()

from home.models import Store, Product, Price
from decimal import Decimal

# Krijo produkte test për Foleja, Neptun, Aztek
# Përdorim URL-e të sakta ose search URLs nëse produkti specifik nuk ekziston
test_products = [
    # Foleja - URL i saktë nga view
    ('Foleja', 'Apple iPhone 17 Pro Max 256GB Deep Blue', 'https://www.foleja.com/ERG-200004291/Celular-Apple-iPhone-17-Pro-Max-256GB-Deep-Blue', 1599.99),
    # Neptun - përdorim search URL
    ('Neptun', 'Apple iPhone 17 Pro Max 256GB Deep Blue', 'https://www.neptun-ks.com/search?q=iPhone+17+Pro+Max', 1620.50),
    # Aztek - përdorim search URL ose homepage
    ('Aztek', 'Apple iPhone 17 Pro Max 256GB Deep Blue', 'http://shopaz.com/index.php?route=product/search&search=iPhone', 1580.00),
    # Produkte të tjera
    ('Foleja', 'Apple iPhone 16 Pro 128GB Black', 'https://www.foleja.com/search?q=iPhone+16+Pro', 1299.99),
    ('Neptun', 'Apple iPhone 16 Pro 128GB Black', 'https://www.neptun-ks.com/search?q=iPhone+16+Pro', 1310.00),
    ('Aztek', 'Apple iPhone 16 Pro 128GB Black', 'http://shopaz.com/index.php?route=product/search&search=iPhone+16', 1285.50),
]

created = 0
for store_name, name, url, price in test_products:
    try:
        store = Store.objects.get(name=store_name)
        product, was_created = Product.objects.get_or_create(
            product_url=url,
            store=store,
            defaults={
                'name': name,
                'is_active': True
            }
        )
        Price.objects.get_or_create(
            product=product,
            defaults={
                'price_euro': Decimal(str(price)),
                'is_available': True
            }
        )
        if was_created:
            created += 1
            print(f'Created: {name} - {store_name} - {price} €')
    except Exception as e:
        print(f'Error creating {name} - {store_name}: {e}')

print(f'\nTotal created: {created} test products')


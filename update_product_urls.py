import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mywebsite.settings')
django.setup()

from home.models import Product, Store

# Përditëso URL-et për produktet test
updates = [
    ('Neptun', 'https://www.neptun-ks.com/test-iphone-16-pro', 'https://www.neptun-ks.com/search?q=iPhone+16+Pro'),
    ('Neptun', 'https://www.neptun-ks.com/product/iphone-17-pro-max', 'https://www.neptun-ks.com/search?q=iPhone+17+Pro+Max'),
    ('Aztek', 'http://shopaz.com/test-iphone-16-pro', 'http://shopaz.com/index.php?route=product/search&search=iPhone+16'),
    ('Aztek', 'http://shopaz.com/product/iphone-17-pro-max', 'http://shopaz.com/index.php?route=product/search&search=iPhone'),
]

for store_name, old_url, new_url in updates:
    try:
        store = Store.objects.get(name=store_name)
        product = Product.objects.get(store=store, product_url=old_url)
        product.product_url = new_url
        product.save()
        print(f'Updated {store_name}: {product.name[:50]} -> {new_url[:60]}...')
    except Product.DoesNotExist:
        print(f'Product not found: {store_name} - {old_url}')
    except Exception as e:
        print(f'Error updating {store_name}: {e}')

print('Done updating URLs')


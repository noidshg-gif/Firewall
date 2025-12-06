import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mywebsite.settings')
django.setup()

from home.models import Product, Store

# Përditëso URL-et që janë search URLs me URL-e më të mira
# Për Neptun dhe Aztek, nëse nuk kemi URL produkti specifik, përdorim search URL të përmirësuar

# Për Neptun - shko te kategori ose search
neptun_store = Store.objects.get(name='Neptun')
neptun_products = Product.objects.filter(store=neptun_store, name__icontains='iPhone')
for p in neptun_products:
    if 'search' in p.product_url:
        # Nëse është search URL, përditëso me një search URL më të mirë që përmban emrin e produktit
        if 'iPhone 17' in p.name:
            new_url = 'https://www.neptun-ks.com/search?q=iPhone+17+Pro+Max'
        elif 'iPhone 16' in p.name:
            new_url = 'https://www.neptun-ks.com/search?q=iPhone+16+Pro'
        else:
            new_url = 'https://www.neptun-ks.com/search?q=iPhone'
        # Nëse URL është i ndryshëm, përditëso
        if p.product_url != new_url:
            # Fshi produktin e vjetër dhe krijo një të ri me URL të ri
            old_url = p.product_url
            p.product_url = new_url
            try:
                p.save()
                print(f'Updated Neptun: {p.name[:40]} -> {new_url}')
            except:
                # Nëse ka conflict, skip
                print(f'Skipped Neptun: {p.name[:40]}')

# Për Aztek
aztek_store = Store.objects.get(name='Aztek')
aztek_products = Product.objects.filter(store=aztek_store, name__icontains='iPhone')
for p in aztek_products:
    if 'search' in p.product_url or 'test' in p.product_url:
        # Përditëso me search URL të përmirësuar
        if 'iPhone 17' in p.name:
            new_url = 'http://shopaz.com/index.php?route=product/search&search=iPhone+17'
        elif 'iPhone 16' in p.name:
            new_url = 'http://shopaz.com/index.php?route=product/search&search=iPhone+16'
        else:
            new_url = 'http://shopaz.com/index.php?route=product/search&search=iPhone'
        if p.product_url != new_url:
            old_url = p.product_url
            p.product_url = new_url
            try:
                p.save()
                print(f'Updated Aztek: {p.name[:40]} -> {new_url}')
            except:
                print(f'Skipped Aztek: {p.name[:40]}')

print('Done fixing URLs')


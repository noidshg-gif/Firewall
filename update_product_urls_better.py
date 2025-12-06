import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mywebsite.settings')
django.setup()

from home.models import Product, Store
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote

# Përditëso URL-et për Neptun dhe Aztek që të jenë search URLs më të mira
# ose përpiqemi të gjejmë URL-e produkti specifik

def find_product_url_on_search_page(store_name, search_term, base_url):
    """Kërko një URL produkti specifik nga faqja e search-it"""
    try:
        if store_name == 'Neptun':
            search_url = f"https://www.neptun-ks.com/search?q={quote(search_term)}"
        elif store_name == 'Aztek':
            search_url = f"http://shopaz.com/index.php?route=product/search&search={quote(search_term)}"
        else:
            return None
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Kërko për linkin e parë produkti
            links = soup.find_all('a', href=True)
            for link in links[:20]:  # Kontrollo 20 linket e para
                href = link.get('href', '')
                # Për Neptun
                if store_name == 'Neptun' and ('/product/' in href or '/p/' in href or '/item/' in href):
                    full_url = href if href.startswith('http') else f"{base_url}{href}"
                    if 'search' not in href.lower():
                        return full_url
                # Për Aztek
                elif store_name == 'Aztek' and ('/product/' in href or '/p/' in href or '/item/' in href or 'route=product/product' in href):
                    full_url = href if href.startswith('http') else f"{base_url}{href}"
                    if 'search' not in href.lower():
                        return full_url
    except:
        pass
    return None

# Përditëso produktet
stores_config = {
    'Neptun': {'base': 'https://www.neptun-ks.com', 'products': []},
    'Aztek': {'base': 'http://shopaz.com', 'products': []}
}

for store_name in ['Neptun', 'Aztek']:
    store = Store.objects.get(name=store_name)
    products = Product.objects.filter(store=store, name__icontains='iPhone')
    
    for product in products:
        # Nëse URL-i aktual është search URL ose test URL
        if 'search' in product.product_url.lower() or 'test' in product.product_url.lower():
            # Provoni të gjeni URL produkti specifik
            search_term = 'iPhone'
            if '17' in product.name:
                search_term = 'iPhone 17 Pro Max'
            elif '16' in product.name:
                search_term = 'iPhone 16 Pro'
            
            # Për momentin, përdorim search URL të përmirësuar
            # Nëse nuk kemi URL produkti specifik
            if store_name == 'Neptun':
                new_url = f"https://www.neptun-ks.com/search?q={quote(search_term)}"
            else:  # Aztek
                new_url = f"http://shopaz.com/index.php?route=product/search&search={quote(search_term)}"
            
            # Përditëso vetëm nëse URL është i ndryshëm
            if product.product_url != new_url:
                try:
                    product.product_url = new_url
                    product.save()
                    print(f'Updated {store_name}: {product.name[:40]} -> {new_url[:70]}...')
                except Exception as e:
                    print(f'Error updating {product.name}: {e}')

print('\nDone updating URLs')


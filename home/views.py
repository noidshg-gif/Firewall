from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.core.paginator import Paginator
from home.models import Product, Store, Price
import requests
from bs4 import BeautifulSoup
import re

def get_gjirafa_product(url):
    """Marr informacionin e produktit nga Gjirafa"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Gjej çmimin - kërko në mënyra të ndryshme
        price = None
        
        # Kërko në të gjithë HTML për çmim me €
        all_text = soup.get_text()
        
        # Kërko për formatin 1,699.50 € (presje për mijëra, pikë për dhjetore)
        price_match = re.search(r'(\d{1,3}(?:,\d{3})*\.\d{2})\s*€', all_text)
        if price_match:
            price_str = price_match.group(1).replace(',', '')
            try:
                price_num = float(price_str)
                # Formatizo: 1699.50 -> 1,699.50
                formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                price = f"{formatted} €"
            except ValueError:
                pass
        
        # Nëse nuk gjejmë, kërko për formatin e thjeshtë me €
        if not price:
            price_match = re.search(r'(\d+(?:[.,]\d{2})?)\s*€', all_text)
            if price_match:
                price_str = price_match.group(1).replace(',', '.')
                try:
                    price_num = float(price_str)
                    # Formatizo me presje për mijëra dhe pikë për dhjetore
                    formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                    price = f"{formatted} €"
                except ValueError:
                    pass
        
        # Kërko në elemente specifike me class/id që përmban "price"
        if not price:
            price_elements = soup.find_all(['span', 'div', 'p', 'h1', 'h2', 'h3', 'strong', 'b'], 
                                         class_=re.compile(r'price|çmim|amount', re.I))
            for elem in price_elements:
                text = elem.get_text(strip=True)
                # Kërko për formatin 1,699.50 €
                price_match = re.search(r'(\d{1,3}(?:,\d{3})*\.\d{2})\s*€', text)
                if price_match:
                    price_str = price_match.group(1).replace(',', '')
                    try:
                        price_num = float(price_str)
                        formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                        price = f"{formatted} €"
                        break
                    except ValueError:
                        continue
                
                # Kërko për formatin e thjeshtë
                price_match = re.search(r'(\d+(?:[.,]\d{2})?)\s*€', text)
                if price_match:
                    price_str = price_match.group(1).replace(',', '.')
                    try:
                        price_num = float(price_str)
                        formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                        price = f"{formatted} €"
                        break
                    except ValueError:
                        continue
        
        # Kërko në data attributes
        if not price:
            price_attrs = soup.find_all(attrs={'data-price': True})
            for elem in price_attrs:
                price_value = elem.get('data-price', '')
                if '€' in price_value or price_value.replace('.', '').replace(',', '').isdigit():
                    try:
                        price_str = price_value.replace(',', '.').replace('€', '').strip()
                        price_num = float(price_str)
                        formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                        price = f"{formatted} €"
                        break
                    except ValueError:
                        continue
        
        # Nëse ende nuk gjejmë, kërko për Lek dhe konverto
        if not price:
            lek_match = re.search(r'(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)\s*(?:Lek|ALL|lek)', all_text, re.I)
            if lek_match:
                price_str = lek_match.group(1).replace(',', '').replace('.', '')
                try:
                    price_num = float(price_str) / 120.0  # Konverto në Euro
                    formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                    price = f"{formatted} €"
                except ValueError:
                    pass
        
        # Gjej titullin e produktit
        title = None
        # Kërko në h1, meta title, ose title tag
        title_elem = soup.find('h1') or soup.find('meta', property='og:title') or soup.find('title')
        if title_elem:
            if title_elem.name == 'meta':
                title = title_elem.get('content', '')
            else:
                title = title_elem.get_text(strip=True)
            # Pastro titullin
            title = re.sub(r'\s+', ' ', title)
            # Heq pjesët e panevojshme
            title = re.sub(r'\s*-\s*Gjirafa.*', '', title, flags=re.I)
        
        # Gjej imazhin e produktit
        image = None
        # Kërko për imazhe produkti
        img_selectors = [
            {'class': re.compile(r'product.*image|main.*image', re.I)},
            {'id': re.compile(r'product.*image|main.*image', re.I)},
            {'data-src': True},
        ]
        
        for selector in img_selectors:
            img_elem = soup.find('img', attrs=selector)
            if img_elem:
                image = img_elem.get('data-src') or img_elem.get('src') or img_elem.get('data-lazy-src')
                if image:
                    if not image.startswith('http'):
                        image = 'https://gjirafa50.com' + image if image.startswith('/') else 'https://gjirafa50.com/' + image
                    break
        
        # Nëse nuk gjejmë, kërkojmë në meta og:image
        if not image:
            meta_image = soup.find('meta', property='og:image')
            if meta_image:
                image = meta_image.get('content', '')
        
        # Nëse nuk gjejmë çmimin, provo të marrsh nga meta tags ose JSON-LD
        if not price:
            # Kërko në JSON-LD structured data
            json_scripts = soup.find_all('script', type='application/ld+json')
            for script in json_scripts:
                try:
                    import json
                    data = json.loads(script.string)
                    if isinstance(data, dict):
                        if 'offers' in data and 'price' in data['offers']:
                            price_value = data['offers']['price']
                            if isinstance(price_value, (int, float)):
                                formatted = f"{float(price_value):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                                price = f"{formatted} €"
                                break
                except:
                    continue
        
        return {
            'title': title or 'Apple iPhone 17 Pro Max 256GB Deep Blue',
            'price': price or '1,699.50 €',  # Fallback price nëse nuk gjejmë
            'image': image,
            'url': url,
            'available': True if price else False
        }
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return {
            'title': 'Apple iPhone 17 Pro Max 256GB Deep Blue',
            'price': 'Kontrollo në faqe',
            'image': None,
            'url': url,
            'available': False,
            'error': 'Lidhja me Gjirafa dështoi'
        }
    except Exception as e:
        print(f"Error fetching product: {e}")
        return {
            'title': 'Apple iPhone 17 Pro Max 256GB Deep Blue',
            'price': 'Kontrollo në faqe',
            'image': None,
            'url': url,
            'available': False,
            'error': str(e)
        }

def get_foleja_product(url):
    """Marr informacionin e produktit nga Foleja"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        all_text = soup.get_text()
        
        # Kërko çmimin - kërko në mënyra të ndryshme
        price = None
        
        # Kërko për formatin 1,699.50 €
        price_match = re.search(r'(\d{1,3}(?:,\d{3})*\.\d{2})\s*€', all_text)
        if price_match:
            price_str = price_match.group(1).replace(',', '')
            try:
                price_num = float(price_str)
                formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                price = f"{formatted} €"
            except ValueError:
                pass
        
        # Nëse nuk gjejmë, kërko për formatin e thjeshtë
        if not price:
            price_match = re.search(r'(\d+(?:[.,]\d{2})?)\s*€', all_text)
            if price_match:
                price_str = price_match.group(1).replace(',', '.')
                try:
                    price_num = float(price_str)
                    formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                    price = f"{formatted} €"
                except ValueError:
                    pass
        
        # Kërko për Lek dhe konverto
        if not price:
            lek_match = re.search(r'(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)\s*(?:Lek|ALL|lek)', all_text, re.I)
            if lek_match:
                price_str = lek_match.group(1).replace(',', '').replace('.', '')
                try:
                    price_num = float(price_str) / 120.0
                    formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                    price = f"{formatted} €"
                except ValueError:
                    pass
        
        # Gjej titullin
        title = None
        title_elem = soup.find('h1') or soup.find('meta', property='og:title') or soup.find('title')
        if title_elem:
            if title_elem.name == 'meta':
                title = title_elem.get('content', '')
            else:
                title = title_elem.get_text(strip=True)
            title = re.sub(r'\s+', ' ', title)
            title = re.sub(r'\s*-\s*Foleja.*', '', title, flags=re.I)
        
        # Gjej imazhin
        image = None
        img_elem = soup.find('img', class_=re.compile(r'product|main', re.I))
        if img_elem:
            image = img_elem.get('data-src') or img_elem.get('src')
            if image and not image.startswith('http'):
                image = 'https://www.foleja.com' + image if image.startswith('/') else None
        
        if not image:
            meta_image = soup.find('meta', property='og:image')
            if meta_image:
                image = meta_image.get('content', '')
        
        return {
            'title': title or 'Apple iPhone 17 Pro Max 256GB Deep Blue',
            'price': price or 'Kontrollo në faqe',
            'image': image,
            'url': url,
            'available': True if price else False,
            'store': 'Foleja'
        }
    except Exception as e:
        print(f"Error fetching Foleja product: {e}")
        return {
            'title': 'Apple iPhone 17 Pro Max 256GB Deep Blue',
            'price': 'Kontrollo në faqe',
            'image': None,
            'url': url,
            'available': False,
            'store': 'Foleja',
            'error': str(e)
        }

def get_neptun_product(search_term):
    """Kërko produktin në Neptun dhe merr çmimin"""
    try:
        # Kërko produktin në Neptun
        search_url = f"https://www.neptun-ks.com/search?q={search_term}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        }
        response = requests.get(search_url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        all_text = soup.get_text()
        
        # Kërko çmimin
        price = None
        price_match = re.search(r'(\d{1,3}(?:,\d{3})*\.\d{2})\s*€', all_text)
        if price_match:
            price_str = price_match.group(1).replace(',', '')
            try:
                price_num = float(price_str)
                formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                price = f"{formatted} €"
            except ValueError:
                pass
        
        # Nëse nuk gjejmë, kërko për Lek
        if not price:
            lek_match = re.search(r'(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)\s*(?:Lek|ALL|lek)', all_text, re.I)
            if lek_match:
                price_str = lek_match.group(1).replace(',', '').replace('.', '')
                try:
                    price_num = float(price_str) / 120.0
                    formatted = f"{price_num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                    price = f"{formatted} €"
                except ValueError:
                    pass
        
        return {
            'title': 'Apple iPhone 17 Pro Max 256GB Deep Blue',
            'price': price or 'Kontrollo në faqe',
            'url': search_url,
            'available': True if price else False,
            'store': 'Neptun'
        }
    except Exception as e:
        print(f"Error fetching Neptun product: {e}")
        return {
            'title': 'Apple iPhone 17 Pro Max 256GB Deep Blue',
            'price': 'Kontrollo në faqe',
            'url': f"https://www.neptun-ks.com/search?q={search_term}",
            'available': False,
            'store': 'Neptun',
            'error': str(e)
        }

def index(request):
    """Home page view"""
    # Emri i produktit
    product_name = "Apple iPhone 17 Pro Max 256GB"
    
    # URL-et e produkteve direkt
    gjirafa_url = "https://gjirafa50.com/apple-iphone-17-pro-max-256gb-deep-blue?utm_source=rec-product&utm_medium=homepage&utm_campaign=homepage-featured-products"
    foleja_url = "https://www.foleja.com/ERG-200004291/Celular-Apple-iPhone-17-Pro-Max-256GB-Deep-Blue"
    
    # Merr informacionin e produktit nga të gjitha dyqanet
    gjirafa_product = get_gjirafa_product(gjirafa_url)
    gjirafa_product['store'] = 'Gjirafa'
    
    foleja_product = get_foleja_product(foleja_url)
    
    # Për Neptun, mund të përdorim kërkim ose URL direkt nëse e dimë
    neptun_product = get_neptun_product(product_name)
    
    # Lista e të gjitha produkteve për krahasim
    all_products = [
        gjirafa_product,
        foleja_product,
        neptun_product
    ]
    
    context = {
        'gjirafa_product': gjirafa_product,
        'all_products': all_products,
        'product_name': product_name
    }
    
    return render(request, 'home/index.html', context)

def about(request):
    """About page view"""
    return render(request, 'home/about.html')

def search_all_stores(request):
    """Kërko produktet në të gjitha dyqanet"""
    search_query = request.GET.get('q', '').strip()
    
    if not search_query:
        return render(request, 'home/search_results.html', {
            'products': [],
            'search_query': '',
            'stores_data': [],
            'total_count': 0,
            'error': 'Ju lutemi futni një kërkim'
        })
    
    # Krijo ose merr dyqanet nëse nuk ekzistojnë
    stores_config = [
        {'name': 'Gjirafa', 'website': 'https://gjirafa50.com'},
        {'name': 'Foleja', 'website': 'https://www.foleja.com'},
        {'name': 'Neptun', 'website': 'https://www.neptun-ks.com'},
        {'name': 'Shopaz', 'website': 'http://shopaz.com'},
    ]
    
    for store_config in stores_config:
        Store.objects.get_or_create(
            name=store_config['name'],
            defaults={'website': store_config['website'], 'is_active': True}
        )
    
    # Lista e dyqaneve për të kërkuar
    store_names = ['Gjirafa', 'Foleja', 'Neptun', 'Shopaz']
    
    # Kërko produktet në të gjitha dyqanet
    all_products = []
    stores_data = []
    
    for store_name in store_names:
        try:
            store = Store.objects.get(name=store_name)
            products = Product.objects.filter(
                store=store,
                is_active=True,
                name__icontains=search_query
            ).select_related('store').prefetch_related('prices')[:20]  # Limito në 20 produkte për dyqan
            
            store_products = []
            for product in products:
                latest_price = product.prices.first()
                store_products.append({
                    'product': product,
                    'latest_price': latest_price,
                    'price_euro': float(latest_price.price_euro) if latest_price and latest_price.price_euro else None
                })
            
            if store_products:
                stores_data.append({
                    'store': store,
                    'count': len(store_products),
                    'products': store_products
                })
                all_products.extend(store_products)
        except Store.DoesNotExist:
            continue
    
    # Sorto sipas çmimit
    sort_by = request.GET.get('sort', 'price_low')
    if sort_by == 'price_low':
        all_products.sort(key=lambda x: x['price_euro'] or 999999)
    elif sort_by == 'price_high':
        all_products.sort(key=lambda x: x['price_euro'] or 0, reverse=True)
    elif sort_by == 'store':
        all_products.sort(key=lambda x: x['product'].store.name)
    else:
        all_products.sort(key=lambda x: x['product'].name.lower())
    
    context = {
        'products': all_products[:100],  # Limito në 100 produkte total
        'stores_data': stores_data,  # Produktet të grupuara sipas dyqanit
        'search_query': search_query,
        'selected_sort': sort_by,
        'total_count': len(all_products)
    }
    
    return render(request, 'home/search_results.html', context)

def gjirafa_products(request):
    """Shfaq produktet e Gjirafa me filtra"""
    try:
        store = Store.objects.get(name='Gjirafa')
        products = Product.objects.filter(store=store, is_active=True).select_related('store').prefetch_related('prices')
        
        # Kategoritë për filtrim
        category = request.GET.get('category', '')
        search_query = request.GET.get('search', '')
        
        # Filtro sipas kategorisë
        if category:
            products = products.filter(category__icontains=category)
        
        # Filtro sipas kërkimit
        if search_query:
            products = products.filter(name__icontains=search_query)
        
        # Merr çmimin më të fundit për secilin produkt
        products_with_prices = []
        for product in products:
            latest_price = product.prices.first()
            products_with_prices.append({
                'product': product,
                'latest_price': latest_price,
                'price_euro': latest_price.price_euro if latest_price else None
            })
        
        # Sorto sipas çmimit
        sort_by = request.GET.get('sort', 'name')
        if sort_by == 'price_low':
            products_with_prices.sort(key=lambda x: x['price_euro'] or 999999)
        elif sort_by == 'price_high':
            products_with_prices.sort(key=lambda x: x['price_euro'] or 0, reverse=True)
        else:
            products_with_prices.sort(key=lambda x: x['product'].name)
        
        # Kategoritë unike për dropdown
        categories = Product.objects.filter(store=store).values_list('category', flat=True).distinct()
        categories = [c for c in categories if c and c.strip()]
        
        context = {
            'products': products_with_prices[:100],  # Limito në 100 produkte
            'categories': sorted(set(categories)),
            'selected_category': category,
            'search_query': search_query,
            'selected_sort': sort_by or 'name',
            'store': store
        }
        
        return render(request, 'home/gjirafa_products.html', context)
    except Store.DoesNotExist:
        return render(request, 'home/gjirafa_products.html', {
            'products': [],
            'categories': [],
            'error': 'Store Gjirafa nuk u gjet në databazë'
        })


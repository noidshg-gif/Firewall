from django.core.management.base import BaseCommand
from home.models import Store, Product, Price
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, quote
from decimal import Decimal
import time


class Command(BaseCommand):
    help = 'Fetch products from Foleja.com'

    def add_arguments(self, parser):
        parser.add_argument(
            '--search-term',
            type=str,
            default='iPhone',
            help='Term to search for (default: iPhone)'
        )
        parser.add_argument(
            '--max-pages',
            type=int,
            default=3,
            help='Maximum number of pages to scrape (default: 3)'
        )

    def handle(self, *args, **options):
        search_term = options['search_term']
        max_pages = options['max_pages']
        
        self.stdout.write(self.style.SUCCESS(f'Starting to fetch "{search_term}" products from Foleja.com...'))
        
        # Krijo ose merr dyqanin Foleja
        store, created = Store.objects.get_or_create(
            name='Foleja',
            defaults={
                'website': 'https://www.foleja.com',
                'is_active': True
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created store: {store.name}'))
        else:
            self.stdout.write(f'Using existing store: {store.name}')
        
        products_found = 0
        products_saved = 0
        
        for page in range(1, max_pages + 1):
            self.stdout.write(f'Scraping page {page}...')
            
            try:
                # Foleja përdor një strukturë të ndryshme për search
                # Provo URL të ndryshme
                search_urls = [
                    f"https://www.foleja.com/kerko?q={quote(search_term)}",
                    f"https://www.foleja.com/search?query={quote(search_term)}",
                    f"https://www.foleja.com/catalogsearch/result/?q={quote(search_term)}",
                ]
                
                response = None
                search_url = None
                
                for url in search_urls:
                    try:
                        headers = {
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                            'Accept-Language': 'sq-AL,sq;q=0.9,en;q=0.8',
                            'Referer': 'https://www.foleja.com/',
                        }
                        response = requests.get(url, headers=headers, timeout=15)
                        if response.status_code == 200:
                            search_url = url
                            break
                    except:
                        continue
                
                # Nëse asnjë URL nuk funksionon, përdor kategori ose skip
                if not response or response.status_code != 200:
                    self.stdout.write(self.style.WARNING(f'Search URLs nuk funksionojnë për Foleja. Duke skipuar...'))
                    continue
                
                # Nëse kemi response, vazhdo
                if not search_url:
                    search_url = search_urls[0]  # Përdor URL-in e parë si fallback
                
                soup = BeautifulSoup(response.content, 'html.parser')
                product_links = self.extract_product_links(soup)
                
                if not product_links:
                    self.stdout.write(self.style.WARNING(f'No products found on page {page}.'))
                    break
                
                self.stdout.write(f'Found {len(product_links)} products on page {page}')
                
                for link in product_links:
                    products_found += 1
                    try:
                        product_data = self.fetch_product_details(link)
                        if product_data:
                            product, created = Product.objects.get_or_create(
                                product_url=link,
                                store=store,
                                defaults={
                                    'name': product_data['name'],
                                    'description': product_data.get('description', ''),
                                    'brand': product_data.get('brand', ''),
                                    'category': product_data.get('category', ''),
                                    'image_url': product_data.get('image_url', ''),
                                    'sku': product_data.get('sku', ''),
                                    'is_active': True
                                }
                            )
                            
                            if product_data.get('price_euro'):
                                Price.objects.create(
                                    product=product,
                                    price_euro=product_data['price_euro'],
                                    price_lek=product_data.get('price_lek'),
                                    original_price=product_data.get('original_price'),
                                    discount_percentage=product_data.get('discount_percentage'),
                                    is_available=product_data.get('is_available', True)
                                )
                                products_saved += 1
                                self.stdout.write(self.style.SUCCESS(f'  ✓ Saved: {product.name[:50]}...'))
                            
                            time.sleep(1)
                    except Exception as e:
                        self.stdout.write(self.style.ERROR(f'  ✗ Error fetching {link}: {str(e)}'))
                        continue
                
                time.sleep(2)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error on page {page}: {str(e)}'))
                continue
        
        self.stdout.write(self.style.SUCCESS(
            f'\nCompleted! Found {products_found} products, saved {products_saved} with prices.'
        ))

    def extract_product_links(self, soup):
        """Ekstrakt linket e produkteve nga faqja e kërkimit"""
        product_links = []
        base_url = 'https://www.foleja.com'
        
        # Kërko për linket e produkteve - mënyra të ndryshme
        links = soup.find_all('a', href=True)
        for link in links:
            href = link.get('href', '')
            # Foleja përdor format të ndryshëm
            if any(x in href for x in ['/ERG-', '/product/', '/p/', '/item/', 'Celular', 'iPhone', 'celular', 'iphone']) and 'search' not in href.lower():
                full_url = urljoin(base_url, href)
                # Kontrollo nëse është URL produkti valid
                if '/ERG-' in href or len([x for x in ['product', 'item', 'p'] if f'/{x}/' in href]) > 0:
                    if full_url not in product_links:
                        product_links.append(full_url)
        
        # Nëse nuk gjejmë, kërko në div/li me klasa produkt
        if not product_links:
            product_items = soup.find_all(['div', 'li', 'article'], class_=re.compile(r'product|item|card', re.I))
            for item in product_items:
                link_elem = item.find('a', href=True)
                if link_elem:
                    href = link_elem.get('href', '')
                    full_url = urljoin(base_url, href)
                    if full_url not in product_links and 'search' not in href.lower():
                        product_links.append(full_url)
        
        return list(set(product_links))[:20]  # Limito në 20 produkte për faqe

    def fetch_product_details(self, url):
        """Merr detajet e produktit"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            all_text = soup.get_text()
            
            # Gjej çmimin
            price_euro = None
            price_lek = None
            price_match = re.search(r'(\d{1,3}(?:,\d{3})*\.\d{2})\s*€', all_text)
            if price_match:
                price_str = price_match.group(1).replace(',', '')
                try:
                    price_euro = Decimal(price_str)
                except:
                    pass
            
            if not price_euro:
                lek_match = re.search(r'(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)\s*(?:Lek|ALL)', all_text, re.I)
                if lek_match:
                    price_str = lek_match.group(1).replace(',', '').replace('.', '')
                    try:
                        price_lek = Decimal(price_str)
                        price_euro = price_lek / Decimal('120.0')
                    except:
                        pass
            
            # Gjej emrin
            name = None
            title_elem = soup.find('h1') or soup.find('meta', property='og:title')
            if title_elem:
                if title_elem.name == 'meta':
                    name = title_elem.get('content', '')
                else:
                    name = title_elem.get_text(strip=True)
                name = re.sub(r'\s+', ' ', name)
                name = re.sub(r'\s*-\s*Foleja.*', '', name, flags=re.I)
            
            # Gjej imazhin
            image_url = None
            img_elem = soup.find('img', class_=re.compile(r'product|main', re.I))
            if img_elem:
                image_url = img_elem.get('data-src') or img_elem.get('src')
                if image_url and not image_url.startswith('http'):
                    image_url = 'https://www.foleja.com' + image_url if image_url.startswith('/') else None
            
            if not image_url:
                meta_image = soup.find('meta', property='og:image')
                if meta_image:
                    image_url = meta_image.get('content', '')
            
            return {
                'name': name or 'Unknown Product',
                'image_url': image_url,
                'price_euro': price_euro,
                'price_lek': price_lek,
                'is_available': price_euro is not None
            }
        except Exception as e:
            print(f"Error: {e}")
            return None


from django.core.management.base import BaseCommand
from home.models import Store, Product, Price
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, quote
from decimal import Decimal
import time


class Command(BaseCommand):
    help = 'Fetch products from Neptun-ks.com'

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
        
        self.stdout.write(self.style.SUCCESS(f'Starting to fetch "{search_term}" products from Neptun-ks.com...'))
        
        store, created = Store.objects.get_or_create(
            name='Neptun',
            defaults={
                'website': 'https://www.neptun-ks.com',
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
                # Neptun përdor strukturë të ndryshme
                search_urls = [
                    f"https://www.neptun-ks.com/search?query={quote(search_term)}",
                    f"https://www.neptun-ks.com/catalogsearch/result/?q={quote(search_term)}",
                    f"https://www.neptun-ks.com/s/?q={quote(search_term)}",
                ]
                
                response = None
                search_url = None
                
                for url in search_urls:
                    try:
                        headers = {
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                            'Accept-Language': 'sq-AL,sq;q=0.9,en;q=0.8',
                            'Referer': 'https://www.neptun-ks.com/',
                        }
                        response = requests.get(url, headers=headers, timeout=15)
                        if response.status_code == 200:
                            search_url = url
                            break
                    except:
                        continue
                
                # Fallback: përdor kategori
                if not response or response.status_code != 200:
                    self.stdout.write(self.style.WARNING(f'Search URL nuk funksionoi, duke kërkuar në kategori...'))
                    search_url = "https://www.neptun-ks.com/celular"
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    }
                    response = requests.get(search_url, headers=headers, timeout=15)
                
                response.raise_for_status()
                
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
                                    'is_active': True
                                }
                            )
                            
                            if product_data.get('price_euro'):
                                Price.objects.create(
                                    product=product,
                                    price_euro=product_data['price_euro'],
                                    price_lek=product_data.get('price_lek'),
                                    is_available=product_data.get('is_available', True)
                                )
                                products_saved += 1
                                self.stdout.write(self.style.SUCCESS(f'  ✓ Saved: {product.name[:50]}...'))
                            
                            time.sleep(1)
                    except Exception as e:
                        self.stdout.write(self.style.ERROR(f'  ✗ Error: {str(e)}'))
                        continue
                
                time.sleep(2)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error on page {page}: {str(e)}'))
                continue
        
        self.stdout.write(self.style.SUCCESS(
            f'\nCompleted! Found {products_found} products, saved {products_saved} with prices.'
        ))

    def extract_product_links(self, soup):
        """Ekstrakt linket e produkteve"""
        product_links = []
        base_url = 'https://www.neptun-ks.com'
        
        links = soup.find_all('a', href=True)
        for link in links:
            href = link.get('href', '')
            if '/product/' in href or '/p/' in href or 'iphone' in href.lower():
                full_url = urljoin(base_url, href)
                if full_url not in product_links and 'search' not in href:
                    product_links.append(full_url)
        
        return list(set(product_links))[:20]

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
            
            name = None
            title_elem = soup.find('h1') or soup.find('meta', property='og:title')
            if title_elem:
                if title_elem.name == 'meta':
                    name = title_elem.get('content', '')
                else:
                    name = title_elem.get_text(strip=True)
                name = re.sub(r'\s+', ' ', name)
                name = re.sub(r'\s*-\s*Neptun.*', '', name, flags=re.I)
            
            image_url = None
            img_elem = soup.find('img', class_=re.compile(r'product|main', re.I))
            if img_elem:
                image_url = img_elem.get('data-src') or img_elem.get('src')
                if image_url and not image_url.startswith('http'):
                    image_url = 'https://www.neptun-ks.com' + image_url if image_url.startswith('/') else None
            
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


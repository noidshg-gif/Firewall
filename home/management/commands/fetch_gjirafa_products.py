from django.core.management.base import BaseCommand
from home.models import Store, Product, Price
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
from decimal import Decimal
import time


class Command(BaseCommand):
    help = 'Fetch iPhone products from Gjirafa50.com'

    def add_arguments(self, parser):
        parser.add_argument(
            '--search-term',
            type=str,
            default='iPhone',
            help='Term to search for on Gjirafa (default: iPhone)'
        )
        parser.add_argument(
            '--max-pages',
            type=int,
            default=5,
            help='Maximum number of pages to scrape (default: 5)'
        )

    def handle(self, *args, **options):
        search_term = options['search_term']
        max_pages = options['max_pages']
        
        self.stdout.write(self.style.SUCCESS(f'Starting to fetch "{search_term}" products from Gjirafa50.com...'))
        
        # Krijo ose merr dyqanin Gjirafa
        store, created = Store.objects.get_or_create(
            name='Gjirafa',
            defaults={
                'website': 'https://gjirafa50.com',
                'is_active': True
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created store: {store.name}'))
        else:
            self.stdout.write(f'Using existing store: {store.name}')
        
        # Kërko produktet
        products_found = 0
        products_saved = 0
        
        for page in range(1, max_pages + 1):
            self.stdout.write(f'Scraping page {page}...')
            
            try:
                # URL për kërkim
                search_url = f"https://gjirafa50.com/search?q={search_term}&page={page}"
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                }
                
                response = requests.get(search_url, headers=headers, timeout=15)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Gjej të gjitha produktet në faqe
                product_links = self.extract_product_links(soup)
                
                if not product_links:
                    self.stdout.write(self.style.WARNING(f'No products found on page {page}. Stopping.'))
                    break
                
                self.stdout.write(f'Found {len(product_links)} products on page {page}')
                
                # Merr detajet e secilit produkt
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
                            
                            # Ruaj çmimin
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
                            
                            # Pause e shkurtër për të mos mbingarkuar serverin
                            time.sleep(1)
                            
                    except Exception as e:
                        self.stdout.write(self.style.ERROR(f'  ✗ Error fetching {link}: {str(e)}'))
                        continue
                
                # Pause midis faqeve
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
        
        # Kërko për linket e produkteve - provo mënyra të ndryshme
        # Mënyra 1: Linket që përmbajnë /product/ ose emra produkti
        links = soup.find_all('a', href=True)
        base_url = 'https://gjirafa50.com'
        
        for link in links:
            href = link.get('href', '')
            full_url = urljoin(base_url, href)
            
            # Kontrollo nëse është link produkti
            if '/product/' in href or re.search(r'/[A-Z]+-\d+/', href) or 'iphone' in href.lower():
                if full_url not in product_links and 'search' not in href:
                    product_links.append(full_url)
        
        # Mënyra 2: Kërko për div/li që përmbajnë produktet
        product_items = soup.find_all(['div', 'li'], class_=re.compile(r'product|item', re.I))
        for item in product_items:
            link_elem = item.find('a', href=True)
            if link_elem:
                href = link_elem.get('href', '')
                full_url = urljoin(base_url, href)
                if full_url not in product_links and 'search' not in href:
                    product_links.append(full_url)
        
        # Hiq duplikatet
        return list(set(product_links))

    def fetch_product_details(self, url):
        """Merr detajet e produktit nga URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            all_text = soup.get_text()
            
            # Gjej emrin e produktit
            name = None
            title_elem = soup.find('h1') or soup.find('meta', property='og:title') or soup.find('title')
            if title_elem:
                if title_elem.name == 'meta':
                    name = title_elem.get('content', '')
                else:
                    name = title_elem.get_text(strip=True)
                name = re.sub(r'\s+', ' ', name)
                name = re.sub(r'\s*-\s*Gjirafa.*', '', name, flags=re.I)
            
            # Gjej çmimin
            price_euro = None
            price_lek = None
            original_price = None
            discount_percentage = None
            
            # Kërko për formatin 1,699.50 €
            price_match = re.search(r'(\d{1,3}(?:,\d{3})*\.\d{2})\s*€', all_text)
            if price_match:
                price_str = price_match.group(1).replace(',', '')
                try:
                    price_euro = Decimal(price_str)
                except:
                    pass
            
            # Kërko për çmim origjinal (për zbritje)
            original_match = re.search(r'(\d{1,3}(?:,\d{3})*\.\d{2})\s*(?:Lek|lek|ALL)', all_text, re.I)
            if original_match and not price_euro:
                price_str = original_match.group(1).replace(',', '').replace('.', '')
                try:
                    price_lek = Decimal(price_str)
                    price_euro = price_lek / Decimal('120.0')
                except:
                    pass
            
            # Gjej imazhin
            image_url = None
            img_elem = soup.find('img', class_=re.compile(r'product|main', re.I))
            if img_elem:
                image_url = img_elem.get('data-src') or img_elem.get('src')
                if image_url and not image_url.startswith('http'):
                    image_url = urljoin('https://gjirafa50.com', image_url)
            
            if not image_url:
                meta_image = soup.find('meta', property='og:image')
                if meta_image:
                    image_url = meta_image.get('content', '')
            
            # Gjej kategori
            category = None
            breadcrumb = soup.find('nav', class_=re.compile(r'breadcrumb', re.I))
            if breadcrumb:
                category = breadcrumb.get_text(strip=True)
            
            # Gjej SKU
            sku = None
            sku_elem = soup.find(string=re.compile(r'SKU|Kod', re.I))
            if sku_elem:
                sku = sku_elem.find_next().get_text(strip=True) if hasattr(sku_elem, 'find_next') else str(sku_elem)
            
            return {
                'name': name or 'Unknown Product',
                'description': '',
                'brand': 'Apple' if 'iphone' in url.lower() else '',
                'category': category or '',
                'image_url': image_url,
                'sku': sku,
                'price_euro': price_euro,
                'price_lek': price_lek,
                'original_price': original_price,
                'discount_percentage': discount_percentage,
                'is_available': price_euro is not None
            }
            
        except Exception as e:
            print(f"Error fetching product details: {e}")
            return None


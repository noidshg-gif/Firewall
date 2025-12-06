from django.core.management.base import BaseCommand
from django.core.management import call_command
import sys


class Command(BaseCommand):
    help = 'Fetch products from all stores (Gjirafa, Foleja, Neptun, Shopaz)'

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
            help='Maximum number of pages to scrape per store (default: 3)'
        )

    def handle(self, *args, **options):
        search_term = options['search_term']
        max_pages = options['max_pages']
        
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS(f'Starting to fetch products from all stores'))
        self.stdout.write(self.style.SUCCESS(f'Search term: {search_term}'))
        self.stdout.write(self.style.SUCCESS(f'Max pages per store: {max_pages}'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        
        stores = [
            'fetch_gjirafa_products',
            'fetch_foleja_products',
            'fetch_neptun_products',
            'fetch_shopaz_products',
        ]
        
        results = {}
        
        for store_command in stores:
            try:
                store_name = store_command.replace("fetch_", "").replace("_products", "").title()
                self.stdout.write(self.style.WARNING(f'\n[FETCH] Fetching from {store_name}...'))
                call_command(
                    store_command,
                    search_term=search_term,
                    max_pages=max_pages
                )
                results[store_command] = 'SUCCESS'
                self.stdout.write(self.style.SUCCESS(f'[OK] {store_command} completed'))
            except Exception as e:
                results[store_command] = f'ERROR: {str(e)}'
                self.stdout.write(self.style.ERROR(f'[ERROR] {store_command} failed: {str(e)}'))
                continue
        
        # Summary
        self.stdout.write(self.style.SUCCESS('\n' + '=' * 60))
        self.stdout.write(self.style.SUCCESS('SUMMARY:'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        for store, result in results.items():
            status = '[OK]' if result == 'SUCCESS' else '[ERROR]'
            self.stdout.write(f'{status} {store}: {result}')
        
        self.stdout.write(self.style.SUCCESS('\n[COMPLETED] All stores processing completed!'))


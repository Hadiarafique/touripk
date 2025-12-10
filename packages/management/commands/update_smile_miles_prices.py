from django.core.management.base import BaseCommand
from packages.models import Package


class Command(BaseCommand):
    help = 'Update Smile Miles Tour package prices from image'

    def handle(self, *args, **kwargs):
        # Based on the Smile Miles Tour image:
        # Fairy Meadows: Solo 25000, Couple 50000
        # Hunza Valley: Solo 25000, Couple 60000
        # Naran Valley: Solo 16000, Couple 40000
        # Neelum Valley: Solo 15500, Couple 38000
        
        updates = [
            ('fairy-meadows-5-days', 25000),
            ('hunza-valley-5-days', 25000),
            ('naran-valley-3-days', 16000),
            ('neelum-valley-3-days', 15500),
        ]
        
        self.stdout.write('Updating Smile Miles Tour package prices...\n')
        
        for slug, price in updates:
            try:
                package = Package.objects.get(slug=slug)
                old_price = package.price_per_person
                package.price_per_person = price
                package.save(update_fields=['price_per_person'])
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ {package.name}: PKR {int(old_price):,} → PKR {price:,}'
                    )
                )
            except Package.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'✗ Package not found: {slug}')
                )
        
        self.stdout.write(self.style.SUCCESS('\n✓ All Smile Miles Tour prices updated!'))
        
        # Display summary
        self.stdout.write('\n' + '='*60)
        self.stdout.write('UPDATED PRICES:')
        self.stdout.write('='*60)
        from packages.models import Company
        company = Company.objects.get(slug='smile-miles-tour')
        for package in company.packages.all().order_by('name'):
            couple_price = int(package.price_per_person * 2)
            if 'hunza-valley-5' in package.slug:
                couple_price = 60000
            elif 'naran-valley' in package.slug:
                couple_price = 40000
            elif 'neelum-valley' in package.slug:
                couple_price = 38000
            elif 'fairy-meadows' in package.slug:
                couple_price = 50000
            
            self.stdout.write(
                f'{package.name}\n'
                f'  Solo: PKR {int(package.price_per_person):,} | '
                f'Couple: PKR {couple_price:,}'
            )

from django.core.management.base import BaseCommand
from packages.models import Package


class Command(BaseCommand):
    help = 'Update package prices to match the images'

    def handle(self, *args, **kwargs):
        # Based on the images provided:
        # Northway Tourism packages - all 3-day tours are PKR 14,800
        # Northway Tourism Hunza 5-day is PKR 22,800
        # Smile Miles Tour packages vary
        
        updates = [
            # Northway Tourism
            ('naran-babusar-top-3-days-northway', 14800),
            ('hunza-naltar-valley-5-days-northway', 22800),
            ('kashmir-arang-kel-3-days-northway', 14800),
            ('kalam-malam-jabba-3-days-northway', 14800),
        ]
        
        for slug, price in updates:
            try:
                package = Package.objects.get(slug=slug)
                old_price = package.price_per_person
                package.price_per_person = price
                package.save(update_fields=['price_per_person'])
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Updated {package.name}: PKR {old_price} → PKR {price}'
                    )
                )
            except Package.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'Package not found: {slug}')
                )
        
        self.stdout.write(self.style.SUCCESS('\nAll prices updated!'))

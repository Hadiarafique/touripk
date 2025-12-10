from django.core.management.base import BaseCommand
from content.models import Product

class Command(BaseCommand):
    help = 'Fix product image references to use available images or placeholders'

    def handle(self, *args, **kwargs):
        self.stdout.write('Fixing product images...\n')
        
        # Map products to available images or None
        image_mapping = {
            'Premium Cashews (Kaju)': None,  # Will use placeholder
            'Dried Figs (Injeer)': None,  # Will use placeholder
            'Mountain Hazelnuts': None,  # Will use placeholder
            'Organic Dry Kiwi': None,  # Will use placeholder
            'Premium Almonds': None,  # Will use placeholder
            'Hunza Dried Apricots': 'products/dried-apricots.jpg',
            'Swat Valley Shawl': 'products/traditional-shawl.jpg',
            'Gilgit Handicraft Box': 'products/handicraft-box.jpg',
        }
        
        updated = 0
        for product_name, image_path in image_mapping.items():
            try:
                product = Product.objects.get(name=product_name)
                if image_path:
                    product.image = image_path
                    self.stdout.write(f'✓ Updated {product_name} -> {image_path}')
                else:
                    product.image = ''  # Empty will show placeholder
                    self.stdout.write(f'✓ Set {product_name} to use placeholder')
                product.save()
                updated += 1
            except Product.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'✗ Product not found: {product_name}'))
        
        self.stdout.write(self.style.SUCCESS(f'\n✓ Updated {updated} products'))

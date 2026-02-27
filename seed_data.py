import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'farmfresh.settings')
django.setup()

from store.models import Category

# Clear existing categories
Category.objects.all().delete()

categories = [
    {'name': 'Fruits', 'slug': 'fruits'},
    {'name': 'Vegetables', 'slug': 'vegetables'},
]

for cat_data in categories:
    Category.objects.get_or_create(name=cat_data['name'], slug=cat_data['slug'])

print("Categories restricted successfully!")

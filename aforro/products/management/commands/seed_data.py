from django.core.management.base import BaseCommand
from faker import Faker
import random

from products.models import Category, Product
from stores.models import Store, Inventory

fake = Faker()


class Command(BaseCommand):
    help = "Seed database with dummy data"

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding data...")

        # Categories
        categories = []
        for _ in range(10):
            cat, _ = Category.objects.get_or_create(
                name=fake.unique.word().capitalize()
            )
            categories.append(cat)

        # Products
        products = []
        for _ in range(1000):
            product = Product.objects.create(
                title=fake.unique.sentence(nb_words=3),
                description=fake.text(),
                price=random.randint(100, 100000),
                category=random.choice(categories)
            )
            products.append(product)

        # Stores
        stores = []
        for _ in range(20):
            store = Store.objects.create(
                name=fake.company(),
                location=fake.city()
            )
            stores.append(store)

        # Inventory
        for store in stores:
            sample_products = random.sample(products, 300)
            for product in sample_products:
                Inventory.objects.create(
                    store=store,
                    product=product,
                    quantity=random.randint(1, 100)
                )

        self.stdout.write(self.style.SUCCESS("Seeding completed successfully"))

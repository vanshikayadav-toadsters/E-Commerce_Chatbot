"""Seed the database with categories and fake products using Faker."""

import asyncio
import random
import re
import uuid

from faker import Faker
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, engine
from app.models.category import Category
from app.models.product import Product

fake = Faker()

CATEGORIES = [
    "Electronics",
    "Clothing",
    "Home & Kitchen",
    "Books",
    "Sports & Outdoors",
    "Beauty & Personal Care",
    "Toys & Games",
    "Health & Wellness",
    "Automotive",
    "Grocery & Gourmet",
    "Jewelry",
    "Pet Supplies",
    "Office Supplies",
    "Musical Instruments",
    "Garden & Outdoor",
]

PRODUCT_TEMPLATES: dict[str, list[str]] = {
    "Electronics": [
        "Wireless {adj} Headphones",
        "{adj} Bluetooth Speaker",
        "Smart {adj} Watch",
        "{adj} USB-C Charger",
        "{adj} Laptop Stand",
        "Portable {adj} Power Bank",
        "{adj} Mechanical Keyboard",
        "{adj} Gaming Mouse",
        "{adj} Webcam HD",
        "{adj} Monitor Light Bar",
    ],
    "Clothing": [
        "{adj} Cotton T-Shirt",
        "{adj} Denim Jacket",
        "{adj} Running Shoes",
        "{adj} Casual Hoodie",
        "{adj} Linen Shirt",
        "{adj} Slim Fit Jeans",
        "{adj} Wool Sweater",
        "{adj} Sports Shorts",
        "{adj} Leather Belt",
        "{adj} Canvas Sneakers",
    ],
    "Home & Kitchen": [
        "{adj} Stainless Steel Knife Set",
        "{adj} Non-Stick Frying Pan",
        "{adj} Ceramic Dinner Set",
        "{adj} Silicone Spatula Set",
        "{adj} Glass Water Bottle",
        "{adj} Bamboo Cutting Board",
        "{adj} Electric Kettle",
        "{adj} Air Fryer",
        "{adj} Coffee Grinder",
        "{adj} Toaster Oven",
    ],
    "Books": [
        "The {adj} Guide to {noun}",
        "{adj} Adventures in {noun}",
        "Mastering {adj} {noun}",
        "The Art of {adj} {noun}",
        "Introduction to {adj} {noun}",
        "{adj} Stories of {noun}",
        "The {adj} Handbook of {noun}",
        "Exploring {adj} {noun}",
        "{adj} Principles of {noun}",
        "The {adj} World of {noun}",
    ],
    "Sports & Outdoors": [
        "{adj} Yoga Mat",
        "{adj} Resistance Bands Set",
        "{adj} Camping Tent",
        "{adj} Hiking Backpack",
        "{adj} Water Bottle",
        "{adj} Fitness Tracker Band",
        "{adj} Jump Rope",
        "{adj} Foam Roller",
        "{adj} Cycling Gloves",
        "{adj} Swimming Goggles",
    ],
    "Beauty & Personal Care": [
        "{adj} Moisturizing Face Cream",
        "{adj} Vitamin C Serum",
        "{adj} Hair Growth Oil",
        "{adj} Sunscreen Lotion SPF 50",
        "{adj} Charcoal Face Wash",
        "{adj} Lip Balm Set",
        "{adj} Perfume Spray",
        "{adj} Nail Polish Kit",
        "{adj} Makeup Brush Set",
        "{adj} Beard Grooming Kit",
    ],
    "Toys & Games": [
        "{adj} Building Blocks Set",
        "{adj} Board Game Collection",
        "{adj} RC Car",
        "{adj} Puzzle Mat",
        "{adj} Action Figure",
        "{adj} Card Game Pack",
        "{adj} Stuffed Animal",
        "{adj} Science Experiment Kit",
        "{adj} Dollhouse Set",
        "{adj} Nerf Blaster",
    ],
    "Health & Wellness": [
        "{adj} Multivitamin Tablets",
        "{adj} Protein Powder",
        "{adj} Omega-3 Capsules",
        "{adj} Probiotics Supplement",
        "{adj} Essential Oil Diffuser",
        "{adj} Digital Thermometer",
        "{adj} Blood Pressure Monitor",
        "{adj} First Aid Kit",
        "{adj} Massage Gun",
        "{adj} Posture Corrector",
    ],
    "Automotive": [
        "{adj} Car Phone Mount",
        "{adj} Dash Camera",
        "{adj} Tire Inflator",
        "{adj} Car Vacuum Cleaner",
        "{adj} Seat Cushion",
        "{adj} Steering Wheel Cover",
        "{adj} LED Headlight Bulbs",
        "{adj} Car Air Freshener",
        "{adj} Trunk Organizer",
        "{adj} Windshield Sun Shade",
    ],
    "Grocery & Gourmet": [
        "{adj} Organic Honey",
        "{adj} Extra Virgin Olive Oil",
        "{adj} Basmati Rice",
        "{adj} Dark Chocolate Bar",
        "{adj} Green Tea Collection",
        "{adj} Mixed Nuts Pack",
        "{adj} Instant Coffee",
        "{adj} Quinoa Grain",
        "{adj} Pasta Variety Pack",
        "{adj} Hot Sauce Set",
    ],
    "Jewelry": [
        "{adj} Silver Chain Necklace",
        "{adj} Gold Stud Earrings",
        "{adj} Charm Bracelet",
        "{adj} Diamond Ring",
        "{adj} Pearl Pendant",
        "{adj} Titanium Watch Band",
        "{adj} Anklet Chain",
        "{adj} Gemstone Brooch",
        "{adj} Cufflinks Set",
        "{adj} Nose Pin",
    ],
    "Pet Supplies": [
        "{adj} Dog Chew Toy",
        "{adj} Cat Scratching Post",
        "{adj} Pet Food Bowl",
        "{adj} Dog Leash",
        "{adj} Cat Litter Box",
        "{adj} Pet Grooming Kit",
        "{adj} Fish Tank Filter",
        "{adj} Bird Cage",
        "{adj} Pet Carrier Bag",
        "{adj} Dog Training Treats",
    ],
    "Office Supplies": [
        "{adj} Ballpoint Pen Set",
        "{adj} Notebook Journal",
        "{adj} Desk Organizer",
        "{adj} Sticky Notes Pack",
        "{adj} Paper Shredder",
        "{adj} Whiteboard Marker Set",
        "{adj} Filing Cabinet",
        "{adj} Stapler Set",
        "{adj} Desk Lamp",
        "{adj} Ergonomic Chair Cushion",
    ],
    "Musical Instruments": [
        "{adj} Acoustic Guitar",
        "{adj} Digital Piano",
        "{adj} Drum Pad",
        "{adj} Ukulele",
        "{adj} Harmonica",
        "{adj} Violin Bow",
        "{adj} Microphone Stand",
        "{adj} Guitar Capo",
        "{adj} Metronome",
        "{adj} Music Stand",
    ],
    "Garden & Outdoor": [
        "{adj} Garden Hose",
        "{adj} Pruning Shears",
        "{adj} Plant Pots Set",
        "{adj} Solar Garden Lights",
        "{adj} Compost Bin",
        "{adj} Lawn Sprinkler",
        "{adj} Weed Barrier Fabric",
        "{adj} Outdoor Thermometer",
        "{adj} Bird Feeder",
        "{adj} Garden Gloves",
    ],
}

ADJECTIVES = [
    "Premium", "Deluxe", "Ultra", "Classic", "Pro", "Elite", "Essential",
    "Advanced", "Compact", "Eco-Friendly", "Durable", "Lightweight",
    "Portable", "Ergonomic", "Heavy-Duty", "Vintage", "Modern", "Sleek",
    "Turbo", "Royal", "Supreme", "Signature", "Artisan", "Nordic",
]

NOUNS = [
    "Programming", "Science", "History", "Philosophy", "Design",
    "Mathematics", "Engineering", "Psychology", "Leadership", "Cooking",
    "Photography", "Music", "Finance", "Travel", "Nature",
]

IMAGE_CATEGORIES = {
    "Electronics": "technics",
    "Clothing": "fashion",
    "Home & Kitchen": "house",
    "Books": "abstract",
    "Sports & Outdoors": "sports",
    "Beauty & Personal Care": "people",
    "Toys & Games": "cats",
    "Health & Wellness": "nature",
    "Automotive": "transport",
    "Grocery & Gourmet": "food",
    "Jewelry": "abstract",
    "Pet Supplies": "animals",
    "Office Supplies": "business",
    "Musical Instruments": "abstract",
    "Garden & Outdoor": "nature",
}


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text


def generate_product_name(category_name: str) -> str:
    templates = PRODUCT_TEMPLATES.get(category_name, ["{adj} Product"])
    template = random.choice(templates)
    adj = random.choice(ADJECTIVES)
    noun = random.choice(NOUNS)
    return template.format(adj=adj, noun=noun)


def price_range_for_category(category_name: str) -> tuple[float, float]:
    ranges = {
        "Electronics": (499, 29999),
        "Clothing": (299, 4999),
        "Home & Kitchen": (199, 9999),
        "Books": (99, 1999),
        "Sports & Outdoors": (199, 7999),
        "Beauty & Personal Care": (149, 3999),
        "Toys & Games": (199, 4999),
        "Health & Wellness": (149, 5999),
        "Automotive": (249, 9999),
        "Grocery & Gourmet": (49, 1999),
        "Jewelry": (499, 49999),
        "Pet Supplies": (99, 3999),
        "Office Supplies": (49, 4999),
        "Musical Instruments": (499, 29999),
        "Garden & Outdoor": (99, 7999),
    }
    return ranges.get(category_name, (99, 4999))


async def seed_categories(session: AsyncSession) -> dict[str, Category]:
    """Insert categories if they don't already exist. Returns a name→Category mapping."""
    existing = (await session.execute(select(Category))).scalars().all()
    existing_names = {c.name for c in existing}
    category_map = {c.name: c for c in existing}

    for name in CATEGORIES:
        if name not in existing_names:
            cat = Category(
                id=uuid.uuid4(),
                name=name,
                slug=slugify(name),
            )
            session.add(cat)
            category_map[name] = cat

    await session.flush()
    print(f"  Categories: {len(category_map)} total ({len(category_map) - len(existing_names)} new)")
    return category_map


async def seed_products(
    session: AsyncSession,
    category_map: dict[str, Category],
    products_per_category: int = 10,
) -> int:
    """Generate fake products for each category. Skips duplicates by slug."""
    existing_slugs_result = await session.execute(select(Product.slug))
    existing_slugs = {row[0] for row in existing_slugs_result}

    created = 0
    for cat_name, category in category_map.items():
        lo, hi = price_range_for_category(cat_name)
        img_cat = IMAGE_CATEGORIES.get(cat_name, "abstract")

        for _ in range(products_per_category):
            name = generate_product_name(cat_name)
            base_slug = slugify(name)

            # Ensure unique slug
            slug = base_slug
            counter = 1
            while slug in existing_slugs:
                slug = f"{base_slug}-{counter}"
                counter += 1
            existing_slugs.add(slug)

            price = round(random.uniform(lo, hi), 2)
            stock = random.randint(0, 200)
            description = fake.paragraph(nb_sentences=random.randint(2, 5))
            image_url = f"https://loremflickr.com/640/480/{img_cat}?lock={random.randint(1, 99999)}"

            product = Product(
                id=uuid.uuid4(),
                name=name,
                slug=slug,
                description=description,
                price=price,
                stock=stock,
                category_id=category.id,
                image_url=image_url,
                is_active=random.choices([True, False], weights=[90, 10])[0],
            )
            session.add(product)
            created += 1

    await session.flush()
    return created


async def main() -> None:
    print("Seeding database...")
    async with AsyncSessionLocal() as session:
        async with session.begin():
            category_map = await seed_categories(session)
            count = await seed_products(session, category_map, products_per_category=10)
            print(f"  Products : {count} created")
    await engine.dispose()
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())

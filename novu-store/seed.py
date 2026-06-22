from database import SessionLocal, engine, Base
import models

Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Clear existing data
db.query(models.Review).delete()
db.query(models.Product).delete()
db.commit()

products = [
    {
        "name": "Minimal Desk Lamp",
        "category": "home",
        "price": 49.99,
        "original_price": 69.99,
        "description": "A sleek, adjustable LED desk lamp with touch dimmer and USB charging port. Perfect for modern workspaces.",
        "specs": {"wattage": "12W", "color_temp": "3000K-6000K", "height": "45cm", "material": "Aluminium"},
        "image_url": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=500",
        "rating": 4.5,
        "review_count": 128,
        "popularity_score": 95
    },
    {
        "name": "Linen Throw Blanket",
        "category": "home",
        "price": 34.99,
        "original_price": None,
        "description": "Soft, breathable linen throw blanket. Ideal for cozy evenings. Available in neutral tones.",
        "specs": {"material": "100% Linen", "size": "130x170cm", "weight": "400g", "washable": "Yes"},
        "image_url": "https://images.unsplash.com/photo-1580301762395-21ce84d00bc6?w=500",
        "rating": 4.7,
        "review_count": 84,
        "popularity_score": 88
    },
    {
        "name": "Ceramic Planter Set",
        "category": "home",
        "price": 27.99,
        "original_price": 39.99,
        "description": "Set of 3 minimalist ceramic planters in graduated sizes. Drainage holes included.",
        "specs": {"sizes": "S/M/L", "material": "Ceramic", "finish": "Matte", "drainage": "Yes"},
        "image_url": "https://images.unsplash.com/photo-1485955900006-10f4d324d411?w=500",
        "rating": 4.3,
        "review_count": 56,
        "popularity_score": 72
    },
    {
        "name": "Pour Over Coffee Set",
        "category": "kitchen",
        "price": 54.99,
        "original_price": 74.99,
        "description": "Complete pour over coffee brewing kit with glass carafe, filters, and precision kettle spout.",
        "specs": {"capacity": "600ml", "material": "Borosilicate Glass", "includes": "Dripper, Carafe, 50 Filters"},
        "image_url": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=500",
        "rating": 4.8,
        "review_count": 203,
        "popularity_score": 98
    },
    {
        "name": "Bamboo Cutting Board",
        "category": "kitchen",
        "price": 22.99,
        "original_price": None,
        "description": "Extra-large bamboo cutting board with juice groove and non-slip feet. Naturally antibacterial.",
        "specs": {"size": "45x30cm", "material": "Bamboo", "thickness": "2cm", "dishwasher_safe": "No"},
        "image_url": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=500",
        "rating": 4.4,
        "review_count": 167,
        "popularity_score": 85
    },
    {
        "name": "Cast Iron Skillet",
        "category": "kitchen",
        "price": 44.99,
        "original_price": 59.99,
        "description": "Pre-seasoned cast iron skillet. Excellent heat retention. Works on all hob types including induction.",
        "specs": {"diameter": "26cm", "weight": "2.3kg", "pre_seasoned": "Yes", "oven_safe": "Up to 260°C"},
        "image_url": "https://images.unsplash.com/photo-1544441893-675973e31985?w=500",
        "rating": 4.9,
        "review_count": 312,
        "popularity_score": 99
    },
    {
        "name": "Yoga Mat Pro",
        "category": "lifestyle",
        "price": 64.99,
        "original_price": 89.99,
        "description": "6mm thick non-slip yoga mat with alignment lines. Eco-friendly TPE material. Includes carry strap.",
        "specs": {"thickness": "6mm", "material": "TPE", "size": "183x61cm", "weight": "1.1kg"},
        "image_url": "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=500",
        "rating": 4.6,
        "review_count": 445,
        "popularity_score": 97
    },
    {
        "name": "Stainless Water Bottle",
        "category": "lifestyle",
        "price": 29.99,
        "original_price": None,
        "description": "500ml double-wall insulated water bottle. Keeps drinks cold 24hr, hot 12hr. Leak-proof lid.",
        "specs": {"capacity": "500ml", "material": "18/8 Stainless Steel", "insulation": "Double Wall", "lid": "Leak-proof"},
        "image_url": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=500",
        "rating": 4.5,
        "review_count": 289,
        "popularity_score": 93
    },
    {
        "name": "Foam Roller",
        "category": "lifestyle",
        "price": 19.99,
        "original_price": 29.99,
        "description": "High-density foam roller for muscle recovery and deep tissue massage. Textured surface.",
        "specs": {"length": "33cm", "diameter": "14cm", "density": "High", "material": "EVA Foam"},
        "image_url": "https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500",
        "rating": 4.2,
        "review_count": 178,
        "popularity_score": 79
    },
    {
        "name": "Leather Notebook",
        "category": "stationery",
        "price": 24.99,
        "original_price": None,
        "description": "A5 genuine leather notebook with 200 pages of cream dot-grid paper. Lay-flat binding.",
        "specs": {"size": "A5", "pages": "200", "paper": "Dot-grid, 100gsm", "binding": "Lay-flat"},
        "image_url": "https://images.unsplash.com/photo-1531346878377-a5be20888e57?w=500",
        "rating": 4.7,
        "review_count": 134,
        "popularity_score": 86
    },
    {
        "name": "Pen Set Luxury",
        "category": "stationery",
        "price": 18.99,
        "original_price": 24.99,
        "description": "Set of 6 premium ballpoint pens in a metal gift box. Smooth 0.7mm tip. Black, blue, red ink.",
        "specs": {"count": "6 pens", "tip": "0.7mm", "ink": "Black, Blue, Red x2 each", "body": "Metal"},
        "image_url": "https://images.unsplash.com/photo-1585336261022-680e295ce3fe?w=500",
        "rating": 4.3,
        "review_count": 91,
        "popularity_score": 74
    },
    {
        "name": "Desk Organiser",
        "category": "stationery",
        "price": 32.99,
        "original_price": 44.99,
        "description": "Modular bamboo desk organiser with 5 compartments. Holds pens, phone, cards, and more.",
        "specs": {"material": "Bamboo", "compartments": "5", "dimensions": "25x15x10cm", "finish": "Natural"},
        "image_url": "https://images.unsplash.com/photo-1593642632559-0c6d3fc62b89?w=500",
        "rating": 4.4,
        "review_count": 67,
        "popularity_score": 81
    }
]

reviews_data = {
    "Minimal Desk Lamp": [
        {"author": "Sarah K.", "rating": 5.0, "title": "Perfect for my home office", "body": "The touch dimmer is brilliant and the USB port is really handy. Build quality feels premium.", "date": "2024-11-12", "verified": True},
        {"author": "James T.", "rating": 4.0, "title": "Good lamp, slightly pricey", "body": "Does what it says. The adjustable arm is smooth and the light is very even. Would buy again.", "date": "2024-10-05", "verified": True},
        {"author": "Priya M.", "rating": 4.5, "title": "Looks great on my desk", "body": "Minimal design exactly as advertised. Arrived well packed. Very happy with purchase.", "date": "2024-09-18", "verified": False}
    ],
    "Pour Over Coffee Set": [
        {"author": "Marco R.", "rating": 5.0, "title": "Best coffee I've ever made at home", "body": "The glass quality is excellent. Makes incredibly smooth coffee. The filters fit perfectly.", "date": "2024-11-20", "verified": True},
        {"author": "Emily W.", "rating": 5.0, "title": "Gift perfect", "body": "Bought as a gift and the recipient loved it. Packaging is beautiful and the set feels premium.", "date": "2024-10-30", "verified": True},
        {"author": "David L.", "rating": 4.5, "title": "Great set, minor issue", "body": "Fantastic quality overall. One filter was slightly misshapen but the rest are perfect.", "date": "2024-09-22", "verified": True}
    ],
    "Cast Iron Skillet": [
        {"author": "Chef Mike", "rating": 5.0, "title": "Restaurant quality at home", "body": "Absolutely incredible heat retention. My steaks have never been better. Worth every penny.", "date": "2024-11-15", "verified": True},
        {"author": "Anna B.", "rating": 5.0, "title": "Heavy but worth it", "body": "Yes it's heavy but that's what makes cast iron so good. Pre-seasoning is solid, already used it 20+ times.", "date": "2024-10-12", "verified": True},
        {"author": "Tom S.", "rating": 4.5, "title": "Great skillet", "body": "Works perfectly on my induction hob. Even heat distribution. Very happy.", "date": "2024-09-08", "verified": False}
    ],
    "Yoga Mat Pro": [
        {"author": "Lisa F.", "rating": 5.0, "title": "Non-slip even when sweaty", "body": "I do hot yoga and this mat does not slip at all. The alignment lines really help my practice.", "date": "2024-11-18", "verified": True},
        {"author": "Raj P.", "rating": 4.0, "title": "Good mat, slight smell initially", "body": "Had a slight rubbery smell for the first week but that faded. Now it's perfect.", "date": "2024-10-25", "verified": True},
        {"author": "Nina C.", "rating": 5.0, "title": "Best mat I've owned", "body": "Used 3 different brands before this. Nothing comes close for grip and cushioning.", "date": "2024-09-30", "verified": True}
    ],
    "Leather Notebook": [
        {"author": "Oliver H.", "rating": 5.0, "title": "Premium feel", "body": "The leather gets better with use. Paper is thick enough that fountain pens don't bleed through.", "date": "2024-11-10", "verified": True},
        {"author": "Sophie D.", "rating": 4.5, "title": "Beautiful notebook", "body": "Exactly as described. The dot grid is very subtle which I prefer. Lay-flat binding works perfectly.", "date": "2024-10-14", "verified": True}
    ]
}

# Insert products
product_map = {}
for p_data in products:
    product = models.Product(**p_data)
    db.add(product)
    db.flush()
    product_map[p_data["name"]] = product.id

db.commit()

# Insert reviews
for product_name, review_list in reviews_data.items():
    product_id = product_map.get(product_name)
    if product_id:
        for r in review_list:
            review = models.Review(product_id=product_id, **r)
            db.add(review)

db.commit()
db.close()

print(f"✅ Seeded {len(products)} products and reviews successfully!")
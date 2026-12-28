"""Seed fallback catalog.

Served only when MongoDB is unreachable / auth fails or returns no
catalog rows, so the storefront shows products without requiring
anyone to fix database credentials first. When Mongo works and has
data, the live database path in catalog.py / resale.py wins.
"""
from copy import deepcopy

_DEPT_ROWS = [
    ("Apparel", ["Women", "Men", "Kids", "Outerwear"]),
    ("Shoes & Footwear", ["Sneakers", "Boots", "Sandals", "Heels"]),
    ("Jewelry & Accessories", ["Necklaces", "Earrings", "Watches", "Sunglasses", "Handbags"]),
    ("Beauty & Personal Care", ["Skincare", "Makeup", "Hair Care", "Fragrance"]),
    ("Home & Kitchen", ["Kitchen", "Bedding", "Decor", "Storage"]),
    ("Electronics", ["Headphones", "Smart Home", "Phone Accessories", "Wearables"]),
    ("Toys & Games", ["Board Games", "Building Sets", "Plush", "Puzzles"]),
    ("Sports & Outdoors", ["Fitness", "Camping", "Cycling", "Water Sports"]),
    ("Automotive", ["Car Care", "Accessories", "Tools"]),
    ("Pet Supplies", ["Dog", "Cat", "Small Pets"]),
    ("Baby & Kids", ["Baby Gear", "Kids Clothing", "School"]),
    ("Health & Wellness", ["Vitamins", "Personal Care", "Fitness"]),
    ("Tools & Home Improvement", ["Power Tools", "Hand Tools", "Paint"]),
    ("Office & School Supplies", ["Notebooks", "Pens", "Desk"]),
]

def _slug(name):
    return name.lower().replace("&", "and").replace(" ", "-")

DEPARTMENTS = [
    {"id": _slug(name), "name": name, "slug": _slug(name),
     "subcategories": subs, "image_url": "", "icon": "", "source": "seed"}
    for name, subs in _DEPT_ROWS
]
_DEPT_NAME = {d["slug"]: d["name"] for d in DEPARTMENTS}

_IMG = "https://images.unsplash.com/photo-{}?auto=format&fit=crop&w=900&q=80"
# name, department slug, subcategory, price, original, brand, featured, unsplash id
_PRODUCT_ROWS = [
    ("Fury Zone Graphic Tee", "apparel", "Women", 24.99, 39.99, "Fury Zone", True, "1521572163474-6864f9cf17ab"),
    ("Classic Leather Jacket", "apparel", "Outerwear", 89.99, 149.99, "Urban Co.", True, "1551028719-00167b16eac5"),
    ("Cozy Knit Sweater", "apparel", "Women", 42.50, 65.00, "Urban Co.", False, "1576871337622-98d48d1cf531"),
    ("Air Runner Sneakers", "shoes-and-footwear", "Sneakers", 79.99, 119.99, "Stride", True, "1542291026-7eec264c27ff"),
    ("Everyday Walking Shoes", "shoes-and-footwear", "Sneakers", 54.99, 79.99, "Stride", False, "1560343090-f0409e92791a"),
    ("Minimalist Watch", "jewelry-and-accessories", "Watches", 59.99, 99.99, "Northline", True, "1523275335684-37898b6baf30"),
    ("Aviator Sunglasses", "jewelry-and-accessories", "Sunglasses", 19.99, 34.99, "Northline", False, "1572635196237-14b3f281503f"),
    ("Leather Tote Handbag", "jewelry-and-accessories", "Handbags", 64.99, 98.00, "Urban Co.", False, "1584917865442-de89df76afd3"),
    ("Glow Skincare Set", "beauty-and-personal-care", "Skincare", 34.99, 52.00, "Lumiere", True, "1620916566398-39f1143ab7be"),
    ("Signature Fragrance", "beauty-and-personal-care", "Fragrance", 48.00, 72.00, "Lumiere", False, "1541643600914-78b084683601"),
    ("Cast Iron Skillet", "home-and-kitchen", "Kitchen", 29.99, 45.99, "Hearth", False, "1585515320310-259814833e62"),
    ("Soft Cotton Bedding Set", "home-and-kitchen", "Bedding", 69.99, 110.00, "Hearth", False, "1522771739844-6a9f6d5f14af"),
    ("Wireless Noise-Cancel Headphones", "electronics", "Headphones", 99.99, 159.99, "Pulse Audio", True, "1505740420928-5e560c06d30e"),
    ("Studio Headphones", "electronics", "Headphones", 74.99, 119.99, "Pulse Audio", False, "1583394838336-acd977736f90"),
    ("Smart Watch Series 5", "electronics", "Wearables", 129.99, 199.99, "Pulse Audio", True, "1546868871-7041f2a55e12"),
    ("Family Board Game Night", "toys-and-games", "Board Games", 27.99, 39.99, "Playhouse", False, "1610890716171-6b1bb98ffd09"),
    ("Building Blocks Creative Set", "toys-and-games", "Building Sets", 39.99, 59.99, "Playhouse", False, "1587654780291-39c9404d746b"),
    ("Insulated Trail Bottle", "sports-and-outdoors", "Camping", 21.99, 32.99, "Trailhead", False, "1602143407151-7111542de6e8"),
    ("Resistance Bands Set", "sports-and-outdoors", "Fitness", 18.99, 29.99, "Trailhead", False, "1598289431512-b97b0917affc"),
    ("Car Care Detailing Kit", "automotive", "Car Care", 32.99, 49.99, "Garage Pro", False, "1607860108855-64acf2078ed9"),
    ("Comfy Dog Bed", "pet-supplies", "Dog", 36.99, 54.99, "Paw & Co.", False, "1541599540903-216a46ca1dc0"),
    ("Kids Backpack", "baby-and-kids", "School", 28.99, 44.99, "Playhouse", False, "1553062407-98eeb64c6a62"),
    ("Daily Wellness Vitamins", "health-and-wellness", "Vitamins", 22.99, 34.99, "Lumiere", False, "1550572017-edd951b55104"),
    ("Cordless Drill Driver", "tools-and-home-improvement", "Power Tools", 84.99, 129.99, "Garage Pro", False, "1504148455328-c376907d081c"),
    ("Hardcover Notebook Duo", "office-and-school-supplies", "Notebooks", 14.99, 22.99, "Northline", False, "1531346878377-a5be20888e57"),
]

PRODUCTS = []
for i, (name, dept, sub, price, orig, brand, featured, img) in enumerate(_PRODUCT_ROWS, 1):
    url = _IMG.format(img)
    PRODUCTS.append({
        "id": f"seed-product-{i}", "name": name, "title": name,
        "description": f"{name} from the Fury Zone store - a featured pick in {_DEPT_NAME.get(dept, dept)}.",
        "price": price, "original_price": orig, "compare_at_price": orig,
        "currency": "USD", "image": url, "image_url": url, "images": [url],
        "department": _DEPT_NAME.get(dept, dept), "department_id": dept,
        "category": sub, "subcategory": sub, "brand": brand, "brand_id": _slug(brand),
        "featured": featured, "rating": 4.6, "review_count": 24 + i,
        "stock": 25, "inventory": 25, "status": "active",
        "tags": [sub.lower(), dept], "source": "seed",
        "created_at": "2026-12-28T00:00:00Z", "updated_at": "2026-12-28T00:00:00Z",
    })

# title, category, condition, price, original, unsplash id
_LISTING_ROWS = [
    ("Vintage Denim Jacket - Like New", "apparel", "like_new", 38.00, 85.00, "1551537482-f2075a1d41f2"),
    ("Designer Handbag - Gently Used", "jewelry-and-accessories", "good", 72.00, 180.00, "1584917865442-de89df76afd3"),
    ("Running Shoes - Worn Twice", "shoes-and-footwear", "like_new", 45.00, 110.00, "1542291026-7eec264c27ff"),
    ("Wireless Headphones - Great Condition", "electronics", "good", 55.00, 129.99, "1505740420928-5e560c06d30e"),
    ("Classic Watch - Resale Find", "jewelry-and-accessories", "good", 40.00, 99.99, "1523275335684-37898b6baf30"),
    ("Leather Jacket - Resale", "apparel", "good", 65.00, 149.99, "1551028719-00167b16eac5"),
]
LISTINGS = []
for i, (title, cat, cond, price, orig, img) in enumerate(_LISTING_ROWS, 1):
    url = _IMG.format(img)
    LISTINGS.append({
        "id": f"seed-listing-{i}", "title": title, "name": title,
        "description": f"{title}. Inspected resale item from LCs The Fury Zone.",
        "price": price, "original_price": orig, "category": cat,
        "department": _DEPT_NAME.get(cat, cat), "department_id": cat,
        "condition": cond, "image": url, "image_url": url, "images": [url],
        "seller_name": "Fury Zone Resale", "seller_id": "fury-zone",
        "status": "active", "source": "seed",
        "created_at": "2026-12-28T00:00:00Z", "updated_at": "2026-12-28T00:00:00Z",
    })

def fallback_departments():
    return deepcopy(DEPARTMENTS)

def fallback_categories(department=None):
    out = []
    for d in DEPARTMENTS:
        if department and department not in (d["slug"], d["name"]):
            continue
        for sub in d["subcategories"]:
            out.append({"id": _slug(sub), "name": sub, "slug": _slug(sub),
                        "department": d["name"], "department_id": d["slug"], "source": "seed"})
    return out

def fallback_brands(department=None):
    seen = {}
    for p in PRODUCTS:
        if department and department not in (p["department_id"], p["department"]):
            continue
        seen[p["brand_id"]] = {"id": p["brand_id"], "name": p["brand"], "slug": p["brand_id"], "source": "seed"}
    return list(seen.values())

def fallback_products(department=None, subcategory=None, brand=None, search=None,
                      featured=None, min_price=None, max_price=None,
                      sort="featured", limit=60, offset=0):
    items = deepcopy(PRODUCTS)
    if department:
        items = [p for p in items if department in (p["department_id"], p["department"])]
    if subcategory:
        items = [p for p in items if subcategory in (p["subcategory"], _slug(p["subcategory"]))]
    if brand:
        items = [p for p in items if brand in (p["brand_id"], p["brand"])]
    if featured:
        items = [p for p in items if p["featured"]]
    if search:
        q = search.lower()
        items = [p for p in items if q in (p["name"] + " " + p["description"]).lower()]
    if min_price is not None:
        items = [p for p in items if p["price"] >= min_price]
    if max_price is not None:
        items = [p for p in items if p["price"] <= max_price]
    if sort == "price_asc":
        items.sort(key=lambda p: p["price"])
    elif sort == "price_desc":
        items.sort(key=lambda p: -p["price"])
    elif sort == "name":
        items.sort(key=lambda p: p["name"])
    else:
        items.sort(key=lambda p: (not p["featured"], p["name"]))
    return items[offset:offset + limit]

def fallback_product(product_id):
    for p in PRODUCTS:
        if p["id"] == product_id:
            return deepcopy(p)
    return None

def fallback_listings(category=None, condition=None, search=None,
                      sort="newest", limit=60, offset=0):
    items = deepcopy(LISTINGS)
    if category:
        items = [x for x in items if category in (x["category"], x["department"], x["department_id"])]
    if condition:
        items = [x for x in items if x["condition"] == condition]
    if search:
        q = search.lower()
        items = [x for x in items if q in (x["title"] + " " + x["description"]).lower()]
    if sort == "price_asc":
        items.sort(key=lambda x: x["price"])
    elif sort == "price_desc":
        items.sort(key=lambda x: -x["price"])
    return items[offset:offset + limit]

def fallback_listing(listing_id):
    for x in LISTINGS:
        if x["id"] == listing_id:
            return deepcopy(x)
    return None

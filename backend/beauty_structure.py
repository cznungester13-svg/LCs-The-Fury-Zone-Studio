"""Health & Beauty restructure (preview only): 100 items across 18
Temu-style Beauty & Personal Care subcategories, real matching photos
from the existing Pixabay cache, unique titles/photos within the
department, Temu-grid style prices/ratings/sold counts."""

BEAUTY_SUBCATEGORIES = [
    ("Fragrance", ["Perfume", "Fragrance", "Cologne", "Perfume Bottle"]),
    ("Wigs & Hair Extensions", ["Wig", "Hair Extensions", "Wigs", "Hair Extension"]),
    ("Makeup", ["Lipstick", "Makeup", "Eyeshadow", "Foundation", "Mascara", "Blush"]),
    ("Body Care", ["Body Lotion", "Body Wash", "Hand Cream", "Soap", "Body Cream"]),
    ("Hair Care", ["Shampoo", "Conditioner", "Hair Oil", "Hair Mask", "Hair Care"]),
    ("Facial Care", ["Face Cream", "Serum", "Face Mask", "Cleanser", "Toner", "Face Roller"]),
    ("Press on Nails", ["Press On Nails", "False Nails", "Nail Tips", "Artificial Nails"]),
    ("Nail Polish", ["Nail Polish", "Gel Nail Polish", "Nail Varnish"]),
    ("Hair Styling Tools", ["Hair Dryer", "Hair Straightener", "Curling Iron", "Hair Brush", "Hair Styling"]),
    ("Foot Hand & Nail Care", ["Hand Cream", "Foot Cream", "Nail File", "Cuticle Oil", "Manicure"]),
    ("Beauty Tools", ["Makeup Brush", "Beauty Sponge", "Tweezers", "Mirror", "Makeup Brushes"]),
    ("Shaving & Hair Removal", ["Razor", "Shaving Cream", "Hair Removal", "Shaver", "Epilator"]),
    ("Nail Tools", ["Nail Clippers", "Nail File", "Cuticle Pusher", "Nail Tools", "Manicure Set"]),
    ("Nail Appliances", ["UV Nail Lamp", "Nail Dryer", "Nail Lamp", "Nail Drill"]),
    ("Makeup Bags & Storage", ["Makeup Bag", "Cosmetic Bag", "Storage Box", "Makeup Organizer"]),
    ("Nail Art", ["Nail Art", "Nail Stickers", "Nail Gems", "Nail Decoration"]),
    ("Personal Care", ["Soap", "Deodorant", "Toothbrush", "Cotton Pads", "Personal Care"]),
    ("False Eyelashes", ["False Eyelashes", "Eyelashes", "Lash Glue", "Eyelash"]),
]
FALLBACK_ITEMS = ["Nail Polish", "Lipstick", "Perfume", "Makeup", "Shampoo", "Face Cream", "Soap", "Hair Brush", "Mirror", "Makeup Brush", "Razor", "Wig", "Eyelashes", "Hand Cream", "Serum", "Mascara"]
ADJECTIVES = ["Glow", "Silky", "Radiant", "Gentle", "Luxury", "Natural", "Sparkling", "Velvet", "Fresh", "Pure", "Shiny", "Soft"]


def _pool(photos, aliases, items, used):
    by_item = {}
    for item in items:
        key = aliases.get(item.lower(), item.lower())
        by_item[item] = [u for u in photos.get(key, []) if u not in used]
    ordered, seen, depth = [], set(), 0
    while True:
        progressed = False
        for item in items:
            urls = by_item.get(item, [])
            if depth < len(urls) and urls[depth] not in seen:
                seen.add(urls[depth]); ordered.append((item, urls[depth])); progressed = True
        if not progressed:
            return ordered
        depth += 1


def restructure_beauty(g):
    photos, load = {}, g.get("_load_photos")
    if callable(load):
        try:
            photos = load() or {}
        except Exception:
            photos = {}
    aliases = g.get("_PHOTO_ALIASES") or {}
    products, listings = g.get("PRODUCTS") or [], g.get("LISTINGS") or []
    kept = [p for p in products if p.get("department_id") != "health-beauty"]
    kept_listings = [p for p in listings if p.get("department_id") != "health-beauty"]
    used, titles, beauty, counts = set(), set(), [], {}
    for idx, (subcat, items) in enumerate(BEAUTY_SUBCATEGORIES):
        target = 6 if idx < 10 else 5
        pairs = _pool(photos, aliases, items, used)
        if len(pairs) < target:
            extra = _pool(photos, aliases, FALLBACK_ITEMS, used | {u for _, u in pairs})
            pairs += [p for p in extra if p[1] not in {u for _, u in pairs}]
        pairs = pairs[:target]
        picture = g.get("_picture")
        while len(pairs) < target:
            item = items[len(pairs) % len(items)]
            url = f"https://loremflickr.com/640/640/beauty,{item.lower().replace(' ', '-')}?lock={3000 + len(beauty) + len(pairs)}"
            pairs.append((item, url + f"#{idx}-{len(pairs)}" if url else url))
        counts[subcat] = len(pairs)
        for i, (item, url) in enumerate(pairs):
            used.add(url)
            n = len(beauty)
            title = f"{ADJECTIVES[(n + i) % len(ADJECTIVES)]} {item} - {subcat}"
            if title in titles:
                title = f"{title} Style {n + 1}"
            titles.add(title)
            price = round(0.99 + (n * 53 % 120) * 0.1, 2)
            beauty.append({
                "id": f"seed-health-beauty-{n + 1}", "name": title, "title": title,
                "description": f"{title} in Health & Beauty ({subcat}) at The Fury Zone. Picture shows a {item.lower()}.",
                "price": price, "original_price": round(price * 2.8, 2), "currency": "USD",
                "image": url, "image_url": url, "images": [url],
                "department": "Health & Beauty", "department_id": "health-beauty",
                "category": "Health & Beauty", "category_id": "health-beauty-cat",
                "subcategory": subcat, "brand": "Fury Zone", "brand_id": "fury-zone",
                "featured": n < 4, "rating": round(4.3 + (n % 7) * 0.1, 1),
                "review_count": 120 + (n * 37 % 900), "stock": 500,
                "sold_count": 300 + (n * 173 % 8000), "status": "active", "is_active": True,
                "variants": [], "tags": ["health-beauty", subcat.lower(), item.lower()], "source": "seed",
                "created_at": "2026-12-28T00:00:00Z", "updated_at": "2026-12-28T00:00:00Z"})
    products[:] = kept + beauty
    listings[:] = kept_listings
    for d in g.get("DEPARTMENTS") or []:
        if (d.get("slug") or d.get("id")) == "health-beauty":
            d["item_count"] = 100
            d["subcategories"] = [name for name, _ in BEAUTY_SUBCATEGORIES]
            d["subcategory_counts"] = counts
            if beauty:
                d["image"] = d["image_url"] = beauty[0]["image_url"]
    return g

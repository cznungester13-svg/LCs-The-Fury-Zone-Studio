"""Home department restructure (preview only).

Top-level Home (not Home & Garden) with Kitchen, Bedroom, Bathroom,
Living Room and Dining Room subdepartments, 60 items each (300 total).
Items are generated from room-appropriate types using the existing real
Pixabay photo cache; titles and photo URLs are unique within Home.
Bed & Bath and Home Decor are kept.
"""

HOME_SUBDEPARTMENTS = [
    {"id": "kitchen", "slug": "kitchen", "name": "Kitchen"},
    {"id": "bedroom", "slug": "bedroom", "name": "Bedroom"},
    {"id": "bathroom", "slug": "bathroom", "name": "Bathroom"},
    {"id": "living-room", "slug": "living-room", "name": "Living Room"},
    {"id": "dining-room", "slug": "dining-room", "name": "Dining Room"},
]
HOME_SUB_SLUGS = [s["slug"] for s in HOME_SUBDEPARTMENTS]

ROOM_ITEMS = {
    "kitchen": ["Coffee Mug", "Cutting Board", "Chef Knife", "Mixing Bowl", "Dish Towel", "Storage Jar", "Spice Rack", "Baking Pan", "Utensil Holder", "Dinnerware Set", "Mug", "Kitchen Towel"],
    "bedroom": ["Bed Sheets", "Pillow", "Blanket", "Duvet", "Throw Pillow", "Curtains", "Area Rug", "Bedside Lamp", "Wall Art", "Picture Frame", "Bedding", "Lamp"],
    "bathroom": ["Bath Towel", "Shower Curtain", "Bath Mat", "Soap Dispenser", "Washcloth", "Bathrobe", "Laundry Basket", "Mirror", "Candle", "Diffuser", "Towel", "Bathroom"],
    "living-room": ["Faux Plant", "Wall Art", "Area Rug", "Candle", "Vase", "String Lights", "Picture Frame", "Wall Clock", "Mirror", "Throw Pillow", "Diffuser", "Lamp"],
    "dining-room": ["Dinnerware Set", "Serving Bowl", "Wine Glasses", "Table Runner", "Placemats", "Vase", "Candle", "Wall Art", "Picture Frame", "Faux Plant", "Dining Table", "Table Setting"],
}
# Fallback types (existing Bed & Bath / Home Decor cache types) used only if a
# room's own photo pool has fewer than 60 unique photos; the item name then
# follows the photo keyword so picture and title still match.
FALLBACK_ITEMS = ["Bed Sheets", "Bath Towel", "Pillow", "Shower Curtain", "Bath Mat", "Blanket", "Bathrobe", "Duvet", "Washcloth", "Soap Dispenser", "Faux Plant", "Wall Art", "Throw Pillow", "Diffuser", "Vase", "Candle", "String Lights", "Picture Frame", "Wall Clock", "Mirror", "Area Rug", "Coffee Mug"]
ADJECTIVES = ["Cozy", "Vintage", "Premium", "Deluxe", "Classic", "Retro", "Mini", "Portable", "Handmade", "Eco", "Soft", "Modern", "Rustic", "Elegant", "Compact", "Durable"]
COLORS = ["Black", "White", "Navy", "Gray", "Red", "Cream", "Sage", "Blush"]


def _pool(photos, aliases, items, used):
    pairs = []
    for item in items:
        key = aliases.get(item.lower(), item.lower())
        for url in photos.get(key, []):
            if url not in used:
                pairs.append((item, url))
    # Round-robin by item type for variety, unique URLs only.
    seen, ordered = set(), []
    by_item = {}
    for item, url in pairs:
        by_item.setdefault(item, []).append(url)
    depth = 0
    while len(ordered) < len(pairs):
        progressed = False
        for item in items:
            urls = by_item.get(item, [])
            if depth < len(urls) and urls[depth] not in seen:
                seen.add(urls[depth])
                ordered.append((item, urls[depth]))
                progressed = True
        if not progressed:
            break
        depth += 1
    return ordered


def restructure_home(g):
    photos = {}
    load = g.get("_load_photos")
    if callable(load):
        try:
            photos = load() or {}
        except Exception:
            photos = {}
    aliases = g.get("_PHOTO_ALIASES") or {}
    products = g.get("PRODUCTS") or []
    listings = g.get("LISTINGS") or []
    kept_products = [p for p in products if p.get("department_id") not in ("home-garden", "home") and p.get("department_id") not in HOME_SUB_SLUGS]
    kept_listings = [p for p in listings if p.get("department_id") not in ("home-garden", "home") and p.get("department_id") not in HOME_SUB_SLUGS]
    used = set()
    titles = set()
    home_products = []
    for room in HOME_SUBDEPARTMENTS:
        slug, name = room["slug"], room["name"]
        pairs = _pool(photos, aliases, ROOM_ITEMS[slug], used)
        if len(pairs) < 60:
            extra = _pool(photos, aliases, FALLBACK_ITEMS, used | {u for _, u in pairs})
            pairs = pairs + [p for p in extra if p[1] not in {u for _, u in pairs}]
        pairs = pairs[:60]
        # Last resort (cache unavailable): labelled placeholder via seed _picture.
        picture = g.get("_picture")
        while len(pairs) < 60:
            item = ROOM_ITEMS[slug][len(pairs) % len(ROOM_ITEMS[slug])]
            url = picture("🏠", item, "Home", len(pairs)) if callable(picture) else ""
            pairs.append((item, url + f"#{slug}-{len(pairs)}" if url else url))
        for i, (item, url) in enumerate(pairs):
            used.add(url)
            adj = ADJECTIVES[(i // 8 + i) % len(ADJECTIVES)]
            color = COLORS[i % len(COLORS)]
            title = f"{name} {color} {adj} {item}"
            if title in titles:
                title = f"{title} Style {i + 1}"
            titles.add(title)
            price = round(3.49 + (i * 37 % 50) * 0.31, 2)
            home_products.append({
                "id": f"seed-home-{slug}-{i + 1}", "name": title, "title": title,
                "description": f"{title} - a {item.lower()} for the {name.lower()} in Home at The Fury Zone. Picture shows a {item.lower()}.",
                "price": price, "original_price": round(price * 3.5, 2), "currency": "USD",
                "image": url, "image_url": url, "images": [url],
                "department": "Home", "department_id": slug,
                "parent_department_id": "home", "subdepartment_id": slug,
                "subdepartment": name, "subdepartment_name": name,
                "category": name, "category_id": slug, "subcategory": item,
                "brand": "Fury Zone", "brand_id": "fury-zone",
                "featured": i < 2, "rating": 4.6, "review_count": 20 + i,
                "stock": 100, "sold_count": 50 + i, "status": "active", "is_active": True,
                "variants": [], "tags": ["home", slug, item.lower()], "source": "seed",
                "created_at": "2026-12-28T00:00:00Z", "updated_at": "2026-12-28T00:00:00Z",
            })
    products[:] = kept_products + home_products
    listings[:] = kept_listings
    subs = []
    for i, room in enumerate(HOME_SUBDEPARTMENTS):
        first = next((p for p in home_products if p["department_id"] == room["slug"]), {})
        subs.append({"id": room["slug"], "slug": room["slug"], "name": room["name"],
                     "parent_department_id": "home", "order": i, "item_count": 60,
                     "subcategories": ROOM_ITEMS[room["slug"]][:6],
                     "image": first.get("image_url", ""), "image_url": first.get("image_url", "")})
    home = {"id": "home", "slug": "home", "name": "Home", "order": 1,
            "item_count": 300, "subdepartments": subs,
            "subcategories": [s["name"] for s in HOME_SUBDEPARTMENTS],
            "image": subs[0]["image"], "image_url": subs[0]["image_url"],
            "icon": "🏠", "source": "seed"}
    departments = g.get("DEPARTMENTS") or []
    rest = [d for d in departments if (d.get("slug") or d.get("id")) not in ("home-garden", "home")]
    pos = 1 if rest and (rest[0].get("slug") or rest[0].get("id")) == "apparel" else 0
    departments[:] = rest[:pos] + [home] + rest[pos:]
    categories = g.get("CATEGORIES")
    if categories is not None:
        others = [c for c in categories if (c.get("slug") or c.get("id")) not in ("home-garden", "home") and (c.get("slug") or c.get("id")) not in HOME_SUB_SLUGS]
        categories[:] = [dict(home)] + [dict(s) for s in subs] + others
    return g

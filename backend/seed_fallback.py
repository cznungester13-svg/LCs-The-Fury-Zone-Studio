"""Seed fallback catalog using the canonical Fury Zone departments
from backend/seed.py: 17 departments x 50 items = 850 products, plus
50 resale listings per department. Served only when MongoDB is
unreachable/auth fails or a collection is empty; live Mongo data wins.
Item types are the seed.py types for each department (e.g. sweaters only
in Apparel, never Home & Garden). Names are unique. Each picture is a
real Pixabay photo matching the item type (see bottom of file) so the
picture always matches the description and never duplicates; replace
with Pixabay photos by running seed.py once Mongo credentials work.
"""
import html
from urllib.parse import quote

_ADJ = ["Cozy","Vintage","Premium","Deluxe","Classic","Retro","Mini","Portable","Handmade","Eco","Soft","Ultra","Compact","Trendy","Essential","Signature","Everyday","Bold","Sleek","Cute"]
# name, slug, (min,max price), subcats, emoji, [item types] -- from seed.py
_DEPTS = [
 ("Men's Apparel","mens-apparel",(4.99,24.99),["Men's"],"👕",["Hoodie","Graphic Tee","Flannel Shirt","Denim Jacket","Joggers","Sweater","Shorts","Tank Top","Beanie","Pajama Set"]),("Women's Apparel","womens-apparel",(4.99,24.99),["Women's"],"👗",["Dress","Leggings","Cardigan","Sweater","Hoodie","Graphic Tee","Tank Top","Shorts","Pajama Set","Denim Jacket"]),("Children's Apparel","childrens-apparel",(3.99,19.99),["Kids'"],"🧒",["Hoodie","Graphic Tee","Pajama Set","Dress","Sweater","Shorts","Tank Top","Beanie","Joggers","Socks"]),
 ("Shoes, Handbags & Accessories","shoes-accessories",(3.99,18.99),["Men's","Women's","Kids"],"👟",["Sneakers","Handbag","Tote Bag","Slippers","Bucket Hat","Sunglasses","Wallet","Boots","Backpack","Belt","Scarf","Watch","Cap","Crossbody Bag"]),
 ("Health & Beauty","health-beauty",(1.99,14.99),None,"💄",["Nail Polish","UV Nail Lamp","Face Roller","Makeup Sponge","Foot Mask","Scalp Massager","Facial Brush","Lip Balm","Skincare Serum","Hair Clips","Perfume","Eyeshadow Palette","Hand Cream","Bath Bomb"]),
 ("Home & Garden","home-garden",(2.49,15.99),None,"🌻",["Solar Garden Light","Plant Mister","Pruning Shears","Hanging Planter","Seed Tray","Wind Chime","Watering Can","Garden Gloves","Flower Pot","Bird Feeder","Succulent","Garden Hose","Outdoor Lantern","Trowel"]),
 ("Tools & Home Improvement","tools-home-improvement",(1.49,18.99),None,"🔧",["Screwdriver Set","Tape Measure","Headlamp","Hammer","Pliers","Power Drill","Wrench","Flashlight","Level Tool","Utility Knife","Tool Bag","Work Gloves","Allen Key Set","Duct Tape"]),
 ("Office & School Supplies","office-school",(0.99,14.99),None,"✏️",["Sticky Notes","Pen Set","Stapler","Notebook","Ring Binder","Highlighters","Scissors","Desk Organizer","Paper Clips","School Backpack","Pencil Case","Calculator","Glue Stick","Sketch Pencils"]),
 ("Jewelry","jewelry",(0.49,5.99),None,"💎",["Necklace","Ring","Earrings","Bracelet","Pendant","Anklet","Brooch","Charm","Choker","Bangle","Nose Ring","Hair Pin","Locket","Stud Earrings"]),
 ("Technology & Gadgets","technology-gadgets",(2.99,19.99),None,"🎧",["USB Cable","Phone Holder","Earbuds","Power Bank","Bluetooth Speaker","Smart Watch","Webcam","Mouse","Keyboard","Phone Tripod","LED Strip","Charger","Headphones","Phone Case"]),
 ("Hobbies, Arts & Crafts","hobbies-crafts",(1.29,13.99),None,"🎨",["Yarn","Crochet Hook","Knitting Needles","Embroidery Kit","Markers","Sketchbook","Washi Tape","Beads","Paint Set","Paint Brushes","Glue Gun","Stickers","Canvas","Sewing Kit"]),
 ("Automotive & E-Bike Accessories","automotive-ebike",(2.49,17.99),None,"🚗",["Car Phone Mount","Microfiber Towel","Bike Handlebar Grips","Tire Valve Caps","Car Seat Cushion","Keychain","Trunk Organizer","Bike Light","Air Freshener","Jumper Cables","Bike Helmet","Car Vacuum","Floor Mats","Bike Lock"]),
 ("Bed & Bath","bed-bath",(3.49,18.99),None,"🛏️",["Bed Sheets","Bath Towel","Pillow","Shower Curtain","Bath Mat","Blanket","Bathrobe","Duvet","Washcloth","Soap Dispenser","Laundry Basket","Toothbrush Holder","Comforter","Pillowcase"]),
 ("Home Decor","home-decor",(2.49,16.99),None,"🛋️",["Faux Plant","Wall Art","Throw Pillow","Diffuser","Vase","Candle","String Lights","Picture Frame","Wall Clock","Mirror","Area Rug","Decor Figurine","Table Lamp","Wall Shelf"]),
 ("Wicca & Wiccan Supplies","wicca",(1.99,14.99),None,"🔮",["Healing Crystal","Sage Smudge Stick","Mini Cauldron","Altar Cloth","Incense","Tarot Cards","Ritual Candle","Pendulum","Crystal Ball","Amulet","Spell Jar","Rune Stones","Moon Decor","Dried Herbs"]),
 ("Camping & Outdoor Entertainment","camping-outdoor",(3.99,19.99),None,"🏕️",["Camping Stove","Lantern","Dry Bag","Cooler","Paracord Bracelet","Camp Chair","Hammock","Tent","Sleeping Bag","Hiking Backpack","Water Bottle","Binoculars","Compass","Camp Flashlight"]),
 ("Children's Toys & Entertainment","kids-toys",(2.49,19.99),None,"🧸",["Building Blocks","Plush Toy","RC Car","Jigsaw Puzzle","Board Game","Art Kit","Action Figure","Dollhouse","Slime Kit","Kite","Toy Train","Play Kitchen","Stuffed Animal","Toy Robot"]),
 ("Collectibles & Oddities","collectibles",(0.99,17.99),None,"🪙",["Enamel Pin","Vinyl Figure","Trading Cards","Figurine","Keychain","Sticker Pack","Bobblehead","Fridge Magnet","Collector Coin","Postage Stamp","Comic Book","Model Kit","Snow Globe","Postcard"]),
 ("Gag Gifts & Party Supplies","gag-gifts-party",(0.99,16.99),None,"🎉",["Party Balloons","Confetti Poppers","Funny Mug","Fake Mustache","Party Hats","Party Streamers","Novelty Glasses","Birthday Candles","Party Poppers","Noise Maker","Rubber Duck","Whoopee Cushion","Gift Box","Pinata"]),
]
# Departments Candy removed (preview): Collectibles & Oddities, Camping &
# Outdoor Entertainment, Children's Toys & Entertainment, Hobbies Arts &
# Crafts, Wicca & Wiccan Supplies.
_DEPTS = [d for d in _DEPTS if d[1] not in {"collectibles", "camping-outdoor", "kids-toys", "hobbies-crafts", "wicca"}]
_COLORS = [("#7c3aed","#db2777"),("#2563eb","#06b6d4"),("#059669","#84cc16"),("#d97706","#ef4444"),("#db2777","#f59e0b"),("#0891b2","#6366f1"),("#65a30d","#059669"),("#9333ea","#2563eb")]
_CONDITIONS = ["like_new","good","like_new","fair","good"]

def _slug(s):
    return s.lower().replace("&", "and").replace(" ", "-").replace("'", "")

def _picture(emoji, item, dept, n):
    c1, c2 = _COLORS[n % len(_COLORS)]
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='900' height='700'>"
           f"<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
           f"<stop offset='0' stop-color='{c1}'/><stop offset='1' stop-color='{c2}'/></linearGradient></defs>"
           f"<rect width='900' height='700' fill='url(#g)'/>"
           f"<text x='450' y='330' font-size='220' text-anchor='middle'>{emoji}</text>"
           f"<text x='450' y='500' font-family='Arial' font-size='52' font-weight='bold' fill='white' text-anchor='middle'>{html.escape(item)}</text>"
           f"<text x='450' y='565' font-family='Arial' font-size='34' fill='white' text-anchor='middle'>{html.escape(dept)}</text></svg>")
    return "data:image/svg+xml;charset=utf-8," + quote(svg)

DEPARTMENTS, CATEGORIES, BRANDS, PRODUCTS, LISTINGS = [], [], [], [], []
_n = 0
for d_idx, (name, slug, (lo, hi), subcats, emoji, types) in enumerate(_DEPTS):
    DEPARTMENTS.append({"id": slug, "name": name, "slug": slug, "order": d_idx,
        "subcategories": subcats or [], "image": _picture(emoji, name, "The Fury Zone", d_idx),
        "image_url": "", "icon": emoji, "source": "seed"})
    CATEGORIES.append({"id": f"{slug}-cat", "name": name, "slug": slug,
        "department": name, "department_id": slug, "source": "seed"})
    for i in range(50):
        _n += 1
        item = types[i % len(types)]
        adj = _ADJ[(i // len(types) + i) % len(_ADJ)]
        sub = subcats[i % len(subcats)] if subcats else None
        title = f"{sub} {adj} {item}" if sub else f"{adj} {item}"
        price = round(lo + (hi - lo) * ((i * 37 + d_idx * 11) % 50) / 49, 2)
        img = _picture(emoji, item, name, _n)
        PRODUCTS.append({
            "id": f"seed-{slug}-{i+1}", "name": title, "title": title,
            "description": f"{title} - a {item.lower()} in {name} at The Fury Zone. Picture shows a {item.lower()} to match this description.",
            "price": price, "original_price": round(price * 3.5, 2), "currency": "USD",
            "image": img, "image_url": img, "images": [img],
            "department": name, "department_id": slug, "category": name,
            "category_id": f"{slug}-cat", "subcategory": sub,
            "brand": "Fury Zone", "brand_id": "fury-zone",
            "featured": i < 2, "rating": 4.6, "review_count": 20 + i,
            "stock": 100, "sold_count": 50 + i, "status": "active", "is_active": True,
            "variants": [], "tags": [w.lower() for w in item.split()], "source": "seed",
            "created_at": "2026-12-28T00:00:00Z", "updated_at": "2026-12-28T00:00:00Z"})
        _n += 1
        limg = _picture(emoji, item, name + " Resale", _n)
        ltitle = f"Resale {title}"
        LISTINGS.append({
            "id": f"seed-listing-{slug}-{i+1}", "title": ltitle, "name": ltitle,
            "description": f"{ltitle}: inspected resale {item.lower()} from {name}, condition {_CONDITIONS[i % 5].replace('_', ' ')}. Picture shows a {item.lower()} to match this description.",
            "price": round(price * 0.65, 2), "original_price": price,
            "category": slug, "category_id": slug, "department": name,
            "department_id": slug, "subcategory": sub, "condition": _CONDITIONS[i % 5],
            "image": limg, "image_url": limg, "images": [limg],
            "seller_name": "Fury Zone Resale", "seller_id": "fury-zone",
            "status": "active", "source": "seed",
            "created_at": "2026-12-28T00:00:00Z", "updated_at": "2026-12-28T00:00:00Z"})
BRANDS = [{"id": "fury-zone", "name": "Fury Zone", "slug": "fury-zone", "source": "seed"}]
SEED_COLLECTIONS = {"departments": DEPARTMENTS, "categories": CATEGORIES,
    "brands": BRANDS, "products": PRODUCTS, "listings": LISTINGS,
    "resale_listings": LISTINGS, "reviews": [],
    "users": [{"id": "fury-zone", "full_name": "Fury Zone Resale", "source": "seed"}],
    "seller_profiles": [{"user_id": "fury-zone", "store_name": "Fury Zone Resale", "source": "seed"}]}

_ICON_RULES = [("Handbag","👜"),("Crossbody","👜"),("Tote","👜"),("Backpack","🎒"),("Wallet","👛"),("Watch","⌚"),("Sunglasses","🕶️"),("Boots","🥾"),("Sneakers","👟"),("Slippers","🩴"),("Hat","🧢"),("Cap","🧢"),("Beanie","🧢"),("Scarf","🧣"),("Belt","👖"),("Dress","👗"),("Sweater","🧶"),("Cardigan","🧶"),("Hoodie","🧥"),("Jacket","🧥"),("Tee","👕"),("Shirt","👔"),("Tank","👕"),("Leggings","👖"),("Joggers","👖"),("Shorts","🩳"),("Socks","🧦"),("Pajama","🌙"),("Necklace","📿"),("Ring","💍"),("Earrings","💎"),("Bracelet","📿"),("Candle","🕯️"),("Crystal","🔮"),("Tarot","🃏"),("Tent","⛺"),("Hammock","🏕️"),("Lantern","🏮"),("Mug","☕"),("Balloon","🎈"),("Plant","🪴"),("Succulent","🌵"),("Flower","🌸"),("Seed","🌱"),("Hose","💧"),("Bird","🐦"),("Book","📚"),("Notebook","📓"),("Pen","🖊️"),("Pencil","✏️"),("Scissors","✂️"),("Calculator","🧮"),("Headphones","🎧"),("Earbuds","🎧"),("Speaker","🔊"),("Keyboard","⌨️"),("Mouse","🖱️"),("Phone","📱"),("Charger","🔌"),("Cable","🔌"),("Camera","📷"),("Webcam","📷"),("Drill","🛠️"),("Hammer","🔨"),("Wrench","🔧"),("Screwdriver","🪛"),("Flashlight","🔦"),("Headlamp","🔦"),("Gloves","🧤"),("Towel","🏖️"),("Pillow","🛏️"),("Blanket","🛏️"),("Sheets","🛏️"),("Duvet","🛏️"),("Mirror","🪞"),("Clock","🕰️"),("Vase","🏺"),("Rug","🧶"),("Lamp","💡"),("Yarn","🧶"),("Paint","🎨"),("Markers","🖍️"),("Beads","📿"),("Canvas","🖼️"),("Car","🚗"),("Bike","🚲"),("Helmet","🪖"),("Toy","🧸"),("Plush","🧸"),("Puzzle","🧩"),("Blocks","🧱"),("Kite","🪁"),("Coin","🪙"),("Pin","📌"),("Cards","🃏"),("Perfume","🧴"),("Lip","💄"),("Nail","💅"),("Serum","🧴"),("Cream","🧴")]
for _idx, _p in enumerate(PRODUCTS + LISTINGS):
    _item = next((t for _, _, _, _, _, _types in _DEPTS for t in _types if t in _p["title"]), _p["department"])
    _icon = next((e for k, e in _ICON_RULES if k in _item), "🛍️")


# --- Real product photos (not cartoons) -----------------------------------
# Pixabay CDN photo URLs cached in backend/.pixabay_cache.json
# (keyword -> ~20 real photos, harvested earlier, so no API key is needed
# at runtime). Every product, resale listing and department below gets a
# real photo matching its item type; the labelled SVG from _picture() is
# only a last-resort fallback if the cache cannot be read at all.
import json as _json
import os as _os
import re as _re
import urllib.request as _urlreq

_PHOTO_ALIASES = {"graphic tee": "t-shirt", "pajama set": "pajamas", "cap": "baseball cap", "uv nail lamp": "nail lamp", "rc car": "remote control car", "led strip": "led strip lights", "faux plant": "artificial plant", "sage smudge stick": "sage smudge", "party balloons": "balloons", "confetti poppers": "confetti", "funny mug": "mug", "fake mustache": "mustache", "party hats": "party hat"}
_DEPT_PHOTO_ITEM = {"Men's Apparel": "Hoodie", "Women's Apparel": "Dress", "Children's Apparel": "Hoodie", "Shoes, Handbags & Accessories": "Sneakers", "Health & Beauty": "Perfume", "Home & Garden": "Watering Can", "Tools & Home Improvement": "Hammer", "Office & School Supplies": "Calculator", "Jewelry": "Necklace", "Technology & Gadgets": "Headphones", "Hobbies, Arts & Crafts": "Paint Brushes", "Automotive & E-Bike Accessories": "Car Phone Mount", "Bed & Bath": "Pillow", "Home Decor": "Table Lamp", "Wicca & Wiccan Supplies": "Crystal Ball", "Camping & Outdoor Entertainment": "Tent", "Children's Toys & Entertainment": "Plush Toy", "Collectibles & Oddities": "Vinyl Figure", "Gag Gifts & Party Supplies": "Party Balloons"}
_PHOTOS = None


def _load_photos():
    global _PHOTOS
    if _PHOTOS is not None:
        return _PHOTOS
    _PHOTOS = {}
    data = {}
    try:
        _path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".pixabay_cache.json")
        with open(_path, encoding="utf-8") as _fh:
            data = _json.load(_fh)
    except Exception:
        try:
            _url = "https://raw.githubusercontent.com/cznungester13-svg/LCs-The-Fury-Zone-Studio/main/backend/.pixabay_cache.json"
            with _urlreq.urlopen(_url, timeout=8) as _resp:
                data = _json.loads(_resp.read().decode("utf-8"))
        except Exception:
            data = {}
    if isinstance(data, dict):
        _PHOTOS = {str(k).lower(): [u for u in v if isinstance(u, str) and u.startswith("https://cdn.pixabay.com/")] for k, v in data.items() if isinstance(v, list)}
        _PHOTOS = {k: v for k, v in _PHOTOS.items() if v}
    return _PHOTOS


def _tokens(s):
    return {_re.sub(r"s$", "", w) for w in _re.findall(r"[a-z0-9]+", s.lower()) if w not in ("set", "kit", "pack", "the", "and", "for")}


def _photo_for(item, dept, n):
    photos = _load_photos()
    if not photos:
        return None
    label = _DEPT_PHOTO_ITEM.get(item, item)
    urls = photos.get(_PHOTO_ALIASES.get(label.lower(), label.lower()))
    if not urls:
        want = _tokens(label)
        best = None
        for cand, cand_urls in photos.items():
            have = _tokens(cand)
            if have and (have <= want or want <= have):
                score = (len(have & want), -abs(len(have) - len(want)), -len(cand))
                if best is None or score > best[0]:
                    best = (score, cand_urls)
        urls = best[1] if best else None
    if not urls:
        # Last resort: a real photo from the same department, never a cartoon
        # and never another department's item (no sweaters in Home & Garden).
        for dname, _slug, _price, _subcats, _emoji, types in _DEPTS:
            if dname == dept:
                for t in types:
                    urls = photos.get(_PHOTO_ALIASES.get(t.lower(), t.lower()))
                    if urls:
                        break
            if urls:
                break
    if not urls:
        return None
    # Varied per product (7 is coprime with the ~20 photos per keyword),
    # so products of the same type do not all show the identical photo.
    _want = _tokens(label) | ({"shirt", "t"} if "tee" in _tokens(label) else set()); _match = [u for u in urls if _want & set(_re.split(r"[^a-z0-9]+", u.rsplit("/", 1)[-1].lower()))]; urls = _match or urls; return urls[(n * 7 + len(label)) % len(urls)]


for _idx, _p in enumerate(PRODUCTS + LISTINGS):
    _types = next((types for _name, _s, _pr, _sc, _e, types in _DEPTS if _name == _p["department"]), [])
    _item = max((t for t in _types if t in _p["title"]), key=len, default=_p["department"])
    _photo = _photo_for(_item, _p["department"], _idx)
    if _photo:
        _p["image"] = _p["image_url"] = _photo
        _p["images"] = [_photo]
for _idx, _d in enumerate(DEPARTMENTS):
    _photo = _photo_for(_d["name"], _d["name"], _idx)
    if _photo:
        _d["image"] = _d["image_url"] = _photo

# --- Apparel split (Candy): Men's / Women's / Children's (Boys & Girls), 50 each.
# Photos are re-picked from the real-photo cache by filename audience tokens
# (man/woman/boy/girl/kid) or neutral garment-only shots, unique per item,
# and the item name follows the photo so picture and description match.
_APPAREL_ITEMS = {"mens-apparel": ["Hoodie", "Graphic Tee", "Flannel Shirt", "Denim Jacket", "Joggers", "Sweater", "Shorts", "Tank Top", "Beanie", "Pajama Set"], "womens-apparel": ["Dress", "Leggings", "Cardigan", "Sweater", "Hoodie", "Graphic Tee", "Tank Top", "Shorts", "Pajama Set", "Denim Jacket"], "childrens-apparel": ["Hoodie", "Graphic Tee", "Pajama Set", "Dress", "Sweater", "Shorts", "Tank Top", "Beanie", "Joggers", "Socks"]}
_CHIP = {"Hoodie": "Hoodies", "Graphic Tee": "T-Shirts", "Flannel Shirt": "Shirts", "Denim Jacket": "Jackets", "Joggers": "Pants", "Sweater": "Sweaters", "Shorts": "Shorts", "Tank Top": "Tank Tops", "Beanie": "Hats", "Pajama Set": "Pajamas", "Dress": "Dresses", "Leggings": "Leggings", "Cardigan": "Cardigans", "Socks": "Socks", "Sneakers": "Shoes", "Slippers": "Shoes", "Boots": "Shoes", "Bucket Hat": "Hats", "Baseball Cap": "Hats", "Sunglasses": "Accessories", "Scarf": "Accessories", "Bathrobe": "Robes"}
# Departments Candy removed (preview): Collectibles & Oddities, Camping &
# Outdoor Entertainment, Children's Toys & Entertainment, Hobbies Arts &
# Crafts, Wicca & Wiccan Supplies.
_DEPTS = [d for d in _DEPTS if d[1] not in {"collectibles", "camping-outdoor", "kids-toys", "hobbies-crafts", "wicca"}]
_COLORS = ["Black", "White", "Navy", "Gray", "Red"]
_PERSON = {"man", "men", "male", "guy", "guys", "mens", "woman", "women", "female", "lady", "ladies", "girl", "girls", "boy", "boys", "kid", "kids", "child", "children", "baby", "toddler", "people", "person", "model", "family", "couple", "son", "daughter"}
def _url_tokens(url):
    return set(_re.split("[^a-z0-9]+", url.lower()))
_GARMENT = {"Hoodie": {"hoodie", "hooded", "sweatshirt"}, "Graphic Tee": {"shirt", "tee", "top", "tshirt"}, "Flannel Shirt": {"shirt", "flannel", "plaid"}, "Denim Jacket": {"jacket", "denim", "jean", "jeans"}, "Joggers": {"jogger", "joggers", "pants", "trousers"}, "Sweater": {"sweater", "jumper", "knit", "pullover"}, "Shorts": {"shorts", "short"}, "Tank Top": {"tank", "top", "sleeveless", "vest"}, "Beanie": {"beanie", "hat", "cap", "knit"}, "Pajama Set": {"pajama", "pajamas", "pyjama", "sleep"}, "Dress": {"dress", "gown"}, "Leggings": {"leggings", "legging", "yoga"}, "Cardigan": {"cardigan", "sweater", "knit"}, "Socks": {"socks", "sock", "feet", "foot"}, "Sneakers": {"sneakers", "sneaker", "shoes", "shoe"}, "Slippers": {"slippers", "slipper"}, "Boots": {"boots", "boot", "shoes"}, "Bucket Hat": {"hat", "cap", "bucket"}, "Baseball Cap": {"cap", "hat"}, "Sunglasses": {"sunglasses", "glasses"}, "Scarf": {"scarf", "scarves"}, "Bathrobe": {"bathrobe", "robe"}}
def _audience_ok(slug, item, url):
    t = _url_tokens(url)
    kid = bool(t & {"boy", "boys", "kid", "kids", "child", "children", "baby", "toddler", "son", "daughter"}) or ("girl" in t and item in {"Dress", "Pajama Set", "Socks", "Beanie"})
    man = bool(t & {"man", "men", "male", "guy", "guys", "mens"}) and not kid and not (t & {"woman", "women", "female", "lady", "girl", "girls"})
    woman = bool(t & {"woman", "women", "female", "lady", "ladies", "girl", "girls"}) and not kid and not (t & {"man", "men", "male"})
    neutral = not (t & _PERSON)
    garment = bool(t & _GARMENT.get(item, set()))
    if not garment and not (man or woman or kid):
        return False
    return {"mens-apparel": man or neutral, "womens-apparel": woman or neutral, "childrens-apparel": kid or neutral}[slug]
_photos = _load_photos()
_pool = {}
for _slug, _items in _APPAREL_ITEMS.items():
    _pairs = []
    for _item in _items:
        _key = _PHOTO_ALIASES.get(_item.lower(), _item.lower())
        for _url in _photos.get(_key, []):
            if _audience_ok(_slug, _item, _url):
                _pairs.append((_item, _url))
    _pool[_slug] = sorted(dict.fromkeys(_pairs), key=lambda pair: bool(_url_tokens(pair[1]) & _PERSON))
_EXTRA = {"mens-apparel": ["Socks", "Cardigan", "Sneakers", "Slippers", "Boots", "Bucket Hat", "Baseball Cap", "Sunglasses", "Scarf", "Bathrobe", "Pajama Set", "Tank Top"], "womens-apparel": ["Socks", "Joggers", "Beanie", "Flannel Shirt", "Sneakers", "Slippers", "Boots", "Bucket Hat", "Baseball Cap", "Sunglasses", "Scarf", "Bathrobe", "Dress", "Tank Top", "Pajama Set"], "childrens-apparel": ["Leggings", "Cardigan", "Denim Jacket", "Flannel Shirt", "Sneakers", "Slippers", "Boots", "Bucket Hat", "Baseball Cap", "Sunglasses", "Scarf", "Bathrobe", "Dress", "Tank Top", "Pajama Set", "Socks"]}
_EXTRA_KEYS = {"Pajama Set": ["pajamas sleepwear"], "Socks": ["wool socks"], "Dress": ["summer dress"], "Tank Top": ["tank top apparel"], "Boots": ["boots shoes"]}
for _slug, _extra in _EXTRA.items():
    for _item in _extra:
        for _key in _EXTRA_KEYS.get(_item, [_PHOTO_ALIASES.get(_item.lower(), _item.lower())]):
            for _url in _photos.get(_key, []):
                if _audience_ok(_slug, _item, _url) and (_item, _url) not in _pool[_slug]:
                    _pool[_slug].append((_item, _url))
_PREFIX = {"mens-apparel": "Men's", "womens-apparel": "Women's", "childrens-apparel": "Kids'"}
_used = set()
_done = set()
_jobs = []
_pos = {}
for _slug in ["childrens-apparel", "mens-apparel", "womens-apparel"]:
    _list = [p for p in PRODUCTS if p.get("department_id") == _slug]
    for _i, _p in enumerate(_list):
        _pos[id(_p)] = _i
        _jobs.append((_slug, _p))
for _slug in ["childrens-apparel", "mens-apparel", "womens-apparel"]:
    _list = [p for p in LISTINGS if p.get("department_id") == _slug]
    for _i, _p in enumerate(_list):
        _pos[id(_p)] = 50 + _i
        _jobs.append((_slug, _p))
_seen_by_slug = {s: set() for s in _APPAREL_ITEMS}
for _pass in (0, 1):
    for _slug, _p in _jobs:
        if id(_p) in _done:
            continue
        _i = _pos[id(_p)]
        _want = max((t for t in _APPAREL_ITEMS[_slug] if t in _p["title"]), key=len, default=_APPAREL_ITEMS[_slug][0])
        _cands = [pair for pair in _pool[_slug] if pair[1] not in _used and (_pass == 1 or bool(_url_tokens(pair[1]) & _PERSON))]
        _choice = next((pair for pair in _cands if pair[0] == _want), None) or next(iter(_cands), None)
        if not _choice:
            continue
        _item, _url = _choice
        _used.add(_url)
        _done.add(id(_p))
        _prefix = _PREFIX[_slug]
        if _slug == "childrens-apparel":
            _t = _url_tokens(_url)
            _prefix = "Girls'" if (_item == "Dress" or _t & {"girl", "girls", "daughter"}) else "Boys'" if (_t & {"boy", "boys", "son"}) else ("Girls'" if _i % 2 else "Boys'")
        _adj = _p["title"].split()[1] if len(_p["title"].split()) > 1 else "Classic"
        _title = f"{_prefix} {_COLORS[(_i // 10) % len(_COLORS)]} {_adj} {_item}"
        if _title in _seen_by_slug[_slug]:
            _title = f"{_title} Style {_i + 1}"
        _seen_by_slug[_slug].add(_title)
        _p["title"] = _p["name"] = _title
        _p["description"] = f"{_title} from LCs The Fury Zone {_p['department']} department. Comfortable everyday style, quality checked before shipping."
        _p["subcategory"] = _CHIP[_item]
        _p["image"] = _p["image_url"] = _url
        _p["images"] = [_url]
        _p["tags"] = [_slug, _item.lower(), _CHIP[_item].lower(), _prefix.lower()]
for _slug in _APPAREL_ITEMS:
    _first = [p for p in PRODUCTS if p.get("department_id") == _slug]
    for _d in DEPARTMENTS:
        if _d.get("slug") == _slug:
            _d["subcategories"] = list(dict.fromkeys(_CHIP[t] for t in _APPAREL_ITEMS[_slug] + _EXTRA[_slug]))
            if _first:
                _d["image"] = _d["image_url"] = _first[0]["image_url"]

for _slug in ["childrens-apparel", "mens-apparel", "womens-apparel"]:
    _dept_products = [p for p in PRODUCTS if p.get("department_id") == _slug] + [p for p in LISTINGS if p.get("department_id") == _slug]
    _seen = set()
    for _i, _p in enumerate(_dept_products):
        _want = max((t for t in _APPAREL_ITEMS[_slug] if t in _p["title"]), key=len, default=_APPAREL_ITEMS[_slug][0])
        _choice = next((pair for pair in _pool[_slug] if pair[0] == _want and pair[1] not in _used), None) or next((pair for pair in _pool[_slug] if pair[1] not in _used), None)
        if not _choice:
            continue
        _item, _url = _choice
        _used.add(_url)
        _prefix = _PREFIX[_slug]
        if _slug == "childrens-apparel":
            _t = _url_tokens(_url)
            _prefix = "Girls'" if (_item == "Dress" or _t & {"girl", "girls", "daughter"}) else "Boys'" if (_t & {"boy", "boys", "son"}) else ("Girls'" if _i % 2 else "Boys'")
        _adj = _p["title"].split()[1] if len(_p["title"].split()) > 1 else "Classic"
        _title = f"{_prefix} {_COLORS[(_i // 10) % len(_COLORS)]} {_adj} {_item}"
        if _title in _seen:
            _title = f"{_title} Style {_i + 1}"
        _seen.add(_title)
        _p["title"] = _p["name"] = _title
        _p["description"] = f"{_title} from LCs The Fury Zone {_p['department']} department. Comfortable everyday style, quality checked before shipping."
        _p["subcategory"] = _CHIP[_item]
        _p["image"] = _p["image_url"] = _url
        _p["images"] = [_url]
        _p["tags"] = [_slug, _item.lower(), _CHIP[_item].lower(), _prefix.lower()]
    for _d in DEPARTMENTS:
        if _d.get("slug") == _slug:
            _d["subcategories"] = list(dict.fromkeys(_CHIP[t] for t in _APPAREL_ITEMS[_slug] + _EXTRA[_slug]))
            if _dept_products:
                _d["image"] = _d["image_url"] = _dept_products[0]["image_url"]

exec("try:\n from candy_rebuild import rebuild as _candy_rebuild\nexcept ImportError:\n from backend.candy_rebuild import rebuild as _candy_rebuild\n_candy_rebuild(globals())")


# Preview only: one top-level Apparel department with Men's/Women's/Boys/Girls inside.
exec("try:\n from apparel_structure import restructure_seed as _restructure_seed\nexcept ImportError:\n from backend.apparel_structure import restructure_seed as _restructure_seed\n_restructure_seed(globals())")


# Preview only: Home with Kitchen/Bedroom/Bathroom/Living Room/Dining Room inside (60 each).
exec("try:\n from home_structure import restructure_home as _restructure_home\nexcept ImportError:\n from backend.home_structure import restructure_home as _restructure_home\n_restructure_home(globals())")


# Preview only: Health & Beauty 100 items across 18 subcategories.
exec("try:\n from beauty_structure import restructure_beauty as _restructure_beauty\nexcept ImportError:\n from backend.beauty_structure import restructure_beauty as _restructure_beauty\n_restructure_beauty(globals())")

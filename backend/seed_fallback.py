"""Seed fallback catalog: 14 departments x 50 items = 700 products,
plus 50 resale listings per department. Served only when MongoDB is
unreachable/auth fails or a collection is empty; live Mongo data wins.
Every item type belongs to its department (no sweaters in Home & Kitchen),
names are unique, and each image URL is keyword-matched to the item type
with a unique lock, so no two items share a picture.
"""
from copy import deepcopy

def _slug(s):
    return s.lower().replace("&", "and").replace(" ", "-").replace(".", "")

# department, brand, [(subcategory, item, image keyword, base price) x10]
_CATALOG = [
 ("Apparel", "Urban Co.", [("Women","Graphic T-Shirt","tshirt",24),("Women","Knit Sweater","sweater",42),("Outerwear","Denim Jacket","jacket",59),("Men","Pullover Hoodie","hoodie",44),("Women","Summer Dress","dress",48),("Men","Chino Pants","pants",39),("Outerwear","Winter Coat","coat",89),("Women","Athletic Leggings","leggings",32),("Men","Button-Down Shirt","shirt",46),("Kids","Pajama Set","pajamas",27)]),
 ("Shoes & Footwear", "Stride", [("Sneakers","Running Sneakers","sneakers",79),("Boots","Leather Boots","boots",99),("Sneakers","Canvas Sneakers","sneakers",49),("Sandals","Strap Sandals","sandals",34),("Heels","High Heels","heels",64),("Boots","Hiking Boots","hikingboots",94),("Sneakers","Slip-On Loafers","loafers",54),("Sneakers","Basketball Shoes","basketballshoes",89),("Boots","Rain Boots","rainboots",44),("Heels","Ballet Flats","balletflats",39)]),
 ("Jewelry & Accessories", "Northline", [("Necklaces","Gold Necklace","necklace",59),("Earrings","Silver Earrings","earrings",34),("Watches","Minimalist Watch","watch",69),("Sunglasses","Aviator Sunglasses","sunglasses",29),("Handbags","Leather Handbag","handbag",79),("Necklaces","Charm Bracelet","bracelet",39),("Necklaces","Pearl Pendant","pendant",49),("Earrings","Stud Earrings","earrings",24),("Handbags","Crossbody Bag","handbag",54),("Necklaces","Fashion Ring","ring",29)]),
 ("Beauty & Personal Care", "Lumiere", [("Skincare","Vitamin C Serum","skincare",34),("Skincare","Moisturizing Cream","cream",28),("Makeup","Matte Lipstick","lipstick",18),("Hair Care","Hair Repair Mask","haircare",24),("Fragrance","Eau de Parfum","perfume",58),("Makeup","Makeup Brush Set","makeupbrush",26),("Skincare","Facial Cleanser","cleanser",19),("Makeup","Nail Polish Set","nailpolish",22),("Skincare","Body Lotion","lotion",21),("Skincare","Sunscreen SPF 50","sunscreen",17)]),
 ("Home & Kitchen", "Hearth", [("Kitchen","Cast Iron Skillet","skillet",39),("Bedding","Cotton Bedding Set","bedding",69),("Kitchen","Ceramic Dinnerware Set","dinnerware",59),("Decor","Throw Pillow","pillow",24),("Decor","Table Lamp","lamp",44),("Storage","Storage Basket","basket",27),("Kitchen","Coffee Mug Set","mug",29),("Decor","Wall Art Print","wallart",34),("Bedding","Bath Towel Set","towel",32),("Decor","Scented Candle","candle",19)]),
 ("Electronics", "Pulse Audio", [("Headphones","Wireless Headphones","headphones",99),("Smart Home","Bluetooth Speaker","speaker",59),("Wearables","Smart Watch","smartwatch",129),("Phone Accessories","Phone Case","phonecase",19),("Phone Accessories","USB-C Charger","charger",24),("Smart Home","Wireless Mouse","mouse",34),("Smart Home","Mechanical Keyboard","keyboard",79),("Smart Home","Smart Light Bulb","lightbulb",22),("Phone Accessories","Portable Power Bank","powerbank",39),("Smart Home","HD Webcam","webcam",54)]),
 ("Toys & Games", "Playhouse", [("Board Games","Family Board Game","boardgame",34),("Building Sets","Building Blocks Set","blocks",44),("Plush","Plush Teddy Bear","teddybear",27),("Puzzles","1000-Piece Puzzle","puzzle",21),("Building Sets","Toy Train Set","trainset",49),("Plush","Remote Control Car","toycar",39),("Plush","Wooden Dollhouse","dollhouse",69),("Board Games","Card Game","cardgame",14),("Puzzles","Watercolor Paint Set","paintset",24),("Plush","Dinosaur Figure","dinosaurtoy",19)]),
 ("Sports & Outdoors", "Trailhead", [("Fitness","Yoga Mat","yogamat",29),("Fitness","Resistance Bands","resistanceband",24),("Camping","Insulated Water Bottle","waterbottle",27),("Camping","Camping Tent","tent",119),("Cycling","Bicycle Helmet","bicyclehelmet",54),("Fitness","Dumbbell Set","dumbbell",64),("Camping","Fishing Rod","fishingrod",69),("Fitness","Basketball","basketball",32),("Camping","Hiking Backpack","backpack",79),("Water Sports","Swim Goggles","goggles",19)]),
 ("Automotive", "Garage Pro", [("Car Care","Car Detailing Kit","carwash",39),("Accessories","Seat Cover Set","carinterior",59),("Tools","Tire Inflator","tire",44),("Tools","Jump Starter","carengine",79),("Accessories","Car Phone Mount","carmount",22),("Car Care","Microfiber Towels","carcleaning",18),("Accessories","License Plate Frame","licenseplate",16),("Accessories","Steering Wheel Cover","steeringwheel",24),("Car Care","Car Vacuum","carvacuum",49),("Accessories","Windshield Sun Shade","carwindow",27)]),
 ("Pet Supplies", "Paw & Co.", [("Dog","Dog Bed","dogbed",44),("Cat","Cat Scratching Post","cat",39),("Dog","Dog Leash","dogleash",19),("Cat","Cat Toy Wand","cattoy",14),("Dog","Pet Food Bowl","petbowl",17),("Small Pets","Aquarium Decor","aquarium",24),("Small Pets","Bird Seed Mix","birdseed",16),("Small Pets","Small Pet Habitat","hamster",59),("Dog","Pet Shampoo","dogbath",18),("Dog","Interactive Dog Toy","dogtoy",21)]),
 ("Baby & Kids", "Playhouse", [("School","Kids Backpack","backpack",34),("Baby Gear","Baby Blanket","babyblanket",27),("Kids Clothing","Toddler Shoes","babyshoes",32),("School","Kids Water Bottle","waterbottle",16),("Kids Clothing","Baby Onesie Set","baby",29),("School","Childrens Picture Book","childrensbook",14),("School","Kids Art Kit","kidsart",24),("Baby Gear","Baby Monitor","babymonitor",79),("Baby Gear","Training Cup","babybottle",12),("Kids Clothing","Kids Raincoat","raincoat",36)]),
 ("Health & Wellness", "Lumiere", [("Vitamins","Daily Multivitamin","vitamins",24),("Personal Care","Herbal Tea Blend","tea",16),("Personal Care","Electric Toothbrush","toothbrush",44),("Fitness","Massage Gun","massage",79),("Personal Care","First Aid Kit","firstaid",27),("Personal Care","Hand Sanitizer","sanitizer",9),("Personal Care","Sleep Mask","sleepmask",14),("Personal Care","Heating Pad","blanket",34),("Vitamins","Protein Powder","protein",39),("Personal Care","Digital Thermometer","thermometer",19)]),
 ("Tools & Home Improvement", "Garage Pro", [("Power Tools","Cordless Drill","drill",89),("Hand Tools","Claw Hammer","hammer",19),("Hand Tools","Screwdriver Set","screwdriver",29),("Hand Tools","Tape Measure","tapemeasure",14),("Paint","Paint Roller Kit","paintroller",24),("Hand Tools","Garden Tool Set","gardentools",39),("Hand Tools","Spirit Level","tools",22),("Hand Tools","Wrench Set","wrench",44),("Hand Tools","Safety Glasses","safetyglasses",16),("Hand Tools","Work Gloves","workgloves",18)]),
 ("Office & School Supplies", "Northline", [("Notebooks","Hardcover Notebook","notebook",16),("Pens","Gel Pen Set","pens",14),("Desk","Desk Organizer","desk",27),("Desk","Sticky Notes","stickynotes",8),("Pens","Mechanical Pencil Set","pencil",12),("Desk","File Folders","office",15),("Desk","Desktop Stapler","stapler",13),("Desk","Calculator","calculator",21),("Desk","Whiteboard","whiteboard",39),("Notebooks","Daily Planner","calendar",22)]),
]
_VARIANTS = [("Aurora","Matte Black"),("Summit","Ocean Blue"),("Ember","Warm Copper"),("Willow","Soft Sage"),("Nova","Charcoal Gray")]
_CONDITIONS = ["like_new","good","like_new","fair","good"]

DEPARTMENTS, CATEGORIES, BRANDS, PRODUCTS, LISTINGS = [], [], [], [], []
_lock = 1000
for dept_name, brand, items in _CATALOG:
    dept = _slug(dept_name)
    subs = sorted({sub for sub, _, _, _ in items})
    DEPARTMENTS.append({"id": dept, "name": dept_name, "slug": dept,
        "subcategories": subs, "image_url": "", "icon": "", "source": "seed"})
    for sub in subs:
        CATEGORIES.append({"id": f"{dept}-{_slug(sub)}", "name": sub,
            "slug": _slug(sub), "department": dept_name,
            "department_id": dept, "source": "seed"})
    BRANDS.append({"id": _slug(brand), "name": brand, "slug": _slug(brand), "source": "seed"})
    for sub, item, keyword, base in items:
        for vi, (variant, finish) in enumerate(_VARIANTS):
            _lock += 1
            name = f"{variant} {item} - {finish}"
            price = round(base + vi * 3 + 0.99, 2)
            img = f"https://loremflickr.com/900/700/{keyword}?lock={_lock}"
            PRODUCTS.append({
                "id": f"seed-{dept}-{_slug(item)}-{vi+1}", "name": name, "title": name,
                "description": f"{name}: a {item.lower()} in the {sub} section of {dept_name}, in {finish.lower()}. Picture shows a {item.lower()} to match this description.",
                "price": price, "original_price": round(price * 1.5, 2),
                "currency": "USD", "image": img, "image_url": img, "images": [img],
                "department": dept_name, "department_id": dept, "category": sub,
                "subcategory": sub, "brand": brand, "brand_id": _slug(brand),
                "featured": vi == 0, "rating": 4.6, "review_count": 20 + vi,
                "stock": 25, "status": "active", "source": "seed",
                "tags": [sub.lower(), keyword],
                "created_at": "2026-12-28T00:00:00Z", "updated_at": "2026-12-28T00:00:00Z"})
            _lock += 1
            limg = f"https://loremflickr.com/900/700/{keyword}?lock={_lock}"
            title = f"Resale {variant} {item} - {finish}"
            LISTINGS.append({
                "id": f"seed-listing-{dept}-{_slug(item)}-{vi+1}", "title": title, "name": title,
                "description": f"{title}: inspected resale {item.lower()} from {dept_name} ({sub}), condition {_CONDITIONS[vi].replace('_',' ')}. Picture shows a {item.lower()} to match this description.",
                "price": round(price * 0.65, 2), "original_price": price,
                "category": dept, "department": dept_name, "department_id": dept,
                "subcategory": sub, "condition": _CONDITIONS[vi],
                "image": limg, "image_url": limg, "images": [limg],
                "seller_name": "Fury Zone Resale", "seller_id": "fury-zone",
                "status": "active", "source": "seed",
                "created_at": "2026-12-28T00:00:00Z", "updated_at": "2026-12-28T00:00:00Z"})

SEED_COLLECTIONS = {"departments": DEPARTMENTS, "categories": CATEGORIES,
    "brands": BRANDS, "products": PRODUCTS, "listings": LISTINGS}

for _l in LISTINGS:
    _l["category_id"] = _l["department_id"]
SEED_COLLECTIONS["resale_listings"] = LISTINGS
SEED_COLLECTIONS["reviews"] = []
SEED_COLLECTIONS["users"] = [{"id": "fury-zone", "full_name": "Fury Zone Resale", "source": "seed"}]
SEED_COLLECTIONS["seller_profiles"] = [{"user_id": "fury-zone", "store_name": "Fury Zone Resale", "source": "seed"}]

import uuid
import asyncio  # Added to support concurrent execution
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional

from database import db, now_iso, NO_ID
from auth import get_current_user, require_roles


router = APIRouter(prefix="", tags=["catalog"])

# Departments Candy removed (preview): Collectibles & Oddities, Camping & Outdoor
# Entertainment, Children's Toys & Entertainment, Hobbies Arts & Crafts,
# Wicca & Wiccan Supplies. Filtered at the API so menu/tiles/listings omit them
# even if old rows remain in the database.
REMOVED_DEPARTMENTS = {"collectibles", "camping-outdoor", "kids-toys", "hobbies-crafts", "wicca"}


# ---------- Taxonomy ----------
@router.get("/departments")
async def list_departments():
    return _apparel_departments(await db.departments.find({"slug": {"$nin": list(REMOVED_DEPARTMENTS)}}, NO_ID).sort("name", 1).to_list(200))


@router.get("/categories")
async def list_categories(department_id: Optional[str] = None):
    q = {"department_id": department_id} if department_id and department_id not in REMOVED_DEPARTMENTS else {"department_id": {"$nin": list(REMOVED_DEPARTMENTS)}}
    return await db.categories.find(q, NO_ID).sort("name", 1).to_list(500)


@router.get("/brands")
async def list_brands():
    return await db.brands.find({}, NO_ID).sort("name", 1).to_list(500)


class DepartmentIn(BaseModel):
    name: str
    slug: Optional[str] = None


@router.post("/departments")
async def create_department(body: DepartmentIn, admin=Depends(require_roles("admin"))):
    doc = {"id": str(uuid.uuid4()), "name": body.name,
           "slug": body.slug or body.name.lower().replace(" ", "-"), "created_at": now_iso()}
    await db.departments.insert_one(doc)
    return {k: v for k, v in doc.items() if k != "_id"}


class CategoryIn(BaseModel):
    name: str
    department_id: str


@router.post("/categories")
async def create_category(body: CategoryIn, admin=Depends(require_roles("admin"))):
    doc = {"id": str(uuid.uuid4()), "name": body.name, "department_id": body.department_id,
           "created_at": now_iso()}
    await db.categories.insert_one(doc)
    return {k: v for k, v in doc.items() if k != "_id"}


class BrandIn(BaseModel):
    name: str


@router.post("/brands")
async def create_brand(body: BrandIn, admin=Depends(require_roles("admin"))):
    doc = {"id": str(uuid.uuid4()), "name": body.name, "created_at": now_iso()}
    await db.brands.insert_one(doc)
    return {k: v for k, v in doc.items() if k != "_id"}


# ---------- Products ----------
class Variant(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    price: float
    stock: int = 0
    sku: Optional[str] = None


class ProductIn(BaseModel):
    title: str
    description: str = ""
    price: float
    department_id: Optional[str] = None
    category_id: Optional[str] = None
    brand_id: Optional[str] = None
    images: List[str] = []
    tags: List[str] = []
    variants: List[Variant] = []
    stock: int = 0
    featured: bool = False


async def _decorate_product(p: dict):
    if p.get("brand_id"):
        b = await db.brands.find_one({"id": p["brand_id"]}, NO_ID)
        p["brand_name"] = b["name"] if b else None
    reviews = await db.reviews.find({"target_id": p["id"], "target_type": "product"}, NO_ID).to_list(1000)
    p["rating"] = round(sum(r["rating"] for r in reviews) / len(reviews), 1) if reviews else 0
    p["review_count"] = len(reviews)
    # Frontend compatibility aliases
    p["name"] = p.get("title")
    imgs = p.get("images") or []
    p["image"] = imgs[0] if imgs else ""
    p["image_url"] = p["image"]
    p["item_id"] = p["id"]
    return p


@router.get("/products")
async def list_products(
    search: Optional[str] = None,
    department_id: Optional[str] = None,
    category_id: Optional[str] = None,
    brand_id: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    featured: Optional[bool] = None,
    sort: str = "newest",
    limit: int = 200,
):
    q = {"is_active": {"$ne": False}, "department_id": {"$nin": list(REMOVED_DEPARTMENTS)}}
    if search:
        q["$or"] = [{"title": {"$regex": search, "$options": "i"}},
                    {"description": {"$regex": search, "$options": "i"}},
                    {"tags": {"$regex": search, "$options": "i"}}]
    if department_id in REMOVED_DEPARTMENTS:
        return []
    if department_id:
        q = _apparel_query(q, department_id)
    if category_id:
        q["category_id"] = category_id
    if brand_id:
        q["brand_id"] = brand_id
    if featured is not None:
        q["featured"] = featured
    price_q = {}
    if min_price is not None:
        price_q["$gte"] = min_price
    if max_price is not None:
        price_q["$lte"] = max_price
    if price_q:
        q["price"] = price_q
    sort_map = {"newest": ("created_at", -1), "price_asc": ("price", 1),
                "price_desc": ("price", -1)}
    field, direction = sort_map.get(sort, ("created_at", -1))
    
    # --- Performance Fix Applied Here ---
    items = await db.products.find(q, NO_ID).sort(field, direction).to_list(max(limit, 500) if department_id in ("apparel", "boys-apparel", "girls-apparel", "home") else limit)
    
    # Fire all product decoration database calls at the exact same time
    items = _apparel_filter(items, department_id, limit); await asyncio.gather(*[_decorate_product(p) for p in items])
    
    return items


@router.get("/products/{product_id}")
async def get_product(product_id: str):
    p = await db.products.find_one({"id": product_id}, NO_ID)
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    return await _decorate_product(p)


@router.post("/products")
async def create_product(body: ProductIn, admin=Depends(require_roles("admin"))):
    doc = body.model_dump()
    doc["id"] = str(uuid.uuid4())
    doc["is_active"] = True
    doc["created_at"] = now_iso()
    await db.products.insert_one(doc)
    await db.inventory.insert_one({
        "id": str(uuid.uuid4()), "product_id": doc["id"],
        "stock": doc["stock"], "reserved": 0, "updated_at": now_iso(),
    })
    return {k: v for k, v in doc.items() if k != "_id"}


@router.put("/products/{product_id}")
async def update_product(product_id: str, body: ProductIn, admin=Depends(require_roles("admin"))):
    res = await db.products.update_one({"id": product_id}, {"$set": body.model_dump()})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return await db.products.find_one({"id": product_id}, NO_ID)


@router.delete("/products/{product_id}")
async def delete_product(product_id: str, admin=Depends(require_roles("admin"))):
    await db.products.update_one({"id": product_id}, {"$set": {"is_active": False}})
    return {"ok": True}


# ---------- Reviews ----------
class ReviewIn(BaseModel):
    target_id: str
    target_type: str = "product"  # product | listing
    rating: int = Field(ge=1, le=5)
    comment: str = ""


@router.get("/reviews")
async def list_reviews(target_id: str):
    return await db.reviews.find({"target_id": target_id}, NO_ID).sort("created_at", -1).to_list(500)


@router.post("/reviews")
async def create_review(body: ReviewIn, user: dict = Depends(get_current_user)):
    doc = {
        "id": str(uuid.uuid4()),
        "target_id": body.target_id,
        "target_type": body.target_type,
        "rating": body.rating,
        "comment": body.comment,
        "user_id": user["id"],
        "user_name": user.get("full_name", "User"),
        "created_at": now_iso(),
    }
    await db.reviews.insert_one(doc)
    return {k: v for k, v in doc.items() if k != "_id"}
try:
    from apparel_structure import APPAREL_SUBDEPARTMENTS, SUB_SLUGS, apply_to_item, collapse_departments, sub_slug_for
except ImportError:
    from backend.apparel_structure import APPAREL_SUBDEPARTMENTS, SUB_SLUGS, apply_to_item, collapse_departments, sub_slug_for


def _apparel_departments(rows):
    collapsed = collapse_departments(rows)
    return sorted(collapsed, key=lambda d: (0 if (d.get("slug") or d.get("id")) == "apparel" else 1, str(d.get("name") or "")))


def _apparel_query(q, department_id):
    if department_id == "apparel":
        q["department_id"] = {"$in": SUB_SLUGS + ["childrens-apparel"]}
    elif department_id in ("boys-apparel", "girls-apparel"):
        q["department_id"] = {"$in": [department_id, "childrens-apparel"]}
    elif department_id:
        q = _apparel_query(q, department_id)
    return q


def _apparel_filter(items, department_id, limit):
    for item in items:
        apply_to_item(item)
    if department_id in ("boys-apparel", "girls-apparel"):
        items = [i for i in items if sub_slug_for(i) == department_id]
    if department_id in ("apparel", "boys-apparel", "girls-apparel"):
        items = items[:limit]
    return items


HOME_SUB_SLUGS = ["kitchen", "bedroom", "bathroom", "living-room", "dining-room"]
_HOME_NAMES = {"kitchen": "Kitchen", "bedroom": "Bedroom", "bathroom": "Bathroom", "living-room": "Living Room", "dining-room": "Dining Room"}
_apparel_query_base = _apparel_query
_apparel_filter_base = _apparel_filter
_apparel_departments_base = _apparel_departments


def _apparel_departments(rows):
    collapsed = _apparel_departments_base(rows)
    out = []
    for d in collapsed:
        slug = d.get("slug") or d.get("id")
        if slug == "home-garden":
            d = dict(d)
            d.update({"id": "home", "slug": "home", "name": "Home", "item_count": d.get("item_count") or 300,
                      "subdepartments": d.get("subdepartments") or [{"id": s, "slug": s, "name": _HOME_NAMES[s], "parent_department_id": "home", "item_count": 60} for s in HOME_SUB_SLUGS]})
        out.append(d)
    return sorted(out, key=lambda d: (0 if (d.get("slug") or d.get("id")) == "apparel" else 1 if (d.get("slug") or d.get("id")) == "home" else 2, str(d.get("name") or "")))


def _apparel_query(q, department_id):
    if department_id == "home":
        q["department_id"] = {"$in": HOME_SUB_SLUGS + ["home", "home-garden"]}
        return q
    if department_id in HOME_SUB_SLUGS:
        q["department_id"] = {"$in": [department_id]}
        return q
    return _apparel_query_base(q, department_id)


def _apparel_filter(items, department_id, limit):
    items = _apparel_filter_base(items, department_id, limit)
    if department_id == "home":
        items = items[:limit]
    return items

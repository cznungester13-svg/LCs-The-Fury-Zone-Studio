"""Apparel department restructure (preview only).

One top-level Apparel department with Men's / Women's / Boys / Girls
subdepartments inside it. Legacy mens-apparel, womens-apparel and
childrens-apparel departments collapse into Apparel; childrens items
split into Boys/Girls by a "Girls" title prefix.
"""

APPAREL_SUBDEPARTMENTS = [
    {"id": "mens-apparel", "slug": "mens-apparel", "name": "Men's"},
    {"id": "womens-apparel", "slug": "womens-apparel", "name": "Women's"},
    {"id": "boys-apparel", "slug": "boys-apparel", "name": "Boys"},
    {"id": "girls-apparel", "slug": "girls-apparel", "name": "Girls"},
]
SUB_SLUGS = [s["slug"] for s in APPAREL_SUBDEPARTMENTS]
SUB_NAMES = {s["slug"]: s["name"] for s in APPAREL_SUBDEPARTMENTS}
LEGACY_SLUGS = {"mens-apparel", "womens-apparel", "childrens-apparel"}


def sub_slug_for(item):
    slug = item.get("subdepartment_id") or item.get("department_id") or item.get("category_id") or ""
    if slug in SUB_SLUGS:
        return slug
    if slug == "childrens-apparel":
        title = str(item.get("title") or item.get("name") or "")
        return "girls-apparel" if title.startswith("Girls") else "boys-apparel"
    return None


def apply_to_item(item):
    slug = sub_slug_for(item)
    if not slug:
        return item
    item["parent_department_id"] = "apparel"
    item["subdepartment_id"] = slug
    item["subdepartment"] = SUB_NAMES[slug]
    item["subdepartment_name"] = SUB_NAMES[slug]
    item["department_id"] = slug
    item["department"] = "Apparel"
    item["category_id"] = slug
    tags = list(item.get("tags") or [])
    for tag in ("apparel", slug):
        if tag not in tags:
            tags.append(tag)
    item["tags"] = tags
    return item


def _subdepartments(counts, old_by_slug):
    subs = []
    for i, sub in enumerate(APPAREL_SUBDEPARTMENTS):
        old = old_by_slug.get(sub["slug"]) or old_by_slug.get("childrens-apparel") or {}
        entry = dict(old) if sub["slug"] in old_by_slug else {}
        entry.update({
            "id": sub["slug"], "slug": sub["slug"], "name": sub["name"],
            "parent_department_id": "apparel", "order": i,
            "item_count": counts.get(sub["slug"], 0),
        })
        entry.setdefault("subcategories", [sub["name"]])
        if old.get("image_url"):
            entry.setdefault("image_url", old["image_url"])
        if old.get("image"):
            entry.setdefault("image", old["image"])
        subs.append(entry)
    return subs


def collapse_departments(rows):
    rows = list(rows or [])
    kept = [dict(r) for r in rows if (r.get("slug") or r.get("id")) not in LEGACY_SLUGS]
    counts = {}
    old_by_slug = {(r.get("slug") or r.get("id")): r for r in rows}
    for sub in APPAREL_SUBDEPARTMENTS:
        old = old_by_slug.get(sub["slug"]) or {}
        counts[sub["slug"]] = old.get("item_count") or 0
    apparel = next((r for r in kept if (r.get("slug") or r.get("id")) == "apparel"), None)
    if apparel is None:
        apparel = {"id": "apparel", "slug": "apparel", "name": "Apparel", "order": 0}
        kept.insert(0, apparel)
    apparel["order"] = 0
    if not apparel.get("subdepartments"):
        apparel["subdepartments"] = _subdepartments(counts, old_by_slug)
    if not apparel.get("item_count"):
        apparel["item_count"] = sum(s.get("item_count") or 0 for s in apparel["subdepartments"])
    return kept


def restructure_seed(g):
    counts = {slug: 0 for slug in SUB_SLUGS}
    for key in ("PRODUCTS", "LISTINGS"):
        for item in g.get(key) or []:
            slug = sub_slug_for(item)
            if slug:
                apply_to_item(item)
                if key == "PRODUCTS":
                    counts[slug] += 1
    if not any(counts.values()):
        for item in g.get("LISTINGS") or []:
            slug = sub_slug_for(item)
            if slug:
                counts[slug] += 1
    departments = g.get("DEPARTMENTS") or []
    old_by_slug = {(d.get("slug") or d.get("id")): d for d in departments}
    subs = _subdepartments(counts, old_by_slug)
    apparel = {
        "id": "apparel", "slug": "apparel", "name": "Apparel", "order": 0,
        "item_count": sum(counts.values()), "subdepartments": subs,
        "subcategories": [s["name"] for s in APPAREL_SUBDEPARTMENTS],
    }
    first_old = old_by_slug.get("mens-apparel") or {}
    for field in ("image_url", "image", "emoji", "description"):
        if first_old.get(field):
            apparel[field] = first_old[field]
    g["DEPARTMENTS"][:] = [apparel] + [
        d for d in departments if (d.get("slug") or d.get("id")) not in LEGACY_SLUGS | {"apparel"}
    ]
    categories = g.get("CATEGORIES")
    if categories is not None:
        others = [c for c in categories if (c.get("slug") or c.get("id")) not in LEGACY_SLUGS | set(SUB_SLUGS) | {"apparel"}]
        g["CATEGORIES"][:] = [dict(apparel)] + [dict(s) for s in subs] + others
    return g

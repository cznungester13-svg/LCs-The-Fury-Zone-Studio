# Candy 2026-12-29: shoes/handbags/hats/belts move into apparel.
# Men 25 shoes+25 apparel=50; Women 25 shoes+15 handbags+10 hats+10 belts+15 apparel=75.
# Children 25 boys/girls shoes+10 girls handbags+5 hats+5 belts+25 apparel=70.
# Shoes, Handbags & Accessories department is eliminated; Jewelry stays.
import copy
WORDS = {"Shoes": {"sneakers","sneaker","shoes","shoe","boots","boot","slippers","slipper","heels","heel","sandals","sandal","loafers","loafer"}, "Handbags": {"handbag","handbags","purse","tote","crossbody","clutch","bag","bags"}, "Hats": {"hat","hats","cap","caps","beanie","fedora"}, "Belts": {"belt","belts"}}
def rebuild(g):
  PRODUCTS, DEPARTMENTS = g["PRODUCTS"], g["DEPARTMENTS"]
  CATEGORIES, LISTINGS, photos = g["CATEGORIES"], g["LISTINGS"], g["_photos"]
  tokens = g["_url_tokens"]
  pools = {k: [] for k in WORDS}
  for key, urls in photos.items():
    kt = set(str(key).lower().replace("-", " ").split())
    for kind, ws in WORDS.items():
      if kt & ws:
        pools[kind].extend(u for u in (urls or []) if u not in pools[kind])

  # Extra children's shoe photos (Pexels): seed pool ran out after Men's 25 + Women's 25 + Boys' 10, leaving Girls' 0. Appended last so Men's/Women's picks unchanged; next picks are Boys' remaining 3, then Girls' 12 (1 spare).
  pools["Shoes"].extend(f"https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w=940" for i in (13822967, 30395128, 4987534, 39256094, 8654776, 31241090, 29737094, 41085182, 15668369, 35753260, 4987523, 12955703, 17895637, 4987522, 9537104, 28278369))
  dept_name = {d.get("slug"): d.get("name", "") for d in DEPARTMENTS}
  core = {"mens-apparel": 25, "womens-apparel": 15, "childrens-apparel": 25}
  kept, counts, templates = [], {}, {}
  all_words = set().union(*WORDS.values())
  for p in PRODUCTS:
    templates.setdefault(p.get("department_id"), p)
    slug = p.get("department_id")
    if "shoes" in str(slug) or "handbags" in str(slug):
      continue
    tw = set(str(p.get("title", "")).lower().replace("-", " ").split())
    if slug in core and (tw & all_words or counts.get(slug, 0) >= core[slug]):
      continue
    counts[slug] = counts.get(slug, 0) + 1
    kept.append(p)
  used_imgs = {p.get("image_url") for p in kept}
  used_titles = {p.get("title") for p in kept}
  male_bad = {"woman","women","girl","girls","female","lady","ladies","heel","heels"}
  female_bad = {"man","men","boy","boys","male","gentleman"}
  def pick(kind, audience):
    bad = male_bad if audience in ("Men's", "Boys'") else female_bad
    cands = [u for u in pools[kind] if u not in used_imgs]
    clean = [u for u in cands if not (set(tokens(u)) & bad)]
    for group in (clean, cands):
      if group:
        used_imgs.add(group[0])
        return group[0]
    return None
  def type_name(kind, url):
    t = set(tokens(url))
    pairs = {"Shoes": [("sneaker","Sneakers"),("boot","Boots"),("heel","Heels"),("sandal","Sandals"),("slipper","Slippers"),("loafer","Loafers")], "Handbags": [("tote","Tote Handbag"),("crossbody","Crossbody Handbag"),("clutch","Clutch Handbag"),("purse","Purse Handbag")], "Hats": [("cap","Cap Hat"),("beanie","Beanie Hat"),("fedora","Fedora Hat")], "Belts": []}
    for word, label in pairs[kind]:
      if word in t or word + "s" in t:
        return label
    return {"Shoes": "Shoes", "Handbags": "Handbag", "Hats": "Hat", "Belts": "Belt"}[kind]
  styles = ["Classic","Premium","Everyday","Comfort","Urban","Sport","Elegant","Casual","Deluxe","Essential","Modern","Vintage","Signature","Weekend","Travel","Studio","Heritage","Active","Chic","Relaxed","Bold","Soft","Smart","Fresh","Royal"]
  colors = ["Black","Brown","White","Navy","Tan","Gray","Burgundy","Olive","Cream","Charcoal","Blush","Teal","Camel","Ivory","Slate","Rust","Denim Blue","Forest","Sand","Plum","Gold Tone","Silver Tone","Coral","Mint","Khaki"]
  plan = [("mens-apparel","Men's","Shoes",25),("womens-apparel","Women's","Shoes",25),("womens-apparel","Women's","Handbags",15),("womens-apparel","Women's","Hats",10),("womens-apparel","Women's","Belts",10),("childrens-apparel","Boys'","Shoes",13),("childrens-apparel","Girls'","Shoes",12),("childrens-apparel","Girls'","Handbags",10),("childrens-apparel","Girls'","Hats",5),("childrens-apparel","Girls'","Belts",5)]
  new_products, serial = [], 0
  for slug, audience, kind, count in plan:
    for i in range(count):
      url = pick(kind, audience)
      if not url:
        continue
      serial += 1
      item = type_name(kind, url)
      title = audience + " " + colors[(i + serial) % 25] + " " + styles[(i * 3 + serial) % 25] + " " + item
      while title in used_titles:
        title += " Style"
      used_titles.add(title)
      p = copy.deepcopy(templates[slug])
      pid = "candy-" + slug + "-" + kind.lower() + "-" + audience.lower().replace("'", "") + "-" + str(i + 1)
      p.update({"id": pid, "slug": pid, "title": title, "name": title, "description": title + " from LCs The Fury Zone " + dept_name.get(slug, "") + " department.", "department_id": slug, "department": dept_name.get(slug, ""), "category_id": slug, "category": dept_name.get(slug, ""), "subcategory": kind, "image": url, "image_url": url, "images": [url], "tags": [slug, kind.lower(), audience.lower()]})
      new_products.append(p)
  PRODUCTS[:] = kept + new_products
  keep_ids = {p.get("id") for p in PRODUCTS}
  LISTINGS[:] = [x for x in LISTINGS if x.get("product_id") in keep_ids]
  template = LISTINGS[0] if LISTINGS else {}
  for p in new_products:
    x = copy.deepcopy(template)
    x.update({"id": "listing-" + p["id"], "product_id": p["id"], "title": p["title"], "name": p["title"], "department_id": p["department_id"], "department": p["department"], "category_id": p["category_id"], "category": p["category"], "subcategory": p["subcategory"], "image": p["image_url"], "image_url": p["image_url"], "images": [p["image_url"]], "price": p.get("price"), "description": p["description"], "tags": p["tags"]})
    LISTINGS.append(x)
  DEPARTMENTS[:] = [d for d in DEPARTMENTS if "shoes" not in str(d.get("slug", "")) and "handbag" not in str(d.get("name", "")).lower()]
  CATEGORIES[:] = [c for c in CATEGORIES if "shoes" not in str(c.get("slug", c.get("id", ""))) and "handbag" not in str(c.get("name", "")).lower()]
  for d in DEPARTMENTS:
    slug = d.get("slug")
    if slug in core:
      subs = list(d.get("subcategories") or [])
      for extra in ("Shoes", "Handbags", "Hats", "Belts"):
        if extra not in subs and not (slug == "mens-apparel" and extra != "Shoes"):
          subs.append(extra)
      d["subcategories"] = subs


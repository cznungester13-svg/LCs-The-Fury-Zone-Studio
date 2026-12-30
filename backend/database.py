import os, re, logging
from copy import deepcopy
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()
log = logging.getLogger(__name__)
NO_ID = {"_id": 0}

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

try:
    from seed_fallback import SEED_COLLECTIONS
except Exception:
    log.exception("Seed fallback import failed"); SEED_COLLECTIONS = {}
# Dedupe seed brands by id
if "brands" in SEED_COLLECTIONS:
    SEED_COLLECTIONS["brands"] = list({b["id"]: b for b in SEED_COLLECTIONS["brands"]}.values())

def _matches(doc, query):
    for key, cond in (query or {}).items():
        if key == "$or":
            if not any(_matches(doc, sub) for sub in cond):
                return False
        elif key == "$and":
            if not all(_matches(doc, sub) for sub in cond):
                return False
        elif isinstance(cond, dict):
            val = doc.get(key)
            for op, arg in cond.items():
                if op == "$gte" and not (val is not None and val >= arg): return False
                if op == "$lte" and not (val is not None and val <= arg): return False
                if op == "$gt" and not (val is not None and val > arg): return False
                if op == "$lt" and not (val is not None and val < arg): return False
                if op == "$ne" and val == arg: return False
                if op == "$in" and val not in arg: return False
                if op == "$regex":
                    flags = re.IGNORECASE if "i" in str(cond.get("$options", "")) else 0
                    if not re.search(arg, str(val or ""), flags): return False
        elif doc.get(key) != cond:
            return False
    return True

class _SeedCursor:
    def __init__(self, collection, query):
        self.collection, self.query = collection, query or {}
        self._sort, self._skip, self._limit = [], 0, None
    def sort(self, key, direction=1):
        self._sort = key if isinstance(key, list) else [(key, direction)]
        if self.collection._real is not None:
            try: self.collection._real_cursor = self.collection._real_cursor.sort(key, direction)
            except Exception: pass
        return self
    def skip(self, n):
        self._skip = n
        if self.collection._real is not None:
            try: self.collection._real_cursor = self.collection._real_cursor.skip(n)
            except Exception: pass
        return self
    def limit(self, n):
        self._limit = n
        if self.collection._real is not None:
            try: self.collection._real_cursor = self.collection._real_cursor.limit(n)
            except Exception: pass
        return self
    def _seed_rows(self):
        rows = [deepcopy(d) for d in SEED_COLLECTIONS.get(self.collection._name, []) if _matches(d, self.query)]
        for key, direction in reversed(self._sort):
            rows.sort(key=lambda d, k=key: (d.get(k) is None, d.get(k)), reverse=direction < 0)
        rows = rows[self._skip:]
        return rows[:self._limit] if self._limit else rows
    async def to_list(self, length=None):
        if self.collection._real is not None:
            try:
                rows = await self.collection._real_cursor.to_list(length)
                if rows:
                    return rows
            except Exception as exc:
                log.warning("Mongo unavailable for %s, serving seed fallback: %s", self.collection._name, exc)
        rows = self._seed_rows()
        return rows[:length] if length else rows

class _SeedCollection:
    def __init__(self, real, name):
        self._real, self._name, self._real_cursor = real, name, None
    def find(self, query=None, projection=None, *a, **kw):
        self._real_cursor = None
        if self._real is not None:
            try: self._real_cursor = self._real.find(query or {}, projection or NO_ID, *a, **kw)
            except Exception: self._real_cursor = None
        return _SeedCursor(self, query)
    async def find_one(self, query=None, projection=None, *a, **kw):
        if self._real is not None:
            try:
                row = await self._real.find_one(query or {}, projection or NO_ID, *a, **kw)
                if row:
                    return row
            except Exception as exc:
                log.warning("Mongo unavailable for %s, serving seed fallback: %s", self._name, exc)
        for doc in SEED_COLLECTIONS.get(self._name, []):
            if _matches(doc, query or {}):
                return deepcopy(doc)
        return None
    async def count_documents(self, query=None, *a, **kw):
        if self._real is not None:
            try:
                n = await self._real.count_documents(query or {}, *a, **kw)
                if n:
                    return n
            except Exception:
                pass
        return sum(1 for d in SEED_COLLECTIONS.get(self._name, []) if _matches(d, query or {}))
    def __getattr__(self, item):
        return getattr(self._real, item)

class _DB:
    def __init__(self, real):
        self._real = real
    def __getattr__(self, name):
        real = getattr(self._real, name) if self._real is not None else None
        if name in SEED_COLLECTIONS:
            return _SeedCollection(real, name)
        return real
    def __getitem__(self, name):
        return getattr(self, name)

MONGO_URL = os.getenv("MONGO_URI") or os.getenv("MONGODB_URL") or os.getenv("MONGO_URL")
client = AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=5000) if MONGO_URL else None
_real_db = None
if client is not None:
    _db_name = os.getenv("DB_NAME")
    if _db_name:
        _real_db = client[_db_name]
    else:
        try:
            _real_db = client.get_default_database()
        except Exception:
            _real_db = client["test_database"]
# Catalog collections fall back to seed data when Mongo auth/connection
# fails or is empty; all other collections use Mongo directly.
db = _DB(_real_db)

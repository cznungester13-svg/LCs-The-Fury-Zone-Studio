import { useEffect, useState, useCallback, useRef } from "react";
import { useSearchParams, Link } from "react-router-dom";
import api from "../lib/api";
import { ProductCard } from "../components/Cards";
import { Spinner, EmptyState, Btn } from "../components/common";
import { SlidersHorizontal } from "lucide-react";

// Shared select filter. Options may be [value, label] pairs, {value,label}/{id,name}
// objects, or plain strings. Calls onChange(value).
export function SelectFilter({ options = [], value, onChange, placeholder, small }) {
  const safe = Array.isArray(options) ? options : [];
  const norm = safe.map((opt) => {
    if (Array.isArray(opt)) return { value: opt[0], label: opt[1] };
    if (opt && typeof opt === "object") return { value: opt.value ?? opt.id, label: opt.label ?? opt.name };
    return { value: opt, label: opt };
  });
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className={`w-full border-2 border-black px-3 ${small ? "py-1.5" : "py-2"} text-sm font-bold uppercase outline-none bg-white`}
    >
      {placeholder && <option value="">{placeholder}</option>}
      {norm.map((o) => (
        <option key={String(o.value)} value={o.value}>
          {o.label}
        </option>
      ))}
    </select>
  );
}

const SORTS = [["newest", "Newest"], ["price_asc", "Price ↑"], ["price_desc", "Price ↓"]];

export default function Store() {
  const [searchParams] = useSearchParams();
  const search = searchParams.get("search") || "";
  const deptSlug = searchParams.get("department") || "";

  const [departments, setDepartments] = useState([]);
  const [products, setProducts] = useState(null);
  const [departmentId, setDepartmentId] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [sub, setSub] = useState("All");
  useEffect(() => { setSub("All"); }, [deptSlug]);
  const [sort, setSort] = useState("newest");

  // Load departments once (for the filter dropdown + slug resolution)
  useEffect(() => {
    api.get("/departments").then(({ data }) => setDepartments(Array.isArray(data) ? data : [])).catch(() => setDepartments([]));
  }, []);

  // Resolve ?department=<slug> to an id when departments arrive
  useEffect(() => {
    if (deptSlug) { setDepartmentId(deptSlug); } if (false) {
      const match = departments.find((d) => d.slug === deptSlug || d.id === deptSlug);
      if (match) setDepartmentId(match.id);
    }
  }, [deptSlug, departments]);

  const reqRef = useRef(0);
  const load = useCallback(async () => {
    const myReq = ++reqRef.current;
    setProducts(null);
    const params = new URLSearchParams();
    if (search) params.set("search", search);
    if (departmentId) params.set("department_id", departmentId);
    if (maxPrice) params.set("max_price", maxPrice);
    params.set("limit", "500");
      params.set("sort", sort);
    try {
      const { data } = await api.get(`/products?${params.toString()}`);
      if (myReq === reqRef.current) setProducts(Array.isArray(data) ? data : []);
    } catch {
      if (myReq === reqRef.current) setProducts([]);
    }
  }, [search, departmentId, maxPrice, sort]);

  useEffect(() => { load(); }, [load]);

  const deptOptions = [["", "All departments"], ...departments.map((d) => [d.id, d.name])];
  const apparelSlugs = ["apparel", "mens-apparel", "womens-apparel", "boys-apparel", "girls-apparel", "childrens-apparel"]; const homeSlugs = ["home", "kitchen", "bedroom", "bathroom", "living-room", "dining-room", "home-garden"];
  const isApparel = apparelSlugs.includes(deptSlug) || apparelSlugs.includes(departmentId); const isHome = homeSlugs.includes(deptSlug) || homeSlugs.includes(departmentId);
  const deptNames = { apparel: "Apparel", "mens-apparel": "Men's", "womens-apparel": "Women's", "boys-apparel": "Boys", "girls-apparel": "Girls", home: "Home", kitchen: "Kitchen", bedroom: "Bedroom", bathroom: "Bathroom", "living-room": "Living Room", "dining-room": "Dining Room" }; const deptName = deptNames[departmentId] || departments.find((d) => d.id === departmentId)?.name || "Apparel";
  const subcats = [...new Set((products || []).map((p) => p.subcategory).filter(Boolean))];
  const shown = (products || []).filter((p) => sub === "All" || p.subcategory === sub);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <div className="border-b-2 border-black pb-4 mb-8 flex flex-wrap justify-between items-end gap-4">
        <div>
          <h1 className="text-4xl sm:text-5xl font-black uppercase tracking-tighter">The Store</h1>
          <p className="text-zinc-500 mt-1">{search ? `Results for "${search}"` : "Fresh gear, new drops weekly."}</p>
        </div>
        <Link to="/marketplace"><Btn variant="secondary" data-testid="store-resale-btn">Shop resale</Btn></Link>
      </div>

      {departments.length > 0 && (
        <div className="mb-8">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-black uppercase tracking-[0.2em] text-zinc-500">Browse departments</h2> <nav aria-label="Breadcrumb" className="mb-3 flex flex-wrap items-center gap-2 text-sm font-bold"><Link to="/" className="underline">Home</Link><span>›</span><Link to="/store" className="underline">All Departments</Link>{departmentId && (<><span>›</span><span>{isApparel && departmentId !== "apparel" ? "Apparel / " + deptName : isHome && departmentId !== "home" ? "Home / " + deptName : deptName}</span></>)}</nav>
          </div>
          <div className="flex flex-wrap gap-2">
            {[['', 'All'], ...departments.map((d) => [d.id, d.name])].map(([id, label]) => (
              <button
                key={id || 'all'}
                type="button"
                onClick={() => setDepartmentId(id)}
                className={`border-2 px-3 py-2 text-xs font-black uppercase tracking-wide transition-colors ${
                  departmentId === id ? 'bg-[#FF3B30] text-white border-[#FF3B30]' : 'border-black bg-white text-black hover:bg-zinc-100'
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
      )}

      {departmentId === "health-beauty" && (<section className="border-2 border-black bg-pink-100 p-4"><h2 className="text-2xl font-black uppercase">Health & Beauty</h2><p className="text-sm font-bold">Beauty & Personal Care - 100 items</p><div className="mt-3 flex gap-3 overflow-x-auto pb-2">{subcats.filter((s) => s !== "All").map((s) => { const p = (products || []).find((x) => x.subcategory === s); return (<button key={s} onClick={() => setSub(sub === s ? "All" : s)} className="flex w-20 shrink-0 flex-col items-center gap-1 text-center"><span className={`block h-16 w-16 overflow-hidden rounded-full border-2 ${sub === s ? "border-pink-600" : "border-black"} bg-white`}>{p?.image_url && <img src={p.image_url} alt={s} className="h-full w-full object-cover" />}</span><span className="text-[11px] font-bold leading-tight">{s}</span></button>); })}</div></section>)}{(isApparel || isHome) && (<section data-testid="apparel-category-header" className="mb-8 border-2 border-black bg-gradient-to-r from-orange-50 via-white to-rose-50 p-4 sm:p-6 brutal-shadow">
<h2 className="text-3xl sm:text-4xl font-black uppercase tracking-tight">{deptName}</h2>
<p className="mt-1 text-sm text-zinc-600">{deptName === "Children's Apparel" ? "Boys & girls styles — hoodies, tees, dresses, pajamas and more." : deptName === "Women's Apparel" ? "Dresses, tops, leggings, sweaters and everyday favorites." : "Hoodies, tees, shirts, jackets and everyday favorites."} {(products || []).length} styles to browse.</p>
<div className="mt-4 flex flex-wrap gap-2">{(isApparel ? [["apparel", "All Apparel"], ["mens-apparel", "Men's"], ["womens-apparel", "Women's"], ["boys-apparel", "Boys"], ["girls-apparel", "Girls"]] : [["home", "All Home"], ["kitchen", "Kitchen"], ["bedroom", "Bedroom"], ["bathroom", "Bathroom"], ["living-room", "Living Room"], ["dining-room", "Dining Room"]]).map(([slug, label]) => (<Link key={slug} to={"/store?department=" + slug} className={"border-2 border-black px-3 py-1.5 text-xs font-black uppercase " + ((deptSlug === slug || departmentId === slug) ? "bg-black text-white" : "bg-white")}>{label}</Link>))}</div>
<div className="mt-3 flex gap-2 overflow-x-auto pb-1" data-testid="apparel-subcategory-chips">{["All", ...subcats].map((c) => (<button key={c} type="button" onClick={() => setSub(c)} className={"shrink-0 rounded-full border-2 border-black px-3 py-1.5 text-xs font-black uppercase " + (sub === c ? "bg-[#FF3B30] text-white" : "bg-white hover:bg-zinc-100")}>{c}</button>))}</div>
<p className="mt-2 text-xs font-bold text-zinc-500">Showing {shown.length} of {(products || []).length} styles</p>
</section>)}
<div className="grid lg:grid-cols-[240px_1fr] gap-8">
        <aside className="space-y-6">
          <div className="flex items-center gap-2 font-black uppercase"><SlidersHorizontal size={18} /> Filters</div>
          <div>
            <h4 className="text-sm font-bold uppercase mb-2">Department</h4>
            <SelectFilter value={departmentId} onChange={setDepartmentId} options={deptOptions} />
          </div>
          <div>
            <h4 className="text-sm font-bold uppercase mb-2">Max price</h4>
            <input
              type="number"
              value={maxPrice}
              onChange={(e) => setMaxPrice(e.target.value)}
              placeholder="$"
              className="w-full border-2 border-zinc-200 focus:border-black px-3 py-2 outline-none"
              data-testid="store-max-price"
            />
          </div>
        </aside>

        <div>
          <div className="flex justify-between items-center mb-6">
            <p className="font-mono text-sm text-zinc-500 uppercase">{products ? `${products.length} products` : ""}</p>
            <div className="w-40">
              <SelectFilter value={sort} onChange={setSort} options={SORTS} small />
            </div>
          </div>
          {products === null ? (
            <Spinner />
          ) : shown.length === 0 ? (
            <EmptyState title="No products found" subtitle="Try a different search or filter." action={<Link to="/store"><Btn>Reset</Btn></Link>} />
          ) : (
            <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-4 md:gap-6" data-testid="store-grid">
              {shown.map((p) => <ProductCard key={p.id} product={p} />)}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

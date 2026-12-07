import Link from "next/link";
import { SiteShell } from "./components/site-shell";
import { ProductCard } from "./components/product-card";
import { CatalogUnavailable } from "./components/catalog-unavailable";
import { fetchCatalog, type Catalog } from "./lib/catalog";
export const dynamic = "force-dynamic";
type SearchParams = Record<string, string | string[] | undefined>;
function first(value: string | string[] | undefined): string {
  return (Array.isArray(value) ? value[0] : value) ?? "";
}
function pageHref(page: number, q: string, category: string): string {
  const params = new URLSearchParams();
  if (q) params.set("q", q);
  if (category) params.set("category", category);
  if (page > 1) params.set("page", String(page));
  return "/?" + params.toString();
}
export default async function Home({
  searchParams,
}: {
  searchParams: Promise<SearchParams>;
}) {
  const params = await searchParams;
  const q = first(params.q).trim().slice(0, 100);
  const category = first(params.category).slice(0, 80);
  const rawPage = first(params.page);
  const page =
    /^\d+$/.test(rawPage) &&
    Number.isSafeInteger(Number(rawPage)) &&
    Number(rawPage) > 0
      ? Math.min(Number(rawPage), 10000)
      : 1;
  const apiParams = new URLSearchParams({
    page: String(page),
    page_size: "12",
  });
  if (q) apiParams.set("q", q);
  if (category) apiParams.set("category", category);
  let result: Catalog;
  let categories: string[];
  try {
    const [catalog, categoryList] = await Promise.all([
      fetchCatalog<Catalog>("/api/v1/products?" + apiParams),
      fetchCatalog<{ items: string[] }>("/api/v1/categories"),
    ]);
    result = catalog;
    categories = categoryList.items;
  } catch {
    return (
      <SiteShell>
        <main id="main-content">
          <h1 className="sr-only">Κατάλογος προϊόντων</h1>
          <CatalogUnavailable />
        </main>
      </SiteShell>
    );
  }
  const pages = Math.ceil(result.total / result.page_size);
  return (
    <SiteShell>
      <main id="main-content">
        <section className="catalog-hero">
          <div>
            <p className="eyebrow">Ο ΚΑΤΑΛΟΓΟΣ ΣΟΥ</p>
            <h1>
              Μια καθαρή εικόνα.
              <br />
              <em>Για κάθε τιμή.</em>
            </h1>
          </div>
          <p className="hero-copy">
            Αναζήτησε προϊόντα και σύγκρινε την ίδια συσκευασία ανά αλυσίδα.
            Κάθε τιμή συνοδεύεται από την προέλευση και τον χρόνο καταγραφής
            της.
          </p>
        </section>
        <section className="catalog-section" aria-labelledby="catalog-heading">
          <div className="section-heading">
            <h2 id="catalog-heading">Εξερεύνηση προϊόντων</h2>
            <p>
              {result.total.toLocaleString("el-GR")}{" "}
              {result.total === 1 ? "αποτέλεσμα" : "αποτελέσματα"}
            </p>
          </div>
          <form className="search-form" method="get" action="/">
            <div className="search-field">
              <label htmlFor="search">Προϊόν ή μάρκα</label>
              <input
                id="search"
                name="q"
                type="search"
                defaultValue={q}
                maxLength={100}
                placeholder="π.χ. γάλα, ρύζι…"
              />
            </div>
            <div className="category-field">
              <label htmlFor="category">Κατηγορία</label>
              <select id="category" name="category" defaultValue={category}>
                <option value="">Όλες οι κατηγορίες</option>
                {category && !categories.includes(category) && (
                  <option value={category}>{category}</option>
                )}
                {categories.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>
            <button type="submit">
              Αναζήτηση <span aria-hidden="true">→</span>
            </button>
            {(q || category) && (
              <Link className="clear-link" href="/">
                Καθαρισμός
              </Link>
            )}
          </form>
          {(q || category) && (
            <p className="filter-summary">
              Φίλτρα:{" "}
              {[q && "«" + q + "»", category].filter(Boolean).join(" · ")}
            </p>
          )}
          {result.items.length > 0 ? (
            <div className="product-grid">
              {result.items.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </div>
          ) : (
            <section className="feedback-panel">
              <h2>
                {result.total > 0
                  ? "Αυτή η σελίδα δεν έχει προϊόντα."
                  : "Δεν βρέθηκαν προϊόντα."}
              </h2>
              <p>
                Δοκίμασε διαφορετική αναζήτηση ή επέστρεψε στην αρχή του
                καταλόγου.
              </p>
              <Link
                className="button-link"
                href={result.total > 0 ? pageHref(1, q, category) : "/"}
              >
                Επιστροφή στον κατάλογο
              </Link>
            </section>
          )}
          {pages > 1 && result.items.length > 0 && (
            <nav className="pagination" aria-label="Σελίδες καταλόγου">
              {page > 1 ? (
                <Link href={pageHref(page - 1, q, category)} rel="prev">
                  ← Προηγούμενη
                </Link>
              ) : (
                <span aria-disabled="true">← Προηγούμενη</span>
              )}
              <span>
                Σελίδα {page} από {pages}
              </span>
              {page < pages ? (
                <Link href={pageHref(page + 1, q, category)} rel="next">
                  Επόμενη →
                </Link>
              ) : (
                <span aria-disabled="true">Επόμενη →</span>
              )}
            </nav>
          )}
        </section>
        <p className="catalog-note">
          Η απουσία τιμής σημαίνει ότι δεν υπάρχει καταγεγραμμένη παρατήρηση·
          δεν αποδεικνύει έλλειψη αποθέματος.
        </p>
      </main>
    </SiteShell>
  );
}

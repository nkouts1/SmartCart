export type Offer = {
  retailer_id: number;
  retailer_name: string;
  price_cents: number;
  observed_at: string;
  source_name: string;
  sales_channel: string;
  data_kind: string;
};
export type Product = {
  id: number;
  name: string;
  brand: string;
  category: string;
  quantity: string;
  unit: string;
  data_kind: string;
  offers: Offer[];
  best_price_cents: number | null;
};
export type Catalog = {
  items: Product[];
  total: number;
  page: number;
  page_size: number;
  data_kind: string;
};
export type ProductDetail = Product & {
  history: Offer[];
  history_limit: number;
  history_has_more: boolean;
};
export class CatalogError extends Error {
  constructor(public readonly status: number) {
    super("Catalog request failed");
  }
}
export async function fetchCatalog<T>(path: string): Promise<T> {
  const base = (process.env.API_URL ?? "http://127.0.0.1:8000").replace(
    /\/$/,
    "",
  );
  const response = await fetch(base + path, {
    cache: "no-store",
    signal: AbortSignal.timeout(5000),
  });
  if (!response.ok) throw new CatalogError(response.status);
  return response.json() as Promise<T>;
}
// Integer cents for comparisons; division is for display only.
export function formatPrice(cents: number): string {
  return new Intl.NumberFormat("el-GR", {
    style: "currency",
    currency: "EUR",
  }).format(cents / 100);
}
export function formatObservedAt(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Άγνωστος χρόνος"
    : new Intl.DateTimeFormat("el-GR", {
        dateStyle: "medium",
        timeStyle: "short",
        timeZone: "Europe/Athens",
      }).format(date);
}
export function channelLabel(value: string): string {
  const labels: Record<string, string> = {
    eshop: "Ηλεκτρονικό κατάστημα",
    physical_store: "Φυσικό κατάστημα",
    click_collect: "Click & Collect",
    marketplace: "Marketplace",
  };
  return labels[value] ?? value;
}

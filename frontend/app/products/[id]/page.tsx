import Link from "next/link";
import { notFound } from "next/navigation";
import { SiteShell } from "../../components/site-shell";
import { CatalogUnavailable } from "../../components/catalog-unavailable";
import {
  CatalogError,
  channelLabel,
  fetchCatalog,
  formatObservedAt,
  formatPrice,
  type ProductDetail,
} from "../../lib/catalog";
export const dynamic = "force-dynamic";
export default async function ProductPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  if (!/^\d+$/.test(id)) notFound();
  let product: ProductDetail;
  try {
    product = await fetchCatalog<ProductDetail>("/api/v1/products/" + id);
  } catch (error) {
    if (error instanceof CatalogError && error.status === 404) notFound();
    return (
      <SiteShell>
        <main id="main-content">
          <CatalogUnavailable />
        </main>
      </SiteShell>
    );
  }
  return (
    <SiteShell>
      <main id="main-content" className="product-detail">
        <Link className="back-link" href="/">
          ← Όλα τα προϊόντα
        </Link>
        <section className="detail-heading">
          <div>
            <p className="eyebrow">
              {product.category} · {product.brand}
            </p>
            <h1>{product.name}</h1>
            <p className="detail-package">
              {product.quantity} {product.unit} · Ίδια συσκευασία σε κάθε
              σύγκριση
            </p>
          </div>
          <div className="detail-best">
            <span>Χαμηλότερη καταγεγραμμένη</span>
            <strong>
              {product.best_price_cents === null
                ? "Χωρίς τιμή"
                : formatPrice(product.best_price_cents)}
            </strong>
          </div>
        </section>
        <section aria-labelledby="offers-heading">
          <div className="section-heading">
            <h2 id="offers-heading">Τιμές ανά αλυσίδα</h2>
            <p>Συνθετικές παρατηρήσεις</p>
          </div>
          {product.offers.length > 0 ? (
            <div className="detail-offers">
              {product.offers.map((offer) => (
                <article
                  className="retailer-card"
                  key={offer.retailer_id + "-" + offer.sales_channel}
                >
                  <h3>{offer.retailer_name}</h3>
                  <strong className="retailer-price">
                    {formatPrice(offer.price_cents)}
                  </strong>
                  <dl>
                    <div>
                      <dt>Κανάλι</dt>
                      <dd>{channelLabel(offer.sales_channel)}</dd>
                    </div>
                    <div>
                      <dt>Πηγή</dt>
                      <dd>{offer.source_name}</dd>
                    </div>
                    <div>
                      <dt>Καταγραφή (ώρα Ελλάδας)</dt>
                      <dd>
                        <time dateTime={offer.observed_at}>
                          {formatObservedAt(offer.observed_at)}
                        </time>
                      </dd>
                    </div>
                  </dl>
                </article>
              ))}
            </div>
          ) : (
            <div className="feedback-panel">
              <p>Δεν υπάρχουν καταγεγραμμένες τιμές για αυτό το προϊόν.</p>
            </div>
          )}
        </section>
        <section className="history-section" aria-labelledby="history-heading">
          <div className="section-heading">
            <h2 id="history-heading">Αρχείο παρατηρήσεων</h2>
          </div>
          <p className="section-description">
            Εμφανίζονται μόνο οι αποθηκευμένες παρατηρήσεις. Δεν συμπληρώνουμε
            ημερομηνίες για τις οποίες δεν υπάρχουν δεδομένα.
          </p>
          {product.history_has_more && (
            <p className="catalog-note">
              Εμφανίζονται οι {product.history_limit} πιο πρόσφατες
              παρατηρήσεις. Υπάρχουν επιπλέον εγγραφές στη βάση.
            </p>
          )}
          {product.history.length > 0 ? (
            <div className="table-scroll">
              <table>
                <caption className="sr-only">
                  Αποθηκευμένες παρατηρήσεις τιμής για {product.name}
                </caption>
                <thead>
                  <tr>
                    <th scope="col">Καταγραφή (ώρα Ελλάδας)</th>
                    <th scope="col">Αλυσίδα</th>
                    <th scope="col">Τιμή</th>
                    <th scope="col">Πηγή / Κανάλι</th>
                  </tr>
                </thead>
                <tbody>
                  {product.history.map((offer, index) => (
                    <tr
                      key={
                        offer.retailer_id +
                        "-" +
                        offer.observed_at +
                        "-" +
                        index
                      }
                    >
                      <td>
                        <time dateTime={offer.observed_at}>
                          {formatObservedAt(offer.observed_at)}
                        </time>
                      </td>
                      <td>{offer.retailer_name}</td>
                      <td>{formatPrice(offer.price_cents)}</td>
                      <td>
                        {offer.source_name}
                        <span className="table-secondary">
                          {channelLabel(offer.sales_channel)}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="catalog-note">Δεν υπάρχουν ιστορικές παρατηρήσεις.</p>
          )}
        </section>
        <p className="catalog-note">
          Οι τιμές δεν εγγυώνται διαθεσιμότητα ή τελικό κόστος αγοράς. Δεν
          περιλαμβάνουν μεταφορικά ή κόστος μετακίνησης.
        </p>
      </main>
    </SiteShell>
  );
}

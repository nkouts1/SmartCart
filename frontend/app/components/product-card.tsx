import Link from "next/link";
import { formatPrice, type Product } from "../lib/catalog";
export function ProductCard({ product }: { product: Product }) {
  return (
    <article className="product-card">
      <div className="product-card-top">
        <span className="category-tag">{product.category}</span>
        <span className="package-size">
          {product.quantity} {product.unit}
        </span>
      </div>
      <p className="brand-label">{product.brand}</p>
      <h2>
        <Link href={"/products/" + product.id}>{product.name}</Link>
      </h2>
      <div className="best-price">
        <span>Χαμηλότερη καταγεγραμμένη</span>
        <strong>
          {product.best_price_cents === null
            ? "Χωρίς τιμή"
            : formatPrice(product.best_price_cents)}
        </strong>
      </div>
      <ul className="offer-list" aria-label={"Τιμές για " + product.name}>
        {product.offers.map((offer) => (
          <li key={offer.retailer_id + "-" + offer.sales_channel}>
            <span>{offer.retailer_name}</span>
            <span
              className={
                offer.price_cents === product.best_price_cents
                  ? "lowest-offer"
                  : ""
              }
            >
              {formatPrice(offer.price_cents)}
            </span>
          </li>
        ))}
        {product.offers.length === 0 && (
          <li>
            <span>Δεν υπάρχουν διαθέσιμες παρατηρήσεις τιμής.</span>
          </li>
        )}
      </ul>
      <Link className="detail-link" href={"/products/" + product.id}>
        Τιμές &amp; προέλευση <span aria-hidden="true">↗</span>
      </Link>
    </article>
  );
}

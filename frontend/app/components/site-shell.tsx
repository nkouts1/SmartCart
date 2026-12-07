import Link from "next/link";
export function SiteShell({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <div className="site-shell">
      <a className="skip-link" href="#main-content">
        Μετάβαση στο περιεχόμενο
      </a>
      <header className="site-header">
        <Link href="/" className="wordmark" aria-label="SmartCart αρχική">
          SmartCart<span>●</span>
        </Link>
        <span className="environment-label">
          <span aria-hidden="true" />
          Τοπική δοκιμαστική έκδοση
        </span>
      </header>
      <aside
        className="demo-banner"
        aria-label="Επισήμανση δοκιμαστικών δεδομένων"
      >
        <strong>Συνθετικά δεδομένα</strong>
        <span>
          Τα προϊόντα, οι τιμές και οι αλυσίδες είναι φανταστικά. Δεν αποτελούν
          τιμές αγοράς.
        </span>
      </aside>
      {children}
      <footer className="site-footer">
        <span>SmartCart · Shop smarter. Spend less.</span>
        <span>Πρώτα η διαφάνεια, μετά η σύγκριση.</span>
      </footer>
    </div>
  );
}

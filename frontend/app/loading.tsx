import { SiteShell } from "./components/site-shell";
export default function Loading() {
  return (
    <SiteShell>
      <main id="main-content">
        <section className="feedback-panel" role="status">
          <p className="eyebrow">SMARTCART</p>
          <h1>Φόρτωση καταλόγου…</h1>
          <p>Ετοιμάζουμε τις διαθέσιμες παρατηρήσεις τιμών.</p>
        </section>
      </main>
    </SiteShell>
  );
}

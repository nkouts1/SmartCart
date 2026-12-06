export const dynamic = "force-dynamic";

async function getStatus(): Promise<string> {
  try {
    const response = await fetch((process.env.API_URL ?? "http://127.0.0.1:8000") + "/readyz",
      { cache: "no-store", signal: AbortSignal.timeout(4000) });
    return response.ok ? "API και βάση δεδομένων διαθέσιμα" : "Η βάση δεδομένων δεν είναι διαθέσιμη";
  } catch {
    return "Δεν υπάρχει σύνδεση με το API";
  }
}

export default async function Home() {
  const status = await getStatus();
  return <main>
    <header><a href="/" aria-label="SmartCart αρχική">SmartCart<span>●</span></a><span>Τοπικό περιβάλλον ανάπτυξης</span></header>
    <section className="hero">
      <p className="eyebrow">SHOP SMARTER. SPEND LESS.</p>
      <h1>Κάθε αγορά,<br /><em>μια καλύτερη απόφαση.</em></h1>
      <p className="intro">Το SmartCart ξεκινά από μια απλή ιδέα: να γνωρίζεις το πραγματικό κόστος των αγορών σου.</p>
      <p className="badge">Phase 1 · Θεμέλια εφαρμογής</p>
    </section>
    <section className="grid" aria-label="Κατάσταση ανάπτυξης">
      <article><span>01 / ΥΠΟΔΟΜΗ</span><h2>Η βάση για όσα έρχονται.</h2><p role="status">{status}</p><p>Next.js · FastAPI · PostgreSQL</p></article>
      <article><span>02 / ΔΕΔΟΜΕΝΑ</span><h2>Πρώτα η αξιοπιστία.</h2><p>Δεν έχουν εισαχθεί προϊόντα ή τιμές. Οι πραγματικές πηγές δεδομένων δεν έχουν ενεργοποιηθεί.</p></article>
      <article><span>03 / ΕΠΟΜΕΝΟ ΒΗΜΑ</span><h2>Ο κατάλογός σου.</h2><p>Ακολουθούν migrations, ελεγχόμενο import και αναζήτηση προϊόντων με σαφή προέλευση δεδομένων.</p></article>
    </section>
    <footer>SmartCart · Ανεξάρτητη πλατφόρμα καταναλωτικών αποφάσεων</footer>
  </main>;
}

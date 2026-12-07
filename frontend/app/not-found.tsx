import Link from "next/link";
import { SiteShell } from "./components/site-shell";
export default function NotFound() {
  return (
    <SiteShell>
      <main id="main-content">
        <section className="feedback-panel">
          <p className="eyebrow">404</p>
          <h1>Το προϊόν δεν βρέθηκε.</h1>
          <p>Ο σύνδεσμος δεν αντιστοιχεί σε προϊόν του καταλόγου.</p>
          <Link className="button-link" href="/">
            Επιστροφή στον κατάλογο
          </Link>
        </section>
      </main>
    </SiteShell>
  );
}

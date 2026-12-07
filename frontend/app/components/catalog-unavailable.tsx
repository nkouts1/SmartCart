import Link from "next/link";
export function CatalogUnavailable() {
  return (
    <section className="feedback-panel" role="alert">
      <span className="section-kicker">ΠΡΟΣΩΡΙΝΑ ΜΗ ΔΙΑΘΕΣΙΜΟ</span>
      <h2>Δεν μπορέσαμε να φορτώσουμε τον κατάλογο.</h2>
      <p>
        Η υπηρεσία ή η βάση δεδομένων δεν είναι διαθέσιμη. Δοκίμασε ξανά σε
        λίγο.
      </p>
      <Link className="button-link" href="/">
        Νέα προσπάθεια
      </Link>
    </section>
  );
}

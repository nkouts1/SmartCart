"use client";
export default function Error({ reset }: { reset: () => void }) {
  return (
    <main className="feedback-panel" role="alert">
      <h1>Παρουσιάστηκε ένα πρόβλημα.</h1>
      <p>Δεν ήταν δυνατή η εμφάνιση της σελίδας.</p>
      <button type="button" onClick={reset}>
        Δοκίμασε ξανά
      </button>
    </main>
  );
}

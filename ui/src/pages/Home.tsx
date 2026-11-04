import { SEGMENTS } from "../registry/segments";
import { SegmentCard } from "../components/SegmentCard";
import { useApp } from "../app/AppContext";
import { STRINGS } from "../i18n";

export function Home() {
  const { t } = useApp();
  return (
    <>
      <section className="hero-sky px-4 py-14 text-center">
        <h1 className="mb-4 text-2xl font-semibold text-muted">{t.appName}</h1>
        {/* One plain line, in the UI face: nothing here should look like verse the platform wrote. */}
        <p lang="ar" className="mx-auto max-w-3xl text-3xl font-bold text-accent sm:text-4xl">
          {STRINGS.ar.principle}
        </p>
        <p lang="en" dir="ltr" className="mx-auto mt-2 max-w-2xl text-sm text-muted">
          {STRINGS.en.principle}
        </p>
        <p className="mx-auto mt-4 max-w-xl text-muted">{t.heroLead}</p>
      </section>
      <div className="weave" aria-hidden />
      <section className="mx-auto grid max-w-6xl gap-4 px-4 py-8 sm:grid-cols-2 lg:grid-cols-3">
        {SEGMENTS.map((s) => (
          <SegmentCard key={s.id} segment={s} />
        ))}
      </section>
    </>
  );
}

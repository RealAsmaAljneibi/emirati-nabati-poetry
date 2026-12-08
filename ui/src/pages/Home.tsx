import { useState } from "react";
import { Columns2, Scale, Search } from "lucide-react";
import { AssessorGuide } from "../components/AssessorGuide";
import { pick, useApp } from "../app/AppContext";
import { InsertPoem } from "../components/InsertPoem";
import { PoeticScale } from "../components/PoeticScale";
import { LookupVerse } from "../components/LookupVerse";

type Tab = "insert" | "scale" | "lookup";

/** One page, three independent tools. Text moves between them: a line from the poem can go to the scale or to the lookup. */
export function Home() {
  const { t, lang } = useApp();
  const [tab, setTab] = useState<Tab>("insert");
  const [poem, setPoem] = useState(""); // every field starts empty: the platform shows no sample verse
  const [line, setLine] = useState("");
  const [query, setQuery] = useState("");
  const [lookupRun, setLookupRun] = useState(0);
  const [insertRun, setInsertRun] = useState(0);
  const [scaleRun, setScaleRun] = useState(0);

  const TABS: { id: Tab; icon: typeof Scale; ar: string; en: string; subAr: string; subEn: string }[] = [
    {
      id: "insert",
      icon: Columns2,
      ar: "أدخل قصيدة",
      en: "Insert a poem",
      subAr: "الصق أو ارفع، فيُقسَّم إلى صدر وعجز",
      subEn: "Paste or upload; split into sadr and ajuz",
    },
    {
      id: "scale",
      icon: Scale,
      ar: "الميزان الشعري",
      en: "Poetic scale",
      subAr: "الحركات، الرموز، النبضات، والكسر",
      subEn: "Vowel marks, symbols, beats and breaks",
    },
    {
      id: "lookup",
      icon: Search,
      ar: "ابحث عن بيت",
      en: "Look up a verse",
      subAr: "القصيدة، ما ارتبط بها، وقصتها",
      subEn: "The poem, its linked poems and its story",
    },
  ];

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="mb-1 text-2xl font-semibold">{t.appName}</h1>
      <p className="mb-6 text-muted">
        {pick(lang, "ثلاث أدوات مستقلة؛ ابدأ بأيّها شئت.", "Three independent tools; start with any of them.")}
      </p>

      <AssessorGuide
        onTry={(tool, ex) => {
          if (tool === "insert") {
            setPoem(ex.paragraph);
            setTab("insert");
            setInsertRun((n) => n + 1);
          } else if (tool === "scale") {
            setLine(ex.line);
            setTab("scale");
            setScaleRun((n) => n + 1);
          } else {
            setQuery(ex.query);
            setTab("lookup");
            setLookupRun((n) => n + 1);
          }
        }}
      />

      <div role="tablist" className="mb-6 grid gap-3 sm:grid-cols-3">
        {TABS.map(({ id, icon: Icon, ar, en, subAr, subEn }) => {
          const on = tab === id;
          return (
            <button
              key={id}
              type="button"
              role="tab"
              aria-selected={on}
              onClick={() => setTab(id)}
              className={`flex items-center gap-3 rounded-xl border p-4 text-start transition ${
                on ? "border-accent bg-accent text-accent-ink shadow" : "border-line hover:border-accent"
              }`}
            >
              <Icon className="h-7 w-7 shrink-0" aria-hidden />
              <span>
                <span className="block text-lg font-semibold">{pick(lang, ar, en)}</span>
                <span className={`block text-sm ${on ? "" : "text-muted"}`}>{pick(lang, subAr, subEn)}</span>
              </span>
            </button>
          );
        })}
      </div>

      <section role="tabpanel" className="rounded-2xl border border-line p-5">
        <div hidden={tab !== "insert"}>
          <InsertPoem
            text={poem}
            onText={setPoem}
            autoRun={insertRun}
            onScale={(b) => {
              setLine(b);
              setTab("scale");
            }}
            onLookup={(q) => {
              setQuery(q);
              setTab("lookup");
              setLookupRun((n) => n + 1);
            }}
          />
        </div>
        <div hidden={tab !== "scale"}>
          <PoeticScale text={line} onText={setLine} autoRun={scaleRun} />
        </div>
        <div hidden={tab !== "lookup"}>
          <LookupVerse query={query} onQuery={setQuery} autoRun={lookupRun} />
        </div>
      </section>
    </main>
  );
}

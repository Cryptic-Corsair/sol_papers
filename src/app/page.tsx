import {
  Download,
  FileText,
  PenLine,
  Sigma,
  ScanSearch,
  ExternalLink,
  CheckCircle2,
  Layers,
} from 'lucide-react'

const PAPERS = [
  {
    code: 'WPH11/01',
    session: 'October 2020',
    title: 'Unit 1 — Mechanics and Materials',
    pages: 28,
    marks: 80,
    size: '1.9 MB',
    href: '/papers/wph11-2020-oct-solved.pdf',
    scheme: 'WPH11_01_2010_MS',
    note: 'The June 2020 exams were cancelled — these papers were prepared for that series and sat in October 2020 (the cover keeps the May date). The next session after January 2020.',
    fresh: true,
  },
  {
    code: 'WPH11/01',
    session: 'January 2020',
    title: 'Unit 1 — Mechanics and Materials',
    pages: 24,
    marks: 80,
    size: '1.7 MB',
    href: '/papers/wph11-2020-jan-solved.pdf',
    scheme: 'WPH11_01_MS_2020',
    note: null,
    fresh: false,
  },
]

const FEATURES = [
  {
    icon: CheckCircle2,
    title: 'Section A, crossed and explained',
    body: 'Every multiple-choice answer is crossed into the printed option box, with the reason the mark scheme gives (and why the distractors fail) written beside it.',
  },
  {
    icon: PenLine,
    title: 'Section B, in the spaces provided',
    body: 'The marking points are turned into a coherent candidate answer and written onto the paper’s own dotted lines — and the answers link up: later parts start “Using (a)…” and “From (b)(ii)…” the way a full-mark script flows.',
  },
  {
    icon: Sigma,
    title: 'Real mathematics, drawn in ink',
    body: 'Stacked fractions, square roots with true vinculum bars, superscripts and subscripts — and, where the answer itself is graphical, the drawing is done on the paper: trajectories, shifted load curves and gradient readings marked right on the printed diagrams.',
  },
  {
    icon: ScanSearch,
    title: 'Mark scheme wording, kept honest',
    body: 'Allow / e.c.f. / acceptable ranges are noted in lighter ink exactly as the published mark scheme allows them, so you can see where the marks flex.',
  },
]

const PREVIEWS = [
  { src: '/previews/mcq.jpg', label: 'Section A — cross in the box, reason beside it' },
  { src: '/previews/working.jpg', label: 'Section B — working on the printed lines' },
  { src: '/previews/fractions.jpg', label: 'Fractions and tails completed in ink' },
  { src: '/previews/trajectory.jpg', label: 'Oct 2020 — the flare’s path drawn on the diagram' },
]

const STEPS = [
  {
    n: '01',
    title: 'The paper, untouched',
    body: 'The original Pearson question paper is kept as vector print — every rule, box and axis is exactly where candidates found it on exam day.',
  },
  {
    n: '02',
    title: 'The mark scheme, re-read as answers',
    body: 'Each marking point is structured into a line a candidate would actually write, then placed onto the answer grid the paper provides.',
  },
  {
    n: '03',
    title: 'Checked line by line',
    body: 'Placement is measured against the printed rules, widths checked to the margin, and every numeric answer re-computed against the mark scheme’s own examples.',
  },
]

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col bg-[#faf6ee] text-[#22252b]">
      {/* header */}
      <header className="border-b border-[#e5ddcc]">
        <div className="mx-auto max-w-5xl px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-[#142985] text-white grid place-items-center">
              <FileText className="w-4 h-4" aria-hidden="true" />
            </div>
            <span className="font-display font-semibold text-lg tracking-tight">
              Solved Papers
            </span>
          </div>
          <span className="text-sm text-[#6b6455] hidden sm:block">
            Edexcel IAL Physics · WPH11
          </span>
        </div>
      </header>

      <main className="flex-1">
        {/* hero + download */}
        <section className="mx-auto max-w-5xl px-6 pt-14 pb-10">
          <p className="text-sm font-medium tracking-wide text-[#142985] uppercase">
            Past papers, solved
          </p>
          <h1 className="font-display text-4xl sm:text-5xl font-semibold leading-[1.1] tracking-tight mt-3 max-w-3xl">
            The question paper and its mark scheme,
            <span className="text-[#142985]"> written into one document.</span>
          </h1>
          <p className="mt-5 text-lg text-[#5c574a] max-w-2xl leading-relaxed">
            Each session’s paper, combined with its own mark scheme: the marking
            points written into the spaces provided, as a candidate would set them
            out. Print it, read it beside your own attempts, mark yourself honestly.
          </p>

          {/* download cards */}
          <div className="mt-10 grid gap-6 md:grid-cols-2">
            {PAPERS.map((p) => (
              <div
                key={p.href}
                className="rounded-2xl border border-[#e2d9c6] bg-white shadow-[0_1px_2px_rgba(60,50,30,0.06),0_12px_32px_-12px_rgba(60,50,30,0.18)] overflow-hidden flex flex-col"
              >
                <div className="p-6 sm:p-7 flex-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-xs font-semibold tracking-wide bg-[#142985]/10 text-[#142985] rounded-full px-2.5 py-1">
                      {p.code}
                    </span>
                    <span className="text-xs font-semibold tracking-wide bg-[#8a5a00]/10 text-[#7a4f00] rounded-full px-2.5 py-1">
                      {p.session}
                    </span>
                    {p.fresh && (
                      <span className="text-xs font-semibold tracking-wide bg-[#0e6b3f]/10 text-[#0e6b3f] rounded-full px-2.5 py-1">
                        New · linked answers + annotated diagrams
                      </span>
                    )}
                  </div>
                  <h2 className="font-display text-xl font-semibold mt-3 tracking-tight">
                    {p.title} — solved
                  </h2>
                  {p.note && (
                    <p className="mt-2 text-[13.5px] text-[#6b6455] leading-relaxed">
                      {p.note}
                    </p>
                  )}
                  <p className="mt-3 text-[15px] text-[#5c574a] leading-relaxed">
                    The full {p.marks}-mark paper worked in ink: Section A crossed with
                    two-line reasons, Section B written onto the paper’s own answer
                    lines, sketches drawn where the answer is graphical, and the
                    scheme’s alternatives (allow / e.c.f.) noted in lighter ink.
                  </p>
                  <div className="mt-4 flex items-center gap-4 text-sm text-[#6b6455]">
                    <span className="inline-flex items-center gap-1.5">
                      <FileText className="w-4 h-4" aria-hidden="true" /> {p.pages} pages
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <Layers className="w-4 h-4" aria-hidden="true" /> {p.marks} marks
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <Download className="w-4 h-4" aria-hidden="true" /> PDF · {p.size}
                    </span>
                  </div>
                </div>
                <div className="px-6 sm:px-7 pb-6 sm:pb-7">
                  <a
                    href={p.href}
                    download
                    className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-[#142985] px-6 py-3.5 text-white font-semibold text-[15px] hover:bg-[#0f2069] transition-colors min-h-[48px]"
                  >
                    <Download className="w-5 h-5" aria-hidden="true" />
                    Download the solved paper
                  </a>
                  <p className="mt-2 text-[11.5px] text-[#8a8271]">
                    Scheme: {p.scheme}, Pearson Education Ltd 2020 · via Physics &amp; Maths Tutor
                  </p>
                </div>
              </div>
            ))}
          </div>
          <p className="mt-3 text-sm text-[#8a8271]">
            Free, no sign-in. Sources: WPH11/01 question papers and their published
            mark schemes, Pearson Education Ltd 2020. For private study.
          </p>
        </section>

        {/* previews */}
        <section className="mx-auto max-w-5xl px-6 py-10">
          <h2 className="font-display text-2xl font-semibold tracking-tight">
            Look inside
          </h2>
          <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {PREVIEWS.map((pv) => (
              <figure
                key={pv.src}
                className="rounded-xl border border-[#e5ddcc] bg-white p-3 hover:shadow-md transition-shadow"
              >
                <img
                  src={pv.src}
                  alt={pv.label}
                  className="rounded-lg border border-[#eee7d8] w-full"
                />
                <figcaption className="pt-3 pb-1 text-sm text-[#6b6455] leading-snug">
                  {pv.label}
                </figcaption>
              </figure>
            ))}
          </div>
        </section>

        {/* features */}
        <section className="mx-auto max-w-5xl px-6 py-10">
          <h2 className="font-display text-2xl font-semibold tracking-tight">
            What goes into each one
          </h2>
          <div className="mt-6 grid gap-5 sm:grid-cols-2">
            {FEATURES.map((f) => (
              <div
                key={f.title}
                className="rounded-xl border border-[#e5ddcc] bg-white p-6"
              >
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-lg bg-[#142985]/10 text-[#142985] grid place-items-center">
                    <f.icon className="w-4.5 h-4.5" aria-hidden="true" />
                  </div>
                  <h3 className="font-semibold text-[17px]">{f.title}</h3>
                </div>
                <p className="mt-3 text-[15px] text-[#5c574a] leading-relaxed">
                  {f.body}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* method */}
        <section className="mx-auto max-w-5xl px-6 py-10">
          <h2 className="font-display text-2xl font-semibold tracking-tight">
            How they are made
          </h2>
          <div className="mt-6 grid gap-5 sm:grid-cols-3">
            {STEPS.map((s) => (
              <div key={s.n} className="rounded-xl border border-[#e5ddcc] bg-white p-6">
                <span className="font-display text-sm font-semibold text-[#142985]">
                  {s.n}
                </span>
                <h3 className="font-semibold text-[17px] mt-2">{s.title}</h3>
                <p className="mt-2 text-[15px] text-[#5c574a] leading-relaxed">
                  {s.body}
                </p>
              </div>
            ))}
          </div>
          <div className="mt-8 rounded-xl border border-dashed border-[#c9bfa8] bg-[#f5efe2] p-5 text-[15px] text-[#5c574a]">
            <span className="font-semibold text-[#142985]">More sessions are being built</span>{' '}
            — each paper takes a full careful pass through its mark scheme before it
            is published here.
          </div>
        </section>
      </main>

      {/* footer */}
      <footer className="mt-auto border-t border-[#e5ddcc] bg-[#f3ecdd]">
        <div className="mx-auto max-w-5xl px-6 py-6 flex flex-col sm:flex-row gap-3 sm:items-center sm:justify-between text-sm text-[#6b6455]">
          <p>
            Not affiliated with or endorsed by Pearson Education Ltd. Question
            papers and mark schemes © Pearson Education Ltd.
          </p>
          <a
            href="https://www.physicsandmathstutor.com"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 text-[#142985] font-medium hover:underline"
          >
            Papers via Physics &amp; Maths Tutor <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
          </a>
        </div>
      </footer>
    </div>
  )
}

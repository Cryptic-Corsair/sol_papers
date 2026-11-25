import {
  Download,
  FileText,
  PenLine,
  Sigma,
  ScanSearch,
  ExternalLink,
  CheckCircle2,
} from 'lucide-react'

const PAPERS = [
  {
    code: '6PH01/01',
    unit: 'Physics on the Go',
    session: 'June 2016',
    href: '/papers/6ph01-2016-june-solved.pdf',
    scheme: '46646_MS',
    fresh: true,
  },
  {
    code: 'WPH01/01',
    unit: 'Physics on the Go',
    session: 'October 2017',
    href: '/papers/wph01-2017-oct-solved.pdf',
    scheme: 'WPH01_01_MS_1710',
    fresh: false,
  },
  {
    code: 'WPH01/01',
    unit: 'Physics on the Go',
    session: 'June 2017',
    href: '/papers/wph01-2017-june-solved.pdf',
    scheme: 'WPH01_01_MS_1706',
    fresh: false,
  },
  {
    code: 'WPH01/01',
    unit: 'Physics on the Go',
    session: 'January 2017',
    href: '/papers/wph01-2017-jan-solved.pdf',
    scheme: 'WPH01_01_MS_1701',
    fresh: false,
  },
  {
    code: 'WPH01/01',
    unit: 'Physics on the Go',
    session: 'June 2016',
    href: '/papers/wph01-2016-june-solved.pdf',
    scheme: 'WPH01_01_MS_1606',
    fresh: false,
  },
  {
    code: 'WPH01/01',
    unit: 'Physics on the Go',
    session: 'January 2016',
    href: '/papers/wph01-2016-jan-solved.pdf',
    scheme: 'IA043307',
    fresh: false,
  },
  {
    code: 'WPH01/01',
    unit: 'Physics on the Go',
    session: 'June 2015',
    href: '/papers/wph01-2015-june-solved.pdf',
    scheme: 'IA042386',
    fresh: false,
  },
  {
    code: 'WPH01/01',
    unit: 'Physics on the Go',
    session: 'January 2015',
    href: '/papers/wph01-2015-jan-solved.pdf',
    scheme: 'IA040640',
    fresh: false,
  },
  {
    code: 'WPH11/01',
    unit: 'Mechanics and Materials',
    session: 'October 2023',
    href: '/papers/wph11-2023-oct-solved.pdf',
    scheme: 'WPH11_01_MS_2310',
    fresh: false,
  },
  {
    code: 'WPH11/01',
    unit: 'Mechanics and Materials',
    session: 'June 2023',
    href: '/papers/wph11-2023-june-solved.pdf',
    scheme: 'WPH11_01_MS_2306',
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
    body: 'Allow / e.c.f. / acceptable ranges are noted in ink exactly as the published mark scheme allows them, so you can see where the marks flex.',
  },
]

const PREVIEWS = [
  { src: '/previews/mcq.jpg', label: 'Section A — cross in the box, reason beside it' },
  { src: '/previews/working.jpg', label: 'Section B — working on the printed lines' },
  { src: '/previews/fractions.jpg', label: 'Fractions and tails completed in ink' },
  { src: '/previews/trajectory.jpg', label: 'A projectile’s path drawn on the printed diagram' },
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
            Edexcel Physics · Unit 1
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

          {/* download list — one row per paper: name left, button right */}
          <div className="mt-10 rounded-2xl border border-[#e2d9c6] bg-white shadow-[0_1px_2px_rgba(60,50,30,0.06),0_12px_32px_-12px_rgba(60,50,30,0.18)] divide-y divide-[#eee7d8] overflow-hidden">
            {PAPERS.map((p) => (
              <div
                key={p.href}
                className="flex items-center gap-4 px-5 sm:px-6 py-4"
              >
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2.5 flex-wrap">
                    <h2 className="font-display font-semibold text-[16.5px] tracking-tight">
                      {p.code} · {p.session} — solved
                    </h2>
                    {p.fresh && (
                      <span className="text-[11px] font-semibold tracking-wide bg-[#0e6b3f]/10 text-[#0e6b3f] rounded-full px-2 py-0.5">
                        New
                      </span>
                    )}
                  </div>
                  <p className="text-[12px] text-[#8a8271] mt-0.5">
                    Unit 1 — {p.unit} · scheme {p.scheme} · Pearson Education Ltd
                  </p>
                </div>
                <a
                  href={p.href}
                  download
                  className="shrink-0 inline-flex items-center gap-2 rounded-xl bg-[#142985] px-4 sm:px-5 py-2.5 text-white font-semibold text-sm hover:bg-[#0f2069] transition-colors min-h-[44px]"
                >
                  <Download className="w-4 h-4" aria-hidden="true" />
                  Download
                </a>
              </div>
            ))}
          </div>
          <p className="mt-3 text-sm text-[#8a8271]">
            Free, no sign-in. Sources: WPH11/01, WPH01/01 and 6PH01/01 question papers
            and their published mark schemes, Pearson Education Ltd. For private study.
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
            is published here. Working through the earlier sessions next.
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
            href="https://papermunch.org/edexcel/ial/physics/"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 text-[#142985] font-medium hover:underline"
          >
            Papers via Pearson Education Ltd / papermunch <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
          </a>
        </div>
      </footer>
    </div>
  )
}

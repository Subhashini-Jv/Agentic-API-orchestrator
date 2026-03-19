import { Link } from 'react-router-dom';

const featureCards = [
  {
    title: 'Prompt to Workflow',
    description: 'Convert natural language into a multi-step execution plan backed by intent + planner agents.',
    cta: 'Open Dashboard',
    to: '/dashboard'
  },
  {
    title: 'Live API Registry',
    description: 'Inspect discovered endpoints from weather, routing, and logistics service specs.',
    cta: 'View Registry',
    to: '/registry'
  },
  {
    title: 'Execution Memory',
    description: 'Review previous workflow runs that can be reused when similar prompts reappear.',
    cta: 'See History',
    to: '/history'
  }
] as const;

export function HomePage() {
  return (
    <main className="relative overflow-hidden px-4 py-8 md:px-8 xl:px-12">
      <div className="pointer-events-none absolute inset-0 bg-grid bg-[size:22px_22px] opacity-10" />
      <div className="relative mx-auto flex max-w-[1600px] flex-col gap-8">
        <section className="panel p-6 md:p-8">
          <h1 className="mt-4 max-w-4xl text-3xl font-semibold tracking-tight text-white md:text-5xl">
            Orchestrate APIs with clarity, not chaos.
          </h1>
          <p className="mt-4 max-w-3xl text-base leading-8 text-mist/75 md:text-lg">
            Navigate between dashboard execution, endpoint discovery, and historical memory without cramming everything into one dense screen.
          </p>
        </section>

        <section className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
          {featureCards.map((card) => (
            <article key={card.title} className="panel p-6">
              <p className="text-lg font-semibold text-white">{card.title}</p>
              <p className="mt-3 text-sm leading-7 text-mist/72">{card.description}</p>
              <Link
                to={card.to}
                className="mt-6 inline-flex rounded-full border border-citrus/40 bg-citrus/20 px-4 py-2 text-xs uppercase tracking-[0.24em] text-citrus transition hover:bg-citrus/30"
              >
                {card.cta}
              </Link>
            </article>
          ))}
        </section>
      </div>
    </main>
  );
}

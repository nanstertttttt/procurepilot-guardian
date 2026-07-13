const milestones = ["Supplier intelligence", "Risk controls", "Treasury policy", "USDC settlement"];

export default function Home() {
  return (
    <main className="mx-auto max-w-5xl p-8">
      <p className="text-sm font-semibold text-blue-600">PROCUREPILOT GUARDIAN</p>
      <h1 className="mt-2 text-4xl font-bold">Trust before settlement.</h1>
      <p className="mt-4 max-w-2xl text-slate-600">
        Autonomous procurement that evaluates evidence, enforces deterministic policy, and only then
        authorizes USDC settlement on Arc.
      </p>
      <section className="mt-8 grid gap-4 sm:grid-cols-2">
        {milestones.map((item) => <article className="rounded-xl bg-white p-5 shadow-sm" key={item}>{item}</article>)}
      </section>
      <p className="mt-8 text-sm text-slate-500">Milestone 2 foundation — workflow execution begins in Milestone 3.</p>
    </main>
  );
}

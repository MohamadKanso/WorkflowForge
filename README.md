<p align="center">
  <img src="docs/assets/workflowforge-cover.svg" alt="WorkflowForge" width="860">
</p>

<p align="center">
  <a href="https://mohamadkanso.github.io/WorkflowForge/"><strong>Open the live demo</strong></a>
  ·
  <a href="https://mohamadkanso.github.io/WorkflowForge/progression.html"><strong>Progression</strong></a>
  ·
  <a href="https://mohamadkanso.github.io/WorkflowForge/why.html"><strong>Why this was built</strong></a>
  ·
  <a href="ROADMAP.md">Roadmap</a>
  ·
  <a href="#screenshots">Screenshots</a>
  ·
  <a href="#run-it-locally">Run locally</a>
</p>

# WorkflowForge

Turn operational chaos into structured workflows, automation opportunities and
deployable AI systems.

WorkflowForge helps teams analyse messy business processes, find high-impact
automation opportunities and generate implementation-ready workflow architecture.

## Input

- meeting notes
- SOPs
- process docs
- spreadsheets
- operational transcripts
- plain-text exports from internal tools

## Output

- workflow maps
- bottleneck analysis
- AI opportunity rankings
- implementation plans
- deployable workflow prototype outlines
- production handover notes

## Screenshots

### 1. Analyse messy operational context

![WorkflowForge dashboard](docs/assets/screenshot-dashboard.png)

### 2. Review workflow friction and opportunities

![WorkflowForge opportunity ranking](docs/assets/screenshot-opportunities.png)

### 3. Read the build progression

![WorkflowForge progression page](docs/assets/screenshot-progression.png)

### 4. Understand why it was built

![WorkflowForge why page](docs/assets/screenshot-why.png)

## What It Does

WorkflowForge takes messy operational context and turns it into a clearer system.

For example, a team might paste notes like this:

```text
Finance manually checks invoices every Friday. The approval owner changes
depending on the supplier, so Operations is often waiting for sign-off.
```

WorkflowForge can return:

- the main workflow steps
- where the work slows down
- which teams are involved
- which tasks might be worth automating
- a Mermaid workflow diagram
- a first prototype plan
- production handover notes

The public demo runs in the browser. It does not need an account or an API key.

## Why This Is Useful

Many AI projects jump straight to chatbots.

WorkflowForge takes a more practical route. It starts by asking:

- What is the real work?
- Where does it get stuck?
- What should be automated first?
- What is too risky to automate without review?
- What would a team need before building this properly?

That makes it useful for:

- internal operations teams
- AI enablement projects
- founders and consultants mapping client workflows
- students learning practical AI engineering
- open-source contributors interested in workflow tooling

## How It Works

WorkflowForge currently uses a transparent rule-based engine.

That means the first version is easy to read, test and improve. It looks for
signals such as:

- manual work
- repeated tasks
- approval delays
- scattered knowledge
- unclear ownership
- customer impact

It then ranks opportunities using four simple dimensions:

- impact
- feasibility
- complexity
- operational risk

Future versions can add optional LLM providers, embeddings and persistent memory,
but the project starts with a foundation that anyone can understand.

## Operational Memory Layer

The long-term idea is an operational memory layer.

Instead of treating every upload as a one-off document, WorkflowForge should learn
which workflows, decisions and pain points keep appearing over time.

That turns the project from a simple analyser into an evolving operational graph
for a team or organisation.

## Try The App

Live demo:

[https://mohamadkanso.github.io/WorkflowForge/](https://mohamadkanso.github.io/WorkflowForge/)

Progression page:

[https://mohamadkanso.github.io/WorkflowForge/progression.html](https://mohamadkanso.github.io/WorkflowForge/progression.html)

Why this was built:

[https://mohamadkanso.github.io/WorkflowForge/why.html](https://mohamadkanso.github.io/WorkflowForge/why.html)

## Run It Locally

```bash
git clone https://github.com/MohamadKanso/WorkflowForge
cd WorkflowForge
python3 -m pip install -e ".[dev]"
python3 -m workflowforge analyse examples/operations/account_recovery_process.txt --pretty
```

Run the tests:

```bash
python3 -m pytest
python3 -m ruff check workflowforge tests
```

Open the web demo locally:

```bash
python3 -m http.server 8125 --directory docs
```

Then open:

```text
http://127.0.0.1:8125
```

## Example Output

```json
{
  "summary": "Found 5 workflow steps, 4 bottlenecks and 4 automation opportunities.",
  "opportunities": [
    {
      "title": "Automate repetitive document and spreadsheet checks",
      "impact": 9,
      "feasibility": 8,
      "complexity": 5,
      "risk": 4
    }
  ]
}
```

## Project Status

WorkflowForge is an early open-source project.

The current version is intentionally small and understandable. The goal is to make
the core idea useful before adding heavier infrastructure.

See the [Progression page](https://mohamadkanso.github.io/WorkflowForge/progression.html)
and the [Roadmap](ROADMAP.md) for what has been built and what is next.

## Ethical Position

WorkflowForge should help people make better decisions about automation.

It should not be used to silently automate sensitive business decisions without
human review. The safest use is to analyse workflows, explain the trade-offs and
help teams decide what deserves deeper engineering work.

## Licence

MIT.

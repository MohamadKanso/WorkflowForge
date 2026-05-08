const samples = {
  support: `Support receives urgent account recovery messages from email and Slack.
The agent copies details into a spreadsheet and asks a manager for approval.
The manager checks whether the client has open tickets, then sends the case to security.
Security reviews suspicious login history, but the evidence is split across two dashboards.
The customer waits while the handoff moves between support, security and operations.
The same process repeats every week and nobody has a clear view of where the delay happens.`,
  invoice: `Finance downloads invoices from a vendor portal every Friday.
The team manually matches invoice numbers against a spreadsheet and an email thread.
If a value does not match, someone asks Operations to check delivery notes.
Approvals are delayed because the owner changes depending on the supplier.
Managers want a simple report showing what was paid, what is blocked and why.`,
  research: `A consulting team prepares weekly research reports from meeting notes, PDFs and client emails.
Analysts manually copy findings into slides, then a manager reviews the draft.
The same questions are repeated in every meeting, but the answers are scattered across old documents.
The team wants a safer way to turn raw context into a checked report with human approval.`
};

const frictionRules = [
  ["Manual work", /\b(manual|manually|copy|paste|spreadsheet|csv|typing|download)\b/i, "medium"],
  ["Repeated task", /\b(repeat|repeated|daily|weekly|every week|every month|every friday)\b/i, "medium"],
  ["Approval delay", /\b(waiting|blocked|approval|sign-off|chasing|delay|stuck)\b/i, "high"],
  ["Scattered knowledge", /\b(slack|teams|notion|docs|pdf|meeting|email thread|dashboard)\b/i, "medium"],
  ["Unclear ownership", /\b(who owns|unclear|handoff|passed between|no owner|owner changes)\b/i, "high"],
  ["Customer impact", /\b(client|customer|urgent|sla|deadline|lost|complaint)\b/i, "high"]
];

const roleRules = [
  ["Finance", /\b(finance|invoice|billing|payroll|reconciliation)\b/i],
  ["Support", /\b(support|ticket|request|case|account|customer)\b/i],
  ["Operations", /\b(operations|ops|handoff|queue|process|approval)\b/i],
  ["Security", /\b(security|login|risk|access|audit)\b/i],
  ["Sales", /\b(sales|proposal|lead|client|contract)\b/i],
  ["Research", /\b(research|analyst|report|pdf|findings)\b/i]
];

const input = document.querySelector("#contextInput");
const fileInput = document.querySelector("#fileInput");
const analyseButton = document.querySelector("#analyseButton");

document.querySelectorAll("[data-sample]").forEach((button) => {
  button.addEventListener("click", () => {
    input.value = samples[button.dataset.sample];
    analyse();
  });
});

document.querySelector("#clearButton").addEventListener("click", () => {
  input.value = "";
  analyse();
});

analyseButton.addEventListener("click", analyse);

fileInput.addEventListener("change", async (event) => {
  const [file] = event.target.files;
  if (!file) return;
  input.value = await file.text();
  analyse();
});

input.addEventListener("input", () => {
  window.clearTimeout(input.dataset.timer);
  input.dataset.timer = window.setTimeout(analyse, 250);
});

function analyse() {
  const text = input.value.trim();
  const result = buildAnalysis(text || samples.support);
  render(result);
}

function buildAnalysis(text) {
  const sentences = text.split(/(?<=[.!?])\s+|\n+/).map((part) => part.trim()).filter(Boolean);
  const owners = roleRules.filter(([, rule]) => rule.test(text)).map(([name]) => name);
  if (!owners.length) owners.push("Operations");

  const bottlenecks = [];
  const seen = new Set();
  for (const sentence of sentences) {
    for (const [label, rule, severity] of frictionRules) {
      if (rule.test(sentence) && !seen.has(label)) {
        bottlenecks.push({ label, evidence: sentence, severity });
        seen.add(label);
      }
    }
  }

  const actionRule = /\b(receive|review|check|approve|send|create|update|match|write|prepare|resolve|triage|analyse|collect|download)\b/i;
  let actionSentences = sentences.filter((sentence) => actionRule.test(sentence));
  if (!actionSentences.length) actionSentences = sentences.slice(0, 4);

  const steps = actionSentences.slice(0, 6).map((sentence, index) => ({
    name: sentence.replace(/[^a-zA-Z0-9 ]/g, "").split(" ").slice(0, 7).join(" "),
    owner: owners[index % owners.length],
    friction: bottlenecks.find((item) => item.evidence === sentence)?.label || "None detected"
  }));

  while (steps.length < 3) {
    steps.push({
      name: ["Capture request", "Review and route", "Complete task"][steps.length],
      owner: owners[steps.length % owners.length],
      friction: ["Scattered knowledge", "Unclear ownership", "Manual work"][steps.length]
    });
  }

  const opportunities = rankOpportunities(text, bottlenecks, owners);
  return {
    text,
    owners,
    steps,
    bottlenecks,
    opportunities,
    mermaid: buildMermaid(steps),
    prototype: buildPrototype(opportunities, owners),
    handover: buildHandover(opportunities)
  };
}

function rankOpportunities(text, bottlenecks, owners) {
  const labels = new Set(bottlenecks.map((item) => item.label));
  const opportunities = [];

  if (labels.has("Manual work") || /\b(invoice|spreadsheet|csv|reconciliation)\b/i.test(text)) {
    opportunities.push({
      title: "Automate repetitive document and spreadsheet checks",
      impact: 9,
      feasibility: 8,
      complexity: 5,
      risk: 4,
      rationale: "The process includes manual checks, repeated spreadsheets or copied data.",
      saving: "3-6 hours per week"
    });
  }

  if (labels.has("Approval delay") || labels.has("Unclear ownership")) {
    opportunities.push({
      title: "Create a routing and approval assistant",
      impact: 8,
      feasibility: 7,
      complexity: 5,
      risk: 5,
      rationale: "The workflow slows down when ownership or sign-off is unclear.",
      saving: "Faster handoffs"
    });
  }

  if (labels.has("Scattered knowledge") || /\b(slack|teams|notion|meeting|pdf)\b/i.test(text)) {
    opportunities.push({
      title: "Build an operational memory layer",
      impact: 8,
      feasibility: 6,
      complexity: 6,
      risk: 5,
      rationale: "Important context is spread across messages, meetings and documents.",
      saving: "Less time searching"
    });
  }

  opportunities.push({
    title: `Generate a deployable prototype for ${owners[0].toLowerCase()} operations`,
    impact: 7,
    feasibility: 7,
    complexity: 4,
    risk: 4,
    rationale: "The analysis can become a first API, queue and evaluation harness.",
    saving: "Prototype faster"
  });

  return opportunities.sort((a, b) => score(b) - score(a));
}

function score(item) {
  return item.impact * 2 + item.feasibility - item.complexity - item.risk;
}

function buildMermaid(steps) {
  const lines = ["flowchart LR"];
  steps.forEach((step, index) => {
    lines.push(`S${index + 1}["${step.name.slice(0, 42)}"]`);
    if (index > 0) lines.push(`S${index} --> S${index + 1}`);
  });
  return lines.join("\n");
}

function buildPrototype(opportunities, owners) {
  return {
    name: opportunities[0].title,
    stack: ["FastAPI", "LangGraph-ready orchestration", "Redis queue", "Postgres memory", "Tracing and evals"],
    flow: [
      "Ingest messy context",
      "Extract workflow steps",
      "Rank automation opportunities",
      "Generate implementation plan",
      "Human approval before automation"
    ],
    owner: owners[0]
  };
}

function buildHandover(opportunities) {
  return [
    `Start with a small service for ${opportunities[0].title.toLowerCase()}.`,
    "Store structured workflow memory, not raw confidential text by default.",
    "Track hours saved, handoff time and human approval rate.",
    "Keep a human review step before any production automation runs."
  ];
}

function render(result) {
  setText("#workflowCount", result.steps.length);
  setText("#bottleneckCount", result.bottlenecks.length);
  setText("#opportunityCount", result.opportunities.length);
  setText("#ownerCount", result.owners.length);
  setText("#summary", `Found ${result.steps.length} workflow steps, ${result.bottlenecks.length} bottlenecks and ${result.opportunities.length} ranked opportunities.`);

  const bottleneckList = document.querySelector("#bottlenecks");
  if (bottleneckList) {
    bottleneckList.innerHTML = result.bottlenecks.length
      ? result.bottlenecks.map((item) => `<article class="item"><strong>${item.label} / ${item.severity}</strong><p>${item.evidence}</p></article>`).join("")
      : `<article class="item"><strong>No major bottleneck detected</strong><p>The workflow may need more context before it can be improved safely.</p></article>`;
  }

  document.querySelector("#opportunities").innerHTML = result.opportunities.map((item) => `
    <article class="item">
      <strong>${item.title}</strong>
      <p>${item.rationale}</p>
      ${scoreLine("Impact", item.impact)}
      ${scoreLine("Feasibility", item.feasibility)}
      ${scoreLine("Risk", item.risk)}
    </article>
  `).join("");

  const diagram = document.querySelector("#workflowDiagram");
  diagram.textContent = result.mermaid;
  diagram.removeAttribute("data-processed");
  if (window.mermaid && diagram) window.mermaid.run({ nodes: [diagram] });

  document.querySelector("#prototypeStack").innerHTML = result.prototype.stack.map((item) => `<li>${item}</li>`).join("");
  document.querySelector("#prototypeFlow").innerHTML = result.prototype.flow.map((item) => `<li>${item}</li>`).join("");
  document.querySelector("#handover").innerHTML = result.handover.map((item) => `<article class="item"><p>${item}</p></article>`).join("");
}

function scoreLine(label, value) {
  return `<div class="score-line"><span>${label}</span><div class="bar"><span style="width: ${value * 10}%"></span></div><span>${value}/10</span></div>`;
}

function setText(selector, value) {
  document.querySelector(selector).textContent = value;
}

if (window.mermaid) {
  window.mermaid.initialize({
    startOnLoad: false,
    theme: "dark",
    themeVariables: {
      background: "#06100b",
      primaryColor: "#111111",
      primaryTextColor: "#f1eee7",
      primaryBorderColor: "#ff2a2f",
      lineColor: "#ff2a2f",
      fontFamily: "ui-monospace, SFMono-Regular, Menlo, monospace"
    }
  });
}

input.value = samples.support;
analyse();

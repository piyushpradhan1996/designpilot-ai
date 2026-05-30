import { FormEvent, useEffect, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

type DocumentSummary = {
  id: number;
  title: string;
  source_type: string;
  tags: string[];
  chunk_count: number;
};

type Workflow = {
  id: number;
  title: string;
  target_area: string;
  priority: string;
  status: string;
  created_at: string;
};

type DesignResponse = {
  id: number;
  title: string;
  status: string;
  workflow_steps: Array<{ name: string; status: string; details: string }>;
  retrieved_context: Array<{ chunk_id: string; document_title: string; score: number; text: string; citation: string }>;
  design_plan: {
    summary: string;
    impacted_components: Array<{ component: string; change_type: string; reason: string; confidence: number }>;
    content_updates: string[];
    token_updates: string[];
    implementation_tasks: Array<{ title: string; owner: string; effort: string; details: string }>;
    acceptance_checks: string[];
    risks: string[];
    rollout_plan: string[];
  };
  governance_result: { passed: boolean; warnings: string[]; required_reviews: string[] };
  cost_estimate: { estimated_prompt_tokens: number; estimated_completion_tokens: number; estimated_cost_usd: number };
  eval_summary: { score: number; missing_items: string[] };
  model_metadata: { provider: string; workflow_version: string; used_rag: boolean; retrieved_context_count: number };
};

type EvalRun = {
  total_cases: number;
  average_score: number;
  results: Array<{ name: string; score: number; retrieval_hit: boolean; governance_passed: boolean; missing_items: string[] }>;
};

function App() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [workflows, setWorkflows] = useState<Workflow[]>([]);
  const [title, setTitle] = useState("Improve checkout payment errors");
  const [targetArea, setTargetArea] = useState("checkout");
  const [priority, setPriority] = useState("high");
  const [changeRequest, setChangeRequest] = useState(
    "Update checkout payment error messages and recovery guidance so users know what went wrong and what to do next."
  );
  const [response, setResponse] = useState<DesignResponse | null>(null);
  const [evalRun, setEvalRun] = useState<EvalRun | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadInitialData();
  }, []);

  async function loadInitialData() {
    try {
      setError(null);
      const [docsRes, workflowsRes] = await Promise.all([
        fetch(`${API_BASE}/api/documents`),
        fetch(`${API_BASE}/api/workflows`),
      ]);
      setDocuments(await docsRes.json());
      setWorkflows(await workflowsRes.json());
    } catch {
      setError("Unable to reach the DesignPilot API. Start the FastAPI backend and refresh.");
    } finally {
      setLoading(false);
    }
  }

  async function runWorkflow(event: FormEvent) {
    event.preventDefault();
    const apiResponse = await fetch(`${API_BASE}/api/design-change`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title,
        target_area: targetArea,
        priority,
        user_segment: "design and product users",
        change_request: changeRequest,
      }),
    });
    const body = await apiResponse.json();
    setResponse(body);
    await loadInitialData();
  }

  async function runEvals() {
    const apiResponse = await fetch(`${API_BASE}/api/evals/run`, { method: "POST" });
    setEvalRun(await apiResponse.json());
  }

  async function downloadMarkdown() {
    if (!response?.id) return;
    const apiResponse = await fetch(`${API_BASE}/api/workflows/${response.id}/export.md`);
    const markdown = await apiResponse.text();
    const blob = new Blob([markdown], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `designpilot-workflow-${response.id}.md`;
    link.click();
    URL.revokeObjectURL(url);
  }

  if (loading) {
    return <main className="shell">Loading DesignPilot AI...</main>;
  }

  return (
    <main className="shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Agentic design-system platform</p>
          <h1>DesignPilot AI</h1>
          <p>
            Convert UI/design-system change requests into retrieved context, structured implementation plans,
            governance checks, cost estimates, and eval-ready outputs.
          </p>
        </div>
        <button className="secondary" onClick={runEvals}>Run Evals</button>
      </section>

      {error && <div className="alert">{error}</div>}

      <section className="grid">
        <form className="panel span-5" onSubmit={runWorkflow}>
          <div className="panel-title">
            <h2>Design Change Request</h2>
            <span>workflow v1</span>
          </div>
          <label>
            Title
            <input value={title} onChange={(event) => setTitle(event.target.value)} />
          </label>
          <div className="form-row">
            <label>
              Target area
              <input value={targetArea} onChange={(event) => setTargetArea(event.target.value)} />
            </label>
            <label>
              Priority
              <select value={priority} onChange={(event) => setPriority(event.target.value)}>
                <option value="low">low</option>
                <option value="medium">medium</option>
                <option value="high">high</option>
                <option value="urgent">urgent</option>
              </select>
            </label>
          </div>
          <label>
            Change request
            <textarea value={changeRequest} onChange={(event) => setChangeRequest(event.target.value)} rows={8} />
          </label>
          <button className="primary" type="submit">Run Agent Workflow</button>
        </form>

        <div className="panel span-7">
          <div className="panel-title">
            <h2>Workflow Output</h2>
            {response && <button className="link-button" onClick={downloadMarkdown}>Export Markdown</button>}
          </div>
          {!response && <p className="muted">Run a workflow to see the generated plan.</p>}
          {response && (
            <div className="output">
              <div className="score-card">
                <strong>{response.eval_summary.score}/100</strong>
                <span>eval score</span>
                <span>{response.model_metadata.provider} provider</span>
              </div>
              <h3>{response.design_plan.summary}</h3>
              <div className="steps">
                {response.workflow_steps.map((step) => (
                  <article key={step.name}>
                    <b>{step.name.replace(/_/g, " ")}</b>
                    <span className={`status ${step.status}`}>{step.status}</span>
                    <p>{step.details}</p>
                  </article>
                ))}
              </div>
              <SectionList title="Implementation Tasks" items={response.design_plan.implementation_tasks.map((task) => `${task.title} (${task.owner}, ${task.effort}) - ${task.details}`)} />
              <SectionList title="Acceptance Checks" items={response.design_plan.acceptance_checks} />
              <SectionList title="Risks" items={response.design_plan.risks} />
            </div>
          )}
        </div>
      </section>

      <section className="grid">
        <div className="panel span-4">
          <div className="panel-title">
            <h2>Knowledge Base</h2>
            <span>{documents.length} docs</span>
          </div>
          {documents.map((doc) => (
            <article className="doc-row" key={doc.id}>
              <strong>{doc.title}</strong>
              <span>{doc.source_type} / {doc.chunk_count} chunks</span>
            </article>
          ))}
        </div>

        <div className="panel span-4">
          <div className="panel-title">
            <h2>Governance</h2>
          </div>
          {response ? (
            <>
              <p className={response.governance_result.passed ? "pass" : "warn"}>
                {response.governance_result.passed ? "Passed" : "Review required"}
              </p>
              <SectionList title="Required Reviews" items={response.governance_result.required_reviews} />
              <SectionList title="Warnings" items={response.governance_result.warnings.length ? response.governance_result.warnings : ["No warnings"]} />
            </>
          ) : (
            <p className="muted">Governance checks appear after workflow execution.</p>
          )}
        </div>

        <div className="panel span-4">
          <div className="panel-title">
            <h2>Eval Dashboard</h2>
            {evalRun && <span>{evalRun.average_score}/100 avg</span>}
          </div>
          {!evalRun && <p className="muted">Run evals to validate workflow behavior against sample design-change cases.</p>}
          {evalRun?.results.map((item) => (
            <article className="eval-row" key={item.name}>
              <strong>{item.name}</strong>
              <meter min="0" max="100" value={item.score} />
              <span>{item.score}/100</span>
            </article>
          ))}
        </div>
      </section>

      <section className="grid">
        <div className="panel span-6">
          <div className="panel-title">
            <h2>Retrieved Context</h2>
          </div>
          {response?.retrieved_context.map((context) => (
            <article className="context-row" key={context.chunk_id}>
              <strong>{context.citation}</strong>
              <p>{context.text}</p>
            </article>
          )) ?? <p className="muted">No context retrieved yet.</p>}
        </div>
        <div className="panel span-6">
          <div className="panel-title">
            <h2>Workflow History</h2>
            <span>{workflows.length} runs</span>
          </div>
          {workflows.slice(0, 8).map((workflow) => (
            <article className="history-row" key={workflow.id}>
              <div>
                <strong>{workflow.title}</strong>
                <span>{workflow.target_area} / {workflow.priority}</span>
              </div>
              <span className={`status ${workflow.status}`}>{workflow.status}</span>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}

function SectionList({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="section-list">
      <h4>{title}</h4>
      <ul>
        {items.map((item) => <li key={item}>{item}</li>)}
      </ul>
    </div>
  );
}

export default App;


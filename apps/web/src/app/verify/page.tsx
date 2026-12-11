"use client";

import { api } from "@carbonledger/api-client";
import { AlertTriangle, ShieldCheck } from "lucide-react";
import { useEffect, useState } from "react";

type Parsed = {
  parser: string;
  registry_specific: boolean;
  source_coverage_available: boolean;
  intervals: {
    namespace: string;
    start: string;
    end: string;
    quantity: string;
    original: string;
  }[];
  total_quantity: string;
};
type Audit = {
  verdict: string;
  project: { project_id: string; name: string; registry: string } | null;
  checks: { name: string; status: string; detail?: string }[];
  next_actions: string[];
  reproducibility_hash: string;
};
const fmt = (value: string) =>
  new Intl.NumberFormat("en-US").format(BigInt(value));

export default function Verify() {
  const [registry, setRegistry] = useState("VCS");
  const [projectId, setProjectId] = useState("");
  const [serial, setSerial] = useState("");
  const [namespace, setNamespace] = useState("");
  const [parsed, setParsed] = useState<Parsed | null>(null);
  const [parseError, setParseError] = useState("");
  const [beneficiary, setBeneficiary] = useState("");
  const [quantity, setQuantity] = useState("");
  const [audit, setAudit] = useState<Audit | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    if (!namespace.trim() || !serial.trim()) return;
    const timer = setTimeout(async () => {
      const { data, error: requestError } = await api.POST(
        "/v1/serials/parse",
        { body: { namespace, serial_text: serial } },
      );
      if (cancelled) return;
      if (requestError || !data) {
        setParseError(
          "Use integer values or inclusive start-end ranges, separated by commas or lines.",
        );
        return;
      }
      setParsed(data as Parsed);
    }, 250);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [namespace, serial]);

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setAudit(null);
    try {
      const { data, error: requestError } = await api.POST("/v1/audits", {
        body: {
          registry,
          project_id: projectId,
          serial_text: serial,
          serial_namespace: namespace.trim() || null,
          claimed_beneficiary: beneficiary || null,
          claimed_quantity: quantity ? Number(quantity) : null,
        },
      });
      if (requestError || !data)
        throw new Error(
          "Analytics API unavailable. Start it with `make dev-api`.",
        );
      setAudit(data as Audit);
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Could not complete the evidence review.",
      );
    } finally {
      setBusy(false);
    }
  }

  async function downloadPdf() {
    if (!audit) return;
    const response = await fetch("/api/v1/reports", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(audit),
    });
    if (!response.ok) {
      setError("The PDF dossier could not be generated.");
      return;
    }
    const url = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.href = url;
    link.download = "carbonledger-evidence-dossier.pdf";
    link.click();
    URL.revokeObjectURL(url);
  }
  function downloadJson() {
    if (!audit) return;
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(audit, null, 2)], { type: "application/json" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = "carbonledger-audit.json";
    link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">Registry intelligence / 03</div>
          <h1>Retirement workbench</h1>
          <p>
            Reconcile a certificate against published source evidence.
            <br />A project match alone never verifies a retirement.
          </p>
        </div>
        <span className="badge unknown">BETA · EVIDENCE LIMITED</span>
      </div>
      <div className="columns">
        <section className="panel">
          <div className="panel-head">
            <div>
              <div className="panel-title">Certificate details</div>
              <div className="panel-subtitle">
                Enter values as shown on the source certificate.
              </div>
            </div>
          </div>
          <form onSubmit={submit} className="form-grid">
            <div className="field">
              <label htmlFor="registry">Registry</label>
              <select
                id="registry"
                value={registry}
                onChange={(event) => setRegistry(event.target.value)}
              >
                {["VCS", "ACR", "ART", "CAR", "GOLD", "ISO"].map((value) => (
                  <option key={value}>{value}</option>
                ))}
              </select>
            </div>
            <div className="field">
              <label htmlFor="project">Project ID</label>
              <input
                id="project"
                required
                value={projectId}
                onChange={(event) => setProjectId(event.target.value)}
                placeholder="Registry project identifier"
              />
            </div>
            <div className="field full">
              <label htmlFor="serial">Certificate serial range text</label>
              <textarea
                id="serial"
                required
                value={serial}
                onChange={(event) => {
                  setSerial(event.target.value);
                  setParsed(null);
                  setParseError("");
                }}
                placeholder="For example: 100-199, 250 (original text is preserved)"
              />
              <span className="footnote">
                The preview uses a generic integer grammar only. It does not
                validate registry-specific syntax or compare against published
                retirements.
              </span>
            </div>
            <div className="field full">
              <label htmlFor="namespace">Complete serial namespace</label>
              <input
                id="namespace"
                value={namespace}
                onChange={(event) => {
                  setNamespace(event.target.value);
                  setParsed(null);
                  setParseError("");
                }}
                placeholder="Enter the exact namespace defined by your retirement source"
              />
              <span className="footnote">
                Required for parsing. Include every component that gives these
                serials their identity; CarbonLedger will not infer it.
              </span>
            </div>
            {parseError && (
              <div className="field full" role="alert">
                <span className="badge unknown">Could not parse input</span>
                <span className="footnote">{parseError}</span>
              </div>
            )}
            {parsed && (
              <div className="field full" aria-live="polite">
                <div className="check-row">
                  <strong>Syntax preview</strong>
                  <span>
                    {parsed.intervals.length} interval(s) ·{" "}
                    {fmt(parsed.total_quantity)} unique credit(s)
                  </span>
                </div>
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Original</th>
                        <th>Namespace</th>
                        <th>Start</th>
                        <th>End</th>
                        <th>Quantity</th>
                      </tr>
                    </thead>
                    <tbody>
                      {parsed.intervals.map((interval, index) => (
                        <tr key={`${index}-${interval.original}`}>
                          <td>
                            <code>{interval.original}</code>
                          </td>
                          <td>{interval.namespace}</td>
                          <td>
                            <code>{interval.start}</code>
                          </td>
                          <td>
                            <code>{interval.end}</code>
                          </td>
                          <td>{fmt(interval.quantity)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <span className="footnote">
                  Syntax parsed; registry validity and retirement evidence
                  remain unverified.
                </span>
              </div>
            )}
            <div className="field full">
              <label htmlFor="beneficiary">
                Claimed beneficiary <span className="muted">(optional)</span>
              </label>
              <input
                id="beneficiary"
                value={beneficiary}
                onChange={(event) => setBeneficiary(event.target.value)}
                placeholder="Organization shown on the certificate"
              />
            </div>
            <div className="field">
              <label htmlFor="quantity">
                Claimed quantity <span className="muted">(optional)</span>
              </label>
              <input
                id="quantity"
                min="1"
                type="number"
                value={quantity}
                onChange={(event) => setQuantity(event.target.value)}
                placeholder="Credits"
              />
            </div>
            <div className="field" style={{ alignContent: "end" }}>
              <button disabled={busy} className="button" type="submit">
                <ShieldCheck size={15} />
                {busy ? "Reviewing…" : "Check source evidence"}
              </button>
            </div>
          </form>
          <p className="footnote">
            Input is sent to the local analytics service for this request and is
            not persisted or logged.
          </p>
          {error && (
            <p className="footnote" role="alert">
              {error}
            </p>
          )}
        </section>
        <section className="panel">
          <div className="panel-head">
            <div>
              <div className="panel-title">Source capability</div>
              <div className="panel-subtitle">Berkeley v2026-10 snapshot</div>
            </div>
            <AlertTriangle size={16} color="var(--amber)" />
          </div>
          <div className="check-row">
            <span>Project catalog</span>
            <b className="badge">Available</b>
          </div>
          <div className="check-row">
            <span>Retirement transactions</span>
            <b className="badge unknown">Unavailable</b>
          </div>
          <div className="check-row">
            <span>Serial ranges</span>
            <b className="badge unknown">Unavailable</b>
          </div>
          <div className="check-row">
            <span>Beneficiary records</span>
            <b className="badge unknown">Unavailable</b>
          </div>
          <p className="footnote">
            The parser can inspect explicitly namespaced integer ranges, but
            this source contains no retirement records to reconcile against.
          </p>
        </section>
      </div>
      {audit && (
        <section className="audit-result" aria-live="polite">
          <h2>{audit.verdict}</h2>
          <p>
            {audit.project
              ? `Project found: ${audit.project.name} (${audit.project.project_id}). `
              : "Project not present in this source snapshot. "}
            No retirement-level serial or beneficiary evidence is available in
            Berkeley v2026-10.
          </p>
          <div className="checks">
            {audit.checks.map((check) => (
              <div className="check-row" key={check.name}>
                <span>
                  {check.name}
                  {check.detail && (
                    <small className="muted"> · {check.detail}</small>
                  )}
                </span>
                <b>{check.status}</b>
              </div>
            ))}
          </div>
          <p className="footnote">Next: {audit.next_actions.join(" ")}</p>
          <p className="footnote">
            Reproducibility hash: <code>{audit.reproducibility_hash}</code>
          </p>
          <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
            <button
              className="button secondary"
              type="button"
              onClick={downloadJson}
            >
              Download JSON evidence
            </button>
            <button
              className="button secondary"
              type="button"
              onClick={downloadPdf}
            >
              Download PDF dossier
            </button>
          </div>
        </section>
      )}
    </div>
  );
}

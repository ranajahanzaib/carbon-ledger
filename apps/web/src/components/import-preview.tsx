"use client";

import { api } from "@carbonledger/api-client";
import { useState } from "react";

type ImportKind = "ratings" | "audit-evidence";
type Preview = {
  record_type: string;
  record_count: number;
  content_sha256: string;
  publication_status: string;
  persisted: boolean;
  records: Record<string, unknown>[];
  limitations: string[];
};

const fieldGuide: Record<ImportKind, string[]> = {
  ratings: [
    "registry",
    "project_id",
    "provider",
    "original_rating",
    "rating_scale",
    "rating_scope",
    "rating_date",
    "source_url",
    "source_license",
    "methodology_url?",
    "source_record_id?",
  ],
  "audit-evidence": [
    "registry?",
    "project_id?",
    "source_name",
    "source_url",
    "source_license",
    "publication_date",
    "category",
    "source_classification (research_conclusion | allegation | registry_finding | company_response | other)",
    "original_finding",
    "original_severity?",
    "response_url?",
    "documented_resolution?",
  ],
};

function formatApiError(apiError: unknown): string {
  if (!apiError) return "No preview returned.";
  if (typeof apiError === "string") return apiError;
  if (typeof apiError === "object" && "detail" in apiError) {
    const detail = (apiError as { detail?: unknown }).detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      const messages = detail
        .map((item) => {
          if (item && typeof item === "object" && "msg" in item) {
            const loc = Array.isArray((item as { loc?: unknown }).loc)
              ? (item as { loc: unknown[] }).loc.filter((p) => p !== "body").join(".")
              : "";
            const msg = String((item as { msg: unknown }).msg);
            return loc ? `${loc}: ${msg}` : msg;
          }
          return null;
        })
        .filter((m): m is string => Boolean(m));
      if (messages.length > 0) return messages.join(" · ");
    }
  }
  return JSON.stringify(apiError);
}

export function ImportPreview({ kind }: { kind: ImportKind }) {
  const ratings = kind === "ratings";
  const title = ratings ? "Rating source preview" : "Audit evidence preview";
  const endpoint = ratings
    ? "/v1/ratings/import-preview"
    : "/v1/audit-evidence/import-preview";
  const [json, setJson] = useState("");
  const [preview, setPreview] = useState<Preview | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function validate(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setPreview(null);
    try {
      const body: unknown = JSON.parse(json);
      if (ratings) {
        const { data, error: apiError } = await api.POST(
          "/v1/ratings/import-preview",
          {
            body: body as {
              records: {
                registry: string;
                project_id: string;
                provider: string;
                original_rating: string;
                rating_scale: string;
                rating_scope: string;
                rating_date: string;
                source_url: string;
                source_license: string;
                methodology_url?: string | null;
                source_record_id?: string | null;
              }[];
            },
          },
        );
        if (apiError || !data)
          throw new Error(formatApiError(apiError));
        setPreview(data as Preview);
      } else {
        const { data, error: apiError } = await api.POST(
          "/v1/audit-evidence/import-preview",
          {
            body: body as {
              records: {
                registry?: string | null;
                project_id?: string | null;
                source_name: string;
                source_url: string;
                source_license: string;
                publication_date: string;
                category: string;
                source_classification:
                  | "research_conclusion"
                  | "allegation"
                  | "registry_finding"
                  | "company_response"
                  | "other";
                original_finding: string;
                original_severity?: string | null;
                response_url?: string | null;
                documented_resolution?: string | null;
              }[];
            },
          },
        );
        if (apiError || !data)
          throw new Error(formatApiError(apiError));
        setPreview(data as Preview);
      }
    } catch (cause) {
      setError(
        cause instanceof SyntaxError
          ? "Enter valid JSON with a top-level records array."
          : cause instanceof Error
            ? cause.message
            : "The import preview could not be validated.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">Evidence workspace</div>
          <h1>{title}</h1>
          <p>
            {ratings
              ? "Review user-supplied provider ratings without normalizing provider scales."
              : "Review findings, source classifications, responses, and resolutions with their attribution intact."}
          </p>
        </div>
        <span className="badge unknown">PREVIEW ONLY</span>
      </div>
      <section className="panel">
        <div className="panel-head">
          <div>
            <div className="panel-title">JSON import preview</div>
            <div className="panel-subtitle">
              Required fields are listed below; the server validates but does
              not store these records.
            </div>
          </div>
        </div>
        <div className="footnote" style={{ marginBottom: 14 }}>
          {fieldGuide[kind].join(" · ")}
        </div>
        <form onSubmit={validate} className="form-grid">
          <div className="field full">
            <label htmlFor="records-json">JSON records</label>
            <textarea
              id="records-json"
              required
              value={json}
              onChange={(event) => {
                setJson(event.target.value);
                setPreview(null);
                setError("");
              }}
              placeholder={'{\n  "records": [ ... ]\n}'}
              spellCheck={false}
              autoCapitalize="off"
              autoCorrect="off"
            />
          </div>
          <div>
            <button
              className="button"
              disabled={busy || !json.trim()}
              type="submit"
            >
              {busy ? "Validating…" : "Validate import preview"}
            </button>
          </div>
        </form>
        <p className="footnote">
          Submitting sends this JSON to the local analytics service for
          validation. It is not persisted, independently source-checked, or
          applied to audit verdicts. Do not include information you are not
          authorized to process.
        </p>
        {error && (
          <div className="status-banner" role="alert">
            {error}
          </div>
        )}
      </section>
      {preview && (
        <section className="audit-result" aria-live="polite">
          <h2>{preview.publication_status}</h2>
          <div className="check-row">
            <span>Records validated</span>
            <b>{preview.record_count}</b>
          </div>
          <div className="check-row">
            <span>Content SHA-256</span>
            <code>{preview.content_sha256}</code>
          </div>
          <div className="check-row">
            <span>Stored or activated</span>
            <b>No</b>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  {Object.keys(preview.records[0] ?? {}).map((key) => (
                    <th key={key}>{key.replaceAll("_", " ")}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {preview.records.map((record, index) => (
                  <tr key={index}>
                    {Object.keys(preview.records[0] ?? {}).map((key) => (
                      <td
                        key={key}
                        style={{ whiteSpace: "normal", wordBreak: "break-word", maxWidth: 220 }}
                      >
                        {record[key] == null ? "—" : String(record[key])}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <ul>
            {preview.limitations.map((item) => (
              <li className="footnote" key={item}>
                {item}
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

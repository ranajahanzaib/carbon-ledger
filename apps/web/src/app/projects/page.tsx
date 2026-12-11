"use client";

import { api } from "@carbonledger/api-client";
import { Search } from "lucide-react";
import { useEffect, useState } from "react";

type Project = {
  project_id: string;
  name: string;
  registry: string;
  status: string;
  scope: string;
  type: string;
  country: string;
  developer: string;
  issued: number;
  retired: number;
};
type Result = {
  items: Project[];
  total: number;
  page: number;
  page_size: number;
};
const fmt = (n: number | undefined) =>
  n === undefined
    ? "—"
    : new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 }).format(n);
export default function Projects() {
  const [query, setQuery] = useState("");
  const [registry, setRegistry] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let cancelled = false;
    const timer = setTimeout(async () => {
      setError("");
      const { data, error } = await api.GET("/v1/projects", {
        params: {
          query: {
            page: 1,
            page_size: 50,
            q: query || undefined,
            registry: registry || undefined,
          },
        },
      });
      if (cancelled) return;
      if (error || !data) {
        setError(
          "The analytics service is unavailable. Start the API with `make dev-api` after importing the Berkeley workbook.",
        );
        return;
      }
      setResult(data as Result);
    }, 180);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [query, registry]);
  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">Registry intelligence / 02</div>
          <h1>Project explorer</h1>
          <p>
            Search real project records from the active Berkeley snapshot.
            <br />
            Project-level context only; retirement rows are not included.
          </p>
        </div>
        <span className="tiny-chip">
          {result ? `${fmt(result.total)} projects` : "Loading records"}
        </span>
      </div>
      <section className="panel">
        <div
          style={{
            display: "flex",
            gap: 9,
            marginBottom: 16,
            flexWrap: "wrap",
          }}
        >
          <div style={{ position: "relative", flex: "1 1 270px" }}>
            <Search
              size={14}
              style={{
                position: "absolute",
                left: 11,
                top: 12,
                color: "var(--muted)",
              }}
            />
            <input
              className="projects-search"
              aria-label="Search projects"
              placeholder="Search by project name, ID, or developer"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              style={{
                width: "100%",
                padding: "10px 10px 10px 34px",
                background: "#0c1318",
                border: "1px solid var(--line)",
                borderRadius: 5,
                color: "var(--text)",
              }}
            />
          </div>
          <select
            className="registry-filter"
            aria-label="Filter by registry"
            value={registry}
            onChange={(e) => setRegistry(e.target.value)}
            style={{
              background: "#0c1318",
              border: "1px solid var(--line)",
              borderRadius: 5,
              padding: "10px 12px",
              color: "var(--text)",
            }}
          >
            <option value="">All registries</option>
            {["VCS", "ACR", "ART", "CAR", "GOLD", "ISO"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </div>
        {error && (
          <div className="status-banner" role="status">
            {error}
          </div>
        )}
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Project</th>
                <th>Registry</th>
                <th>Country</th>
                <th>Scope</th>
                <th>Status</th>
                <th>Issued</th>
                <th>Retired</th>
              </tr>
            </thead>
            <tbody>
              {result?.items.map((p) => (
                <tr key={`${p.registry}:${p.project_id}`}>
                  <td style={{ whiteSpace: "normal", minWidth: 220, maxWidth: 320 }}>
                    <span className="project-id">{p.project_id}</span>
                    <br />
                    <span>{p.name}</span>
                    <br />
                    <span className="muted">
                      {p.developer || "Developer not provided"}
                    </span>
                  </td>
                  <td>{p.registry}</td>
                  <td style={{ whiteSpace: "normal", maxWidth: 120 }}>{p.country || "—"}</td>
                  <td style={{ whiteSpace: "normal", maxWidth: 160 }}>{p.scope || "—"}</td>
                  <td>
                    <span className="badge unknown">
                      {p.status || "Unknown"}
                    </span>
                  </td>
                  <td>{fmt(p.issued)}</td>
                  <td>{fmt(p.retired)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {result?.items.length === 0 && (
            <p className="footnote">No projects match the current search.</p>
          )}
        </div>
        <p className="footnote">
          Showing up to 50 results. Annual quantities are source aggregates and
          do not identify individual retirement transactions.
        </p>
      </section>
    </div>
  );
}

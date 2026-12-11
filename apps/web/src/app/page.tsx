import { ArrowUpRight, Database, Info, ShieldAlert } from "lucide-react";
import Link from "next/link";

type Overview = {
  snapshot: string;
  data_as_of: string;
  projects: number;
  credits_issued: number;
  credits_retired: number;
  verra_redd_projects: number;
  transaction_level_retirement_records: number;
  serial_interval_records: number;
  annual: { year: number; issued: number; retired_or_canceled: number }[];
  registries: {
    registry: string;
    projects: number;
    issued: number;
    retired: number;
  }[];
  scopes: {
    scope: string;
    projects: number;
    issued: number;
    retired: number;
  }[];
};
const API = process.env.ANALYTICS_API_URL ?? "http://localhost:8000";
const fmt = (n: number | undefined) =>
  n === undefined
    ? "—"
    : new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 }).format(n);
async function getOverview(): Promise<Overview | null> {
  try {
    const r = await fetch(`${API}/v1/overview`, { cache: "no-store" });
    if (!r.ok) return null;
    return await r.json();
  } catch {
    return null;
  }
}

export default async function Home() {
  const data = await getOverview();
  const max = Math.max(...(data?.registries.map((x) => x.projects) ?? [1]));
  const timeline = (data?.annual ?? []).filter((x) => x.year >= 2015);
  const annualMax = Math.max(
    ...timeline.flatMap((x) => [x.issued, x.retired_or_canceled]),
    1,
  );
  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">Registry intelligence / 01</div>
          <h1>Integrity overview</h1>
          <p>
            Evidence coverage across published registry records.
            <br />
            Snapshot current through October 31, 2026.
          </p>
        </div>
        <Link href="/verify" className="button">
          <ShieldAlert size={15} /> Start verification
        </Link>
      </div>
      <div className="metrics">
        <Metric
          label="Projects indexed"
          value={fmt(data?.projects)}
          note="Across six voluntary registries"
          icon={<Database size={14} />}
        />
        <Metric
          label="Credits issued"
          value={fmt(data?.credits_issued)}
          note="Workbook aggregate · tCO₂e"
          icon={<ArrowUpRight size={14} />}
        />
        <Metric
          label="Credits retired"
          value={fmt(data?.credits_retired)}
          note="Workbook aggregate · tCO₂e"
          icon={<ArrowUpRight size={14} />}
        />
        <Metric
          label="Serial interval coverage"
          value={data ? `${data.serial_interval_records}` : "—"}
          note="Transaction-level serial records"
          icon={<Info size={14} />}
        />
      </div>
      <div className="status-banner">
        <Info size={16} style={{ flexShrink: 0, marginTop: 1 }} />
        <div>
          <b>Retirement verification is currently evidence-limited</b>Berkeley
          v2026-10 contains project-level aggregates, not individual retirement
          transactions, serial ranges, or beneficiary fields. This snapshot can
          establish project presence; it cannot verify a retirement or detect
          serial conflicts.
        </div>
      </div>
      <section className="panel" style={{ marginBottom: 14 }}>
        <div className="panel-head">
          <div>
            <div className="panel-title">Annual credit activity</div>
            <div className="panel-subtitle">
              Issuances by issue year and retirements or cancellations by event
              year · tCO₂e
            </div>
          </div>
          <span className="tiny-chip">2015–2026</span>
        </div>
        <div
          className="trend-bars"
          role="img"
          aria-label="Annual source aggregates for issuance by issue year and retirements or cancellations by event year"
        >
          <div className="trend-grid">
            {timeline.map((row) => (
              <div className="trend-year" key={row.year}>
                <div className="trend-pair">
                  <span
                    className="trend-bar issued"
                    title={`${row.year} issued ${fmt(row.issued)}`}
                    style={{
                      height: `${Math.max(2, (row.issued / annualMax) * 100)}%`,
                    }}
                  />
                  <span
                    className="trend-bar retired"
                    title={`${row.year} retired or canceled ${fmt(row.retired_or_canceled)}`}
                    style={{
                      height: `${Math.max(2, (row.retired_or_canceled / annualMax) * 100)}%`,
                    }}
                  />
                </div>
                <span className="trend-label">{row.year}</span>
              </div>
            ))}
          </div>
        </div>
        <div className="legend">
          <span>Issuances</span>
          <span className="retired-legend">Retired or cancelled</span>
        </div>
        <p className="footnote">
          The Berkeley workbook reports these series in different year
          dimensions; registry aggregation methods vary. Retired/cancelled
          totals are not individual retirement transactions.
        </p>
      </section>
      <div className="columns">
        <section className="panel">
          <div className="panel-head">
            <div>
              <div className="panel-title">Project coverage by registry</div>
              <div className="panel-subtitle">
                Distinct project IDs in the active snapshot
              </div>
            </div>
            <span className="tiny-chip">6 registries</span>
          </div>
          <div className="registry-list">
            {(data?.registries ?? []).map((row) => (
              <div className="registry-row" key={row.registry}>
                <span className="registry-code">{row.registry}</span>
                <div
                  className="progress-track"
                  aria-label={`${row.registry}: ${fmt(row.projects)} projects`}
                >
                  <div
                    className="progress-fill"
                    style={{
                      width: `${Math.max(1, (row.projects / max) * 100)}%`,
                    }}
                  />
                </div>
                <span className="registry-count">{fmt(row.projects)}</span>
              </div>
            ))}
          </div>
          <div className="legend">
            <span>Project records</span>
          </div>
        </section>
        <section className="panel">
          <div className="panel-head">
            <div>
              <div className="panel-title">Evidence coverage</div>
              <div className="panel-subtitle">
                Capabilities in this source release
              </div>
            </div>
            <span className="tiny-chip">v2026-10</span>
          </div>
          <div className="coverage-grid">
            <Coverage
              label="Projects"
              value={fmt(data?.projects)}
              status="Available"
            />
            <Coverage
              label="Serial records"
              value="0"
              status="Unavailable"
              unknown
            />
            <Coverage
              label="Retirement beneficiaries"
              value="0"
              status="Unavailable"
              unknown
            />
            <Coverage
              label="Independent ratings"
              value="0"
              status="Not imported"
              unknown
            />
          </div>
          <p className="footnote">
            Missing records remain unknown; project owners are not substituted
            for retirement beneficiaries.
          </p>
        </section>
      </div>
      <div className="columns">
        <section className="panel">
          <div className="panel-head">
            <div>
              <div className="panel-title">Largest project categories</div>
              <div className="panel-subtitle">
                Project count by Berkeley scope taxonomy
              </div>
            </div>
            <Link className="tiny-chip" href="/projects">
              Explore projects ↗
            </Link>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Scope</th>
                  <th>Projects</th>
                  <th>Credits issued</th>
                  <th>Credits retired</th>
                </tr>
              </thead>
              <tbody>
                {(data?.scopes ?? []).map((s) => (
                  <tr key={s.scope}>
                    <td>{s.scope}</td>
                    <td>{fmt(s.projects)}</td>
                    <td>{fmt(s.issued)}</td>
                    <td>{fmt(s.retired)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
        <section className="panel">
          <div className="panel-head">
            <div>
              <div className="panel-title">Snapshot provenance</div>
              <div className="panel-subtitle">
                Immutable source and release details
              </div>
            </div>
            <span className="badge">ACTIVE</span>
          </div>
          <div className="checks">
            <div className="check-row">
              <span>Source</span>
              <b>Berkeley VROD</b>
            </div>
            <div className="check-row">
              <span>Release</span>
              <b>v2026-10</b>
            </div>
            <div className="check-row">
              <span>Data through</span>
              <b>31 Oct 2026</b>
            </div>
            <div className="check-row">
              <span>Licence</span>
              <b>CC BY 4.0</b>
            </div>
            <div className="check-row">
              <span>Attributed rows</span>
              <b>{fmt(data?.projects)} projects</b>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
function Metric({
  label,
  value,
  note,
  icon,
}: {
  label: string;
  value: string;
  note: string;
  icon: React.ReactNode;
}) {
  return (
    <section className="metric">
      <div className="metric-label">
        {label}
        <span style={{ color: "var(--muted)" }}>{icon}</span>
      </div>
      <div className="metric-value">{value}</div>
      <div className="metric-note">{note}</div>
    </section>
  );
}
function Coverage({
  label,
  value,
  status,
  unknown = false,
}: {
  label: string;
  value: string;
  status: string;
  unknown?: boolean;
}) {
  return (
    <div className="coverage-cell">
      <small>{label}</small>
      <strong>{value}</strong>
      <span className={`badge ${unknown ? "unknown" : ""}`}>{status}</span>
    </div>
  );
}

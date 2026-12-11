import { ExternalLink } from "lucide-react";
import Link from "next/link";

export default function DataSources() {
  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">Transparency / 04</div>
          <h1>Data sources</h1>
          <p>
            Source provenance and the coverage limits that shape every result.
          </p>
        </div>
        <span className="badge">BERKELEY V2026-10</span>
      </div>
      <section className="panel">
        <div className="panel-head">
          <div>
            <div className="panel-title">
              Voluntary Registry Offsets Database
            </div>
            <div className="panel-subtitle">
              Berkeley Carbon Trading Project · University of California,
              Berkeley
            </div>
          </div>
          <a
            className="tiny-chip"
            href="https://gspp.berkeley.edu/berkeley-carbon-trading-project/offsets-database"
            target="_blank"
            rel="noreferrer"
          >
            Source page <ExternalLink size={11} />
          </a>
        </div>
        <div className="checks">
          <div className="check-row">
            <span>Source release</span>
            <b>v2026-10</b>
          </div>
          <div className="check-row">
            <span>Data through</span>
            <b>October 31, 2026</b>
          </div>
          <div className="check-row">
            <span>Project records</span>
            <b>12,015 unique registry IDs</b>
          </div>
          <div className="check-row">
            <span>Registries</span>
            <b>ACR · ART · CAR · GOLD · ISO · VCS</b>
          </div>
          <div className="check-row">
            <span>Workbook licence</span>
            <b>
              <a
                href="https://creativecommons.org/licenses/by/4.0/"
                target="_blank"
                rel="noreferrer"
              >
                CC BY 4.0
              </a>
            </b>
          </div>
          <div className="check-row">
            <span>Workbook SHA-256</span>
            <code>abf766875418ac9d…d66bb8cf</code>
          </div>
        </div>
        <p className="footnote">
          Pamela Quartson, Barbara K Haya, Tyler Bernard, Aline Abayo, Xinyun
          Rong, Ivy S So, Micah Elias. (2026).{" "}
          <i>Voluntary Registry Offsets Database v2026-10</i>, Berkeley Carbon
          Trading Project, University of California, Berkeley.
        </p>
      </section>
      <div className="columns" style={{ marginTop: 14 }}>
        <section className="panel">
          <div className="panel-title">What this source can establish</div>
          <ul className="footnote">
            <li>
              Registry-qualified project identifiers and source project
              attributes.
            </li>
            <li>
              Annual project-level issuance, retirement, and remaining credit
              totals.
            </li>
            <li>
              Berkeley taxonomy, country, project status, and linked project
              documents where provided.
            </li>
          </ul>
        </section>
        <section className="panel">
          <div className="panel-title">What this source does not contain</div>
          <ul className="footnote">
            <li>
              Individual retirement transaction identifiers or full serial
              ranges.
            </li>
            <li>Retirement beneficiary names or disclosure statuses.</li>
            <li>Independent provider ratings or structured audit findings.</li>
            <li>Project latitude and longitude coordinates.</li>
          </ul>
        </section>
      </div>
      <p className="footnote">
        See <Link href="/methodology">methodology</Link> and{" "}
        <a href="/docs/data-capabilities.md">the detailed capability report</a>.
        Linked registry materials may have separate access restrictions and
        licences.
      </p>
    </div>
  );
}

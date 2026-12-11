export default function Methodology() {
  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">Transparency / 05</div>
          <h1>Verification methodology</h1>
          <p>
            Deterministic checks, source attribution, and unknowns that remain
            unknown.
          </p>
        </div>
      </div>
      <div className="columns">
        <section className="panel">
          <div className="panel-title">Evidence before verdict</div>
          <p className="footnote">
            Every finding must point to a source record in a named snapshot.
            Berkeley v2026-10 is a project and aggregate dataset. It cannot show
            a certificate’s individual serial numbers, transaction record, or
            retirement beneficiary. In this configuration, the existence of a
            project is contextual evidence only; it cannot support a retirement
            verification verdict.
          </p>
          <div className="check-row">
            <span>Project existence</span>
            <b className="badge">Can be checked</b>
          </div>
          <div className="check-row">
            <span>Serial coverage or conflict</span>
            <b className="badge unknown">Unknown</b>
          </div>
          <div className="check-row">
            <span>Beneficiary match</span>
            <b className="badge unknown">Unknown</b>
          </div>
        </section>
        <section className="panel">
          <div className="panel-title">Inclusive interval arithmetic</div>
          <pre
            style={{
              overflowX: "auto",
              color: "#c6d4d0",
              fontSize: 11,
              lineHeight: 1.8,
            }}
          >
            overlap_start = max(a.start, b.start){"\n"}overlap_end = min(a.end,
            b.end){"\n"}overlap_count = max(0, overlap_end - overlap_start + 1)
          </pre>
          <p className="footnote">
            Comparisons require an identical complete namespace. Distinct
            namespaces are incomparable. Values remain arbitrary-precision
            integers within the Python engine and strings at JSON/JavaScript
            boundaries.
          </p>
        </section>
      </div>
      <section className="panel">
        <div className="panel-title">Verdict definitions</div>
        <div className="check-row">
          <span>VERIFIED AGAINST SNAPSHOT</span>
          <b>Mandatory source-supported checks pass.</b>
        </div>
        <div className="check-row">
          <span>REVIEW REQUIRED</span>
          <b>Evidence exists with unresolved non-blocking concerns.</b>
        </div>
        <div className="check-row">
          <span>CONFLICT DETECTED</span>
          <b>Distinct published records materially contradict.</b>
        </div>
        <div className="check-row">
          <span>INSUFFICIENT EVIDENCE</span>
          <b>Required records are absent or unsupported.</b>
        </div>
        <p className="footnote">
          Retirement reconciliation does not prove additionality, environmental
          quality, ownership, permanence, or legal/regulatory entitlement to
          make a climate claim.
        </p>
      </section>
    </div>
  );
}

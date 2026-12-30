(function () {
  "use strict";

  var app = document.getElementById("app");

  if (typeof DATA === "undefined") {
    app.innerHTML =
      '<div class="error"><h2>No data loaded</h2>' +
      "<p>Run the pipeline to generate <code>js/data.js</code>.</p></div>";
    return;
  }

  // ── Helpers ──

  function esc(s) {
    if (!s) return "";
    var d = document.createElement("div");
    d.textContent = s;
    return d.innerHTML;
  }

  function sourceRefHtml(refs) {
    if (!refs || !refs.length) return "";
    return refs
      .map(function (r) {
        var parts = ["p.\u00a0" + esc(r.printed_page || String(r.pdf_page_index))];
        if (r.section) parts.push(esc(r.section));
        if (r.table) parts.push(esc(r.table));
        if (r.figure) parts.push(esc(r.figure));
        var html = '<span class="source-ref">[' + parts.join(", ") + "]";
        if (r.quote) html += ' <span class="quote">"' + esc(r.quote) + '"</span>';
        return html + "</span>";
      })
      .join(" ");
  }

  function attrBadge(a) {
    var labels = {
      extracted: "Extracted",
      author_conclusion: "Author conclusion",
      expert_annotation: "Expert (Hi-K)",
      our_comparison: "Our comparison",
    };
    return '<span class="attr-badge attr-' + a + '">' + (labels[a] || a) + "</span>";
  }

  function contextItem(label, value) {
    if (!value) return "";
    return (
      '<div class="context-item"><div class="context-label">' +
      esc(label) +
      "</div>" +
      esc(value) +
      "</div>"
    );
  }

  // ── Router ──

  function navigate() {
    var hash = location.hash.slice(1) || "overview";
    var parts = hash.split("/");
    var view = parts[0];
    var param = parts[1] || null;

    app.innerHTML = "";

    switch (view) {
      case "studies":
        param ? renderStudyDetail(param) : renderStudyList();
        break;
      case "comparison":
        renderComparison();
        break;
      case "about":
        renderAbout();
        break;
      default:
        view = "overview";
        renderOverview();
    }

    document.querySelectorAll("nav a").forEach(function (a) {
      a.classList.toggle("active", a.getAttribute("href") === "#" + view);
    });

    window.scrollTo(0, 0);
  }

  window.addEventListener("hashchange", navigate);

  // ── Overview ──

  function renderOverview() {
    var hyp = DATA.hypotheses[0];

    var subHyps = hyp.sub_hypotheses
      .map(function (sh) {
        return (
          '<div class="sub-hyp"><span class="code">' +
          esc(sh.code) +
          "</span><span>" +
          esc(sh.description) +
          "</span></div>"
        );
      })
      .join("");

    var predictions = hyp.predictions
      .map(function (p) {
        return "<li>" + esc(p) + "</li>";
      })
      .join("");

    var cards = DATA.studies
      .map(function (s) {
        var verdicts = s.hoce_analyses
          .map(function (h) {
            return (
              '<span class="verdict verdict-' + h.verdict + '">' +
              h.hypothesis_id + ": " + h.verdict.toUpperCase() +
              "</span> "
            );
          })
          .join("");

        var speciesList = s.species
          .map(function (sp) {
            return "<em>" + esc(sp.scientific_name) + "</em>";
          })
          .join(", ");

        return (
          '<a href="#studies/' + s.id + '" class="study-card" style="border-left-color:' + s.color + '">' +
          '<div class="study-citation">' + esc(s.authors) + " (" + s.year + ")</div>" +
          '<div class="study-title-text">' + esc(s.title) + "</div>" +
          (speciesList ? '<div style="font-size:0.85rem;margin-bottom:0.5rem">' + speciesList + "</div>" : "") +
          '<div>' + verdicts + "</div>" +
          "</a>"
        );
      })
      .join("");

    app.innerHTML =
      '<section class="hero">' +
      "<h2>" + esc(hyp.name) + " (" + esc(hyp.abbreviation) + ")</h2>" +
      '<p class="definition">' + esc(hyp.definition) + "</p>" +
      '<p style="font-size:0.85rem;color:var(--muted)">Source: <a href="' +
      esc(hyp.source_url) + '" target="_blank">' + esc(hyp.source_name) + "</a></p>" +
      "</section>" +
      "<section><h3>Sub-hypotheses</h3>" + subHyps + "</section>" +
      "<section><h3>Predictions</h3><ul>" + predictions + "</ul></section>" +
      '<section><h3>Studies</h3><div class="study-cards">' + cards + "</div></section>";
  }

  // ── Study List ──

  function renderStudyList() {
    var cards = DATA.studies
      .map(function (s) {
        var verdicts = s.hoce_analyses
          .map(function (h) {
            return '<span class="verdict verdict-' + h.verdict + '">' + h.verdict + "</span> ";
          })
          .join("");
        return (
          '<a href="#studies/' + s.id + '" class="study-card" style="border-left-color:' + s.color + '">' +
          '<div class="study-citation">' + esc(s.authors) + " (" + s.year + ")</div>" +
          '<div class="study-title-text">' + esc(s.title) + "</div>" +
          "<div>" + verdicts + "</div></a>"
        );
      })
      .join("");

    app.innerHTML =
      "<section><h2>Studies</h2>" +
      '<div class="study-cards">' + cards + "</div></section>";
  }

  // ── Study Detail ──

  function renderStudyDetail(id) {
    var study = DATA.studies.find(function (s) { return s.id === id; });
    if (!study) {
      app.innerHTML = '<div class="error">Study not found.</div>';
      return;
    }

    var speciesHtml = study.species
      .map(function (sp) {
        return "<em>" + esc(sp.scientific_name) + "</em>" +
          (sp.common_name ? " (" + esc(sp.common_name) + ")" : "") +
          " — " + esc(sp.role);
      })
      .join("<br>");

    var hoceHtml = study.hoce_analyses
      .map(function (hoce, i) {
        return renderHoce(hoce, i);
      })
      .join("");

    var hikHtml = "";
    if (study.hik_annotations && study.hik_annotations.length) {
      var bySubHyp = {};
      study.hik_annotations.forEach(function (a) {
        if (!bySubHyp[a.sub_hypothesis]) bySubHyp[a.sub_hypothesis] = {};
        bySubHyp[a.sub_hypothesis][a.annotation_source] = a.verdict;
      });
      var hasDisagreement = Object.keys(bySubHyp).some(function (sh) {
        var v = bySubHyp[sh];
        return v.expert && v.our_classification && v.expert !== v.our_classification;
      });

      hikHtml =
        "<section><h3>Hi-K Annotations</h3>" +
        (hasDisagreement
          ? '<p style="font-size:0.85rem;color:var(--muted);margin-bottom:0.75rem">' +
            "Expert and pipeline assessments are independent interpretations of the study evidence; differences are shown for comparison." +
            "</p>"
          : "") +
        study.hik_annotations
          .map(function (a) {
            return (
              '<div class="hik-card">' +
              '<span class="code">' + esc(a.sub_hypothesis) + "</span> " +
              '<span class="verdict verdict-' +
                ({supported: "supports", refuted: "contradicts", questioned: "mixed", undecided: "neutral"}[a.verdict.toLowerCase()] || "neutral") +
              '">' + esc(a.verdict) + "</span>" +
              "<div style='font-size:0.85rem;margin-top:0.25rem'>" +
              esc(a.comparison) + " · " + esc(a.indicator) + " · " + esc(a.enemy_type) +
              "</div>" +
              '<div style="font-size:0.8rem;color:var(--muted)">Source: ' +
              esc(a.annotation_source) +
              (a.workbook_row ? " (row " + a.workbook_row + ")" : "") +
              "</div></div>"
            );
          })
          .join("") +
        "</section>";
    }

    app.innerHTML =
      '<a href="#studies" class="back">&larr; All studies</a>' +
      '<div class="study-header" style="border-left-color:' + study.color + '">' +
      "<h2>" + esc(study.authors) + " (" + study.year + ")</h2>" +
      '<p class="study-title-full">' + esc(study.title) + "</p>" +
      '<p class="study-journal">' +
        esc(study.journal || "") + " " + esc(study.volume || "") +
        (study.pages ? ", " + esc(study.pages) : "") + "</p>" +
      (study.doi ? '<p class="study-doi">DOI: <a href="https://doi.org/' + encodeURIComponent(study.doi) + '" target="_blank" rel="noopener">' + esc(study.doi) + "</a></p>" : "") +
      "</div>" +
      '<section><h3>Study Context</h3><div class="context-grid">' +
      (speciesHtml ? '<div class="context-item" style="grid-column:1/-1"><div class="context-label">Species</div>' + speciesHtml + "</div>" : "") +
      contextItem("Native range", study.native_range) +
      contextItem("Invaded range", study.invaded_range) +
      contextItem("Ecosystem", study.ecosystem) +
      contextItem("Study design", study.study_design) +
      contextItem("Sample size", study.sample_size) +
      contextItem("Invasion timeline", study.invasion_timeline) +
      "</div>" +
      (study.limitations && study.limitations.length
        ? '<div style="margin-top:0.75rem"><div class="context-label">Limitations</div><ul style="margin:0.25rem 0">' +
          study.limitations.map(function (l) { return "<li>" + esc(l) + "</li>"; }).join("") +
          "</ul></div>"
        : "") +
      "</section>" +
      hoceHtml +
      hikHtml;
  }

  function renderHoce(hoce, idx) {
    var title = "HOCE Analysis" + (idx > 0 ? " " + (idx + 1) : "");

    function hoceSection(letter, label, cssClass, comp) {
      return (
        '<details class="hoce-section">' +
        "<summary>" +
        '<span class="hoce-label ' + cssClass + '">' + letter + "</span> " + label +
        "</summary>" +
        '<div class="hoce-content">' +
        "<p><strong>" + esc(comp.summary) + "</strong></p>" +
        "<p>" + esc(comp.detail) + "</p>" +
        sourceRefHtml(comp.source_refs) +
        "</div></details>"
      );
    }

    var variablesHtml = hoce.variables && hoce.variables.length
      ? '<div style="margin:0.5rem 0">' +
        hoce.variables
          .map(function (v) {
            return '<div class="variable"><span class="variable-name">' + esc(v.name) + "</span>: " + esc(v.description) + " " + sourceRefHtml(v.source_refs) + "</div>";
          })
          .join("") +
        "</div>"
      : "";

    var findingsHtml = hoce.findings && hoce.findings.length
      ? "<h4>Findings</h4>" +
        hoce.findings
          .map(function (f) {
            return (
              '<div class="finding">' +
              attrBadge(f.attribution) +
              '<p class="finding-statement">' + esc(f.statement) + "</p>" +
              sourceRefHtml(f.source_refs) +
              "</div>"
            );
          })
          .join("")
      : "";

    var conclusionsHtml = hoce.author_conclusions && hoce.author_conclusions.length
      ? "<h4>Author Conclusions</h4>" +
        hoce.author_conclusions
          .map(function (c) {
            return (
              '<div class="finding">' +
              attrBadge(c.attribution) +
              '<p class="finding-statement">' + esc(c.statement) + "</p>" +
              sourceRefHtml(c.source_refs) +
              "</div>"
            );
          })
          .join("")
      : "";

    return (
      "<section>" +
      "<h3>" + title +
      ' <span class="verdict verdict-' + hoce.verdict + '">' + esc(hoce.verdict) + "</span>" +
      ' <span style="font-size:0.8rem;color:var(--muted);font-weight:normal">' + esc(hoce.indicator_type) + "</span>" +
      "</h3>" +
      (hoce.verdict_rationale ? '<p style="font-size:0.9rem;color:var(--muted)">' + esc(hoce.verdict_rationale) + "</p>" : "") +
      hoceSection("H", "Hypothesis", "hoce-label-h", hoce.hypothesis) +
      hoceSection("O", "Operationalization", "hoce-label-o", hoce.operationalization) +
      variablesHtml +
      '<p style="font-size:0.9rem"><strong>Methods:</strong> ' + esc(hoce.methods) + "</p>" +
      hoceSection("C", "Context", "hoce-label-c", hoce.context) +
      hoceSection("E", "Evidence", "hoce-label-e", hoce.evidence) +
      findingsHtml +
      conclusionsHtml +
      "</section>"
    );
  }

  // ── Comparison ──

  function renderComparison() {
    if (!DATA.comparisons || !DATA.comparisons.length) {
      app.innerHTML =
        '<section><h2>Cross-Study Comparison</h2>' +
        '<div class="empty">No comparisons generated yet. Run the pipeline.</div></section>';
      return;
    }

    var studyIds = [];
    DATA.comparisons.forEach(function (c) {
      c.per_study.forEach(function (ps) {
        if (studyIds.indexOf(ps.study_id) === -1) studyIds.push(ps.study_id);
      });
    });

    var studies = studyIds.map(function (id) {
      return DATA.studies.find(function (s) { return s.id === id; });
    }).filter(Boolean);

    var headerCells = studies
      .map(function (s) {
        return '<th style="border-top:3px solid ' + s.color + '">' +
          esc(s.authors.split(",")[0]) + " (" + s.year + ")</th>";
      })
      .join("");

    var rows = DATA.comparisons
      .map(function (c) {
        var cells = studies
          .map(function (s) {
            var sv = c.per_study.find(function (ps) { return ps.study_id === s.id; });
            if (!sv) return "<td>—</td>";
            var statusNote = sv.status !== "applicable"
              ? ' <span style="font-size:0.75rem;color:var(--muted)">(' + sv.status.replace(/_/g, " ") + ")</span>"
              : "";
            return "<td>" + esc(sv.value) + statusNote + "</td>";
          })
          .join("");

        var compRefsHtml = sourceRefHtml(c.source_refs);

        return (
          "<tr><td><div class='dim-name'>" + esc(c.dimension) + "</div>" +
          '<span class="type-badge type-' + c.type + '">' + esc(c.type) + "</span></td>" +
          cells + "</tr>" +
          (c.explanation || compRefsHtml
            ? "<tr><td colspan='" + (studies.length + 1) +
              "'><div class='explanation'>" + esc(c.explanation) +
              (compRefsHtml ? " " + compRefsHtml : "") +
              "</div></td></tr>"
            : "")
        );
      })
      .join("");

    app.innerHTML =
      "<section><h2>Cross-Study Comparison</h2>" +
      "<p>How the three studies differ in their approach to testing the ERH.</p>" +
      '<p style="font-size:0.8rem;color:var(--muted)">Automatically derived from extracted study data; not independently verified.</p>' +
      '<div class="comparison-wrapper"><table class="comparison-table">' +
      "<thead><tr><th>Dimension</th>" + headerCells + "</tr></thead>" +
      "<tbody>" + rows + "</tbody></table></div></section>";
  }

  // ── About ──

  function renderAbout() {
    var attrLegend =
      '<div class="attr-legend">' +
      '<div class="attr-legend-item">' + attrBadge("extracted") + " From the publication</div>" +
      '<div class="attr-legend-item">' + attrBadge("author_conclusion") + " Authors' own interpretation</div>" +
      '<div class="attr-legend-item">' + attrBadge("expert_annotation") + " Hi-K expert workbook</div>" +
      '<div class="attr-legend-item">' + attrBadge("our_comparison") + " Our cross-study analysis</div>" +
      "</div>";

    app.innerHTML =
      '<section class="about-section"><h2>About EcoAIRE</h2>' +
      "<p>EcoAIRE is an interactive application for exploring how the " +
      "<strong>Enemy Release Hypothesis</strong> (ERH) is interpreted, " +
      "operationalized, and empirically investigated across freshwater ecology publications.</p>" +
      "<p>It was developed as a screening task for TIB (Ref. 44/2026).</p></section>" +

      '<section class="about-section"><h3>HOCE Framework</h3>' +
      "<p>Each study is analyzed using the HOCE framework:</p><ul>" +
      "<li><strong>H — Hypothesis:</strong> How the study frames and interprets the ERH</li>" +
      "<li><strong>O — Operationalization:</strong> How the study tests the hypothesis (variables, design)</li>" +
      "<li><strong>C — Context:</strong> Study system, species, locations, timescales</li>" +
      "<li><strong>E — Evidence:</strong> Key findings and their relation to the hypothesis</li>" +
      "</ul></section>" +

      '<section class="about-section"><h3>Attribution Layers</h3>' +
      "<p>Every statement is classified by source:</p>" + attrLegend + "</section>" +

      '<section class="about-section"><h3>Data Sources</h3><ul>' +
      "<li>Three freshwater ecology publications testing the ERH</li>" +
      '<li><a href="' + esc(DATA.hypotheses[0].source_url) + '" target="_blank">' +
      esc(DATA.hypotheses[0].source_name) + "</a> — hypothesis network and sub-hypothesis classification</li>" +
      "<li>Structured extraction via HOCE framework</li>" +
      "</ul></section>" +

      '<section class="about-section"><h3>Methodology</h3>' +
      "<p>Text was extracted from PDFs using PyMuPDF, with Claude vision as fallback for scanned pages. " +
      "HOCE analysis was performed using the Claude API for structured interpretation of pre-extracted sections. " +
      "Output is automatically validated against a Pydantic schema. " +
      "Cross-study comparisons are derived from the structured data by code, not manually verified.</p></section>" +

      '<section class="about-section"><h3>Comparison Dimensions</h3><ul>' +
      '<li><span class="type-badge type-meaning">meaning</span> Different interpretation of what the hypothesis predicts</li>' +
      '<li><span class="type-badge type-scope">scope</span> Different breadth of comparisons tested</li>' +
      '<li><span class="type-badge type-measurement">measurement</span> Same concept measured differently</li>' +
      '<li><span class="type-badge type-methodological">methodological</span> Different data collection approaches</li>' +
      "</ul></section>";
  }

  // ── Start ──
  navigate();
})();

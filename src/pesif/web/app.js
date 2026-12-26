(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const scenarioFields = [
    "name", "start_year", "years", "initial_co2_ppm", "preindustrial_co2_ppm",
    "initial_temperature_anomaly_c", "annual_emissions_gtco2",
    "annual_emissions_growth_rate", "sink_fraction_of_excess_co2",
    "equilibrium_climate_sensitivity_c", "temperature_adjustment_fraction",
    "co2_per_ppm_gtco2"
  ];

  let metadata = null;
  let currentScenario = null;
  let lastSimulation = null;
  let toastTimer = null;

  function showToast(message, isError = false) {
    const toast = $("#toast");
    toast.textContent = message;
    toast.classList.toggle("is-error", isError);
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 3400);
  }

  function setConnection(ready, message) {
    const state = $(".connection-state");
    state.classList.toggle("is-offline", !ready);
    $("#connection-label").textContent = message;
    $("#app-status").textContent = ready ? "Online · local" : "Unavailable";
    $("#app-status").style.color = ready ? "var(--accent)" : "var(--danger)";
  }

  async function request(path, payload) {
    const response = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    let body;
    try {
      body = await response.json();
    } catch {
      throw new Error("The local application returned an unreadable response.");
    }
    if (!response.ok) throw new Error(body?.error?.message || `Request failed (${response.status}).`);
    return body;
  }

  async function getJson(path) {
    const response = await fetch(path, { headers: { Accept: "application/json" } });
    if (!response.ok) throw new Error(`Local service returned ${response.status}.`);
    return response.json();
  }

  function switchView(name) {
    $$(".view").forEach((view) => view.classList.toggle("is-visible", view.id === `view-${name}`));
    $$(".nav-link").forEach((button) => {
      const active = button.dataset.nav === name;
      button.classList.toggle("is-active", active);
      if (active) button.setAttribute("aria-current", "page");
      else button.removeAttribute("aria-current");
    });
    const labels = {
      overview: "Overview", simulate: "Simulation", ensemble: "Ensemble lab",
      sensitivity: "Sensitivity", compare: "Compare"
    };
    $("#page-label").textContent = labels[name] || "Overview";
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function numberValue(form, name, integer = false) {
    const raw = form.elements.namedItem(name).value.trim();
    if (!raw) throw new Error(`Enter a value for ${name.replaceAll("_", " ")}.`);
    const parsed = Number(raw);
    if (!Number.isFinite(parsed)) throw new Error(`${name.replaceAll("_", " ")} must be finite.`);
    return integer ? Math.trunc(parsed) : parsed;
  }

  function readScenario() {
    const form = $("#scenario-form");
    const result = {
      name: form.elements.namedItem("name").value.trim(),
      start_year: numberValue(form, "start_year", true),
      years: numberValue(form, "years", true),
      initial_co2_ppm: numberValue(form, "initial_co2_ppm"),
      preindustrial_co2_ppm: numberValue(form, "preindustrial_co2_ppm"),
      initial_temperature_anomaly_c: numberValue(form, "initial_temperature_anomaly_c"),
      annual_emissions_gtco2: numberValue(form, "annual_emissions_gtco2"),
      annual_emissions_growth_rate: numberValue(form, "annual_emissions_growth_rate"),
      sink_fraction_of_excess_co2: numberValue(form, "sink_fraction_of_excess_co2"),
      equilibrium_climate_sensitivity_c: numberValue(form, "equilibrium_climate_sensitivity_c"),
      temperature_adjustment_fraction: numberValue(form, "temperature_adjustment_fraction"),
      co2_per_ppm_gtco2: numberValue(form, "co2_per_ppm_gtco2")
    };
    if (!result.name) throw new Error("Scenario name cannot be empty.");
    return result;
  }

  function fillScenario(scenario) {
    if (!scenario || typeof scenario !== "object" || Array.isArray(scenario)) {
      throw new Error("Scenario must be a JSON object.");
    }
    const unknown = Object.keys(scenario).filter((field) => !scenarioFields.includes(field));
    if (unknown.length) throw new Error(`Unknown scenario field(s): ${unknown.join(", ")}`);
    const normalized = { ...(metadata?.default_scenario || {}), ...scenario };
    const form = $("#scenario-form");
    scenarioFields.forEach((field) => {
      const control = form.elements.namedItem(field);
      if (control) control.value = normalized[field] ?? "";
    });
    currentScenario = normalized;
  }

  function parseEditor(form, field) {
    try {
      return JSON.parse(form.elements.namedItem(field).value);
    } catch (error) {
      throw new Error(`The ${field} editor contains invalid JSON: ${error.message}`);
    }
  }

  function formatNumber(value, digits = 2) {
    if (value === null || value === undefined || !Number.isFinite(Number(value))) return "—";
    return Number(value).toLocaleString(undefined, {
      maximumFractionDigits: digits,
      minimumFractionDigits: digits
    });
  }

  function makeSvg(tag, attributes = {}) {
    const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, String(value)));
    return element;
  }

  function renderLineChart(target, records, key, unit, secondary = false) {
    target.replaceChildren();
    if (!records.length) return;
    const width = 620;
    const height = 215;
    const margin = { left: 47, right: 15, top: 12, bottom: 30 };
    const innerWidth = width - margin.left - margin.right;
    const innerHeight = height - margin.top - margin.bottom;
    const values = records.map((row) => Number(row[key]));
    let min = Math.min(...values);
    let max = Math.max(...values);
    if (min === max) { min -= 1; max += 1; }
    const padding = (max - min) * 0.12;
    min = key === "co2_ppm" ? Math.max(0, min - padding) : min - padding;
    max += padding;
    const x = (index) => margin.left + (records.length === 1 ? 0 : index / (records.length - 1)) * innerWidth;
    const y = (value) => margin.top + (max - value) / (max - min) * innerHeight;
    const svg = makeSvg("svg", {
      viewBox: `0 0 ${width} ${height}`,
      role: "img",
      "aria-label": `${key} across ${records.length} simulated years`
    });

    for (let tick = 0; tick <= 4; tick += 1) {
      const value = min + (max - min) * tick / 4;
      const py = y(value);
      svg.append(makeSvg("line", {
        x1: margin.left, x2: width - margin.right, y1: py, y2: py,
        class: "chart-gridline"
      }));
      const label = makeSvg("text", {
        x: margin.left - 8, y: py + 3, "text-anchor": "end", class: "chart-axis"
      });
      label.textContent = formatNumber(value, 1);
      svg.append(label);
    }
    const points = records.map((row, index) => [x(index), y(Number(row[key]))]);
    const pathData = points.map(([px, py], index) =>
      `${index ? "L" : "M"} ${px.toFixed(2)} ${py.toFixed(2)}`
    ).join(" ");
    const areaData = `${pathData} L ${points[points.length - 1][0]} ${height - margin.bottom} L ${points[0][0]} ${height - margin.bottom} Z`;
    svg.append(makeSvg("path", { d: areaData, class: "chart-area" }));
    svg.append(makeSvg("path", {
      d: pathData, class: secondary ? "chart-line secondary" : "chart-line"
    }));
    [0, records.length - 1].forEach((index) => {
      svg.append(makeSvg("circle", {
        cx: points[index][0], cy: points[index][1], r: 3.5,
        fill: secondary ? "#8aa9ff" : "#64dbc3"
      }));
    });
    const firstLabel = makeSvg("text", {
      x: margin.left, y: height - 8, class: "chart-axis"
    });
    firstLabel.textContent = String(records[0].year);
    svg.append(firstLabel);
    const lastLabel = makeSvg("text", {
      x: width - margin.right, y: height - 8, "text-anchor": "end", class: "chart-axis"
    });
    lastLabel.textContent = String(records[records.length - 1].year);
    svg.append(lastLabel);
    const unitLabel = makeSvg("text", {
      x: width - margin.right, y: margin.top + 8, "text-anchor": "end", class: "chart-axis"
    });
    unitLabel.textContent = unit;
    svg.append(unitLabel);
    target.append(svg);
  }

  function appendMetric(container, label, value) {
    const tile = document.createElement("div");
    tile.className = "summary-tile";
    const title = document.createElement("span");
    title.textContent = label;
    const metric = document.createElement("strong");
    metric.textContent = value;
    tile.append(title, metric);
    container.append(tile);
  }

  function renderSimulation(report) {
    lastSimulation = report;
    const records = report.records || [];
    const final = records[records.length - 1];
    $("#simulation-results").hidden = false;
    $("#simulation-name").textContent = report.scenario.name;
    $("#metric-co2").textContent = formatNumber(final.co2_ppm);
    $("#metric-temperature").textContent = formatNumber(final.temperature_anomaly_c, 3);
    $("#metric-co2-change").textContent = formatNumber(final.co2_ppm - report.scenario.initial_co2_ppm);
    $("#metric-years").textContent = String(records.length);
    renderLineChart($("#co2-chart"), records, "co2_ppm", "ppm");
    renderLineChart($("#temperature-chart"), records, "temperature_anomaly_c", "°C", true);

    const insights = $("#simulation-insights");
    insights.replaceChildren();
    (report.insights || []).forEach((note) => {
      const item = document.createElement("li");
      item.textContent = note;
      insights.append(item);
    });
    const record = $("#final-record");
    record.replaceChildren();
    [
      ["Year", final.year],
      ["Emissions", `${formatNumber(final.emissions_gtco2)} GtCO₂`],
      ["CO₂ sink", `${formatNumber(final.sink_gtco2)} GtCO₂`],
      ["Net emissions", `${formatNumber(final.net_emissions_gtco2)} GtCO₂`],
      ["Equilibrium response", `${formatNumber(final.equilibrium_temperature_anomaly_c)} °C`],
      ["Temperature anomaly", `${formatNumber(final.temperature_anomaly_c)} °C`]
    ].forEach(([label, value]) => {
      const item = document.createElement("div");
      item.className = "record-item";
      const span = document.createElement("span");
      span.textContent = label;
      const strong = document.createElement("strong");
      strong.textContent = String(value);
      item.append(span, strong);
      record.append(item);
    });
    showToast("Simulation completed. Results are ready to export.");
  }

  function table(headers, rows) {
    const wrap = document.createElement("div");
    wrap.className = "data-table-wrap";
    const element = document.createElement("table");
    element.className = "data-table";
    const head = document.createElement("thead");
    const headerRow = document.createElement("tr");
    headers.forEach((header) => {
      const cell = document.createElement("th");
      cell.textContent = header;
      headerRow.append(cell);
    });
    head.append(headerRow);
    const body = document.createElement("tbody");
    rows.forEach((row) => {
      const tr = document.createElement("tr");
      row.forEach((value) => {
        const cell = document.createElement("td");
        cell.textContent = String(value);
        tr.append(cell);
      });
      body.append(tr);
    });
    element.append(head, body);
    wrap.append(element);
    return wrap;
  }

  function renderAnalysis(target, title, report, summary, headers, rows) {
    target.hidden = false;
    target.replaceChildren();
    const heading = document.createElement("div");
    heading.className = "section-heading";
    const h2 = document.createElement("h2");
    h2.textContent = title;
    const downloads = document.createElement("button");
    downloads.className = "quiet-button";
    downloads.type = "button";
    downloads.textContent = "Download JSON ↓";
    downloads.addEventListener("click", () =>
      downloadText("pesif-analysis.json", JSON.stringify(report, null, 2), "application/json")
    );
    heading.append(h2, downloads);
    target.append(heading);
    const summaryGrid = document.createElement("div");
    summaryGrid.className = "analysis-summary";
    summary.forEach(([label, value]) => appendMetric(summaryGrid, label, value));
    target.append(summaryGrid);
    if (headers && rows) target.append(table(headers, rows));
    const details = document.createElement("details");
    details.className = "json-details";
    const summaryText = document.createElement("summary");
    summaryText.textContent = "Inspect complete machine-readable report";
    const pre = document.createElement("pre");
    pre.textContent = JSON.stringify(report, null, 2);
    details.append(summaryText, pre);
    target.append(details);
  }

  function runButton(form, busyText, operation) {
    return async (event) => {
      event.preventDefault();
      const button = form.querySelector('button[type="submit"]');
      const label = button.innerHTML;
      button.disabled = true;
      button.textContent = busyText;
      try {
        await operation();
      } catch (error) {
        showToast(error.message || "The operation could not be completed.", true);
      } finally {
        button.disabled = false;
        button.innerHTML = label;
      }
    };
  }

  function downloadText(filename, content, mime) {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = filename;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function csvCell(value) {
    const text = String(value ?? "");
    return /[",\n\r]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
  }

  function renderEnsemble(report) {
    const co2 = report.terminal_percentiles.co2_ppm;
    const temperature = report.terminal_percentiles.temperature_anomaly_c;
    const threshold = report.threshold_attainment;
    const rows = Object.entries(threshold).map(([name, item]) => [
      `${name} °C`,
      `${(item.attainment_frequency * 100).toFixed(1)}%`,
      item.runs_reaching_threshold,
      item.median_crossing_year_among_reaching_runs ?? "Not reached"
    ]);
    renderAnalysis(
      $("#ensemble-results"),
      "Ensemble results",
      report,
      [
        ["RUNS", String(report.runs)],
        ["FINAL CO₂ P50", `${formatNumber(co2.p50)} ppm`],
        ["FINAL TEMPERATURE P50", `${formatNumber(temperature.p50, 3)} °C`]
      ],
      ["MODELLED THRESHOLD", "RUNS REACHING", "RUN COUNT", "MEDIAN CROSSING YEAR"],
      rows
    );
  }

  function renderSensitivity(report) {
    const rows = report.sweeps.map((item, index) => [
      index + 1, item.parameter, formatNumber(item.range.min, 4),
      formatNumber(item.range.max, 4), formatNumber(item.temperature_spread_c, 4),
      formatNumber(item.co2_spread_ppm, 3)
    ]);
    renderAnalysis(
      $("#sensitivity-results"),
      "Sensitivity results",
      report,
      [
        ["PARAMETERS", String(report.sweeps.length)],
        ["MODEL EVALUATIONS", String(report.evaluations)],
        ["BASELINE TEMPERATURE", `${formatNumber(report.baseline.final_temperature_anomaly_c, 3)} °C`]
      ],
      ["RANK", "PARAMETER", "MIN", "MAX", "TEMPERATURE SPREAD (°C)", "CO₂ SPREAD (PPM)"],
      rows
    );
  }

  function renderComparison(report) {
    const rows = report.ranking_by_final_temperature_ascending.map((name, index) => {
      const result = report.scenarios.find((item) => item.scenario === name);
      return [
        index + 1, name, formatNumber(result.final_co2_ppm),
        formatNumber(result.final_temperature_anomaly_c, 3),
        formatNumber(result.peak_temperature_anomaly_c, 3),
        formatNumber(result.cumulative_emissions_gtco2, 1)
      ];
    });
    renderAnalysis(
      $("#compare-results"),
      "Scenario comparison",
      report,
      [
        ["SCENARIOS", String(report.scenarios.length)],
        ["START YEAR", String(report.common_start_year)],
        ["HORIZON", `${report.common_horizon_years} years`]
      ],
      ["RANK", "SCENARIO", "FINAL CO₂ (PPM)", "FINAL TEMP (°C)", "PEAK TEMP (°C)", "CUMULATIVE EMISSIONS (GtCO₂)"],
      rows
    );
  }

  async function initialize() {
    try {
      const [health, info] = await Promise.all([
        getJson("/api/v1/health"),
        getJson("/api/v1/metadata")
      ]);
      metadata = info;
      $("#sidebar-version").textContent = `PESIF ${info.application_version}`;
      $("#footer-version").textContent = info.application_version;
      $("#model-version").textContent = info.model.version;
      $("#app-status").textContent = health.status === "ok" ? "Ready" : "Unavailable";
      setConnection(true, "Local engine connected");
      fillScenario(info.default_scenario);
      $("#ensemble-form").elements.namedItem("ranges").value = JSON.stringify(info.example_ranges, null, 2);
      $("#sensitivity-form").elements.namedItem("ranges").value = JSON.stringify(info.example_ranges, null, 2);
      $("#compare-form").elements.namedItem("scenarios").value = JSON.stringify(info.example_scenarios, null, 2);
      $("#preset-select").addEventListener("change", (event) => {
        const index = Number(event.target.value);
        fillScenario(info.example_scenarios[index] || info.default_scenario);
      });
      showToast("PESIF Studio is ready.");
    } catch (error) {
      setConnection(false, "Local engine unavailable");
      showToast(error.message || "Could not connect to the PESIF engine.", true);
    }
  }

  $$(".nav-link").forEach((button) => button.addEventListener("click", () => switchView(button.dataset.nav)));
  $$("[data-go]").forEach((button) => button.addEventListener("click", () => switchView(button.dataset.go)));
  $("#help-button").addEventListener("click", () => $("#help-dialog").showModal());

  $("#scenario-form").addEventListener("submit", runButton($("#scenario-form"), "Running simulation…", async () => {
    const scenario = readScenario();
    const result = await request("/api/v1/simulate", { scenario });
    currentScenario = scenario;
    renderSimulation(result);
    $("#simulation-results").scrollIntoView({ behavior: "smooth", block: "start" });
  }));

  $("#ensemble-form").addEventListener("submit", runButton($("#ensemble-form"), "Sampling…", async () => {
    const scenario = readScenario();
    currentScenario = scenario;
    const ranges = parseEditor($("#ensemble-form"), "ranges");
    const runs = numberValue($("#ensemble-form"), "runs", true);
    const seed = numberValue($("#ensemble-form"), "seed", true);
    const report = await request("/api/v1/ensemble", { scenario, ranges, runs, seed });
    renderEnsemble(report);
    $("#ensemble-results").scrollIntoView({ behavior: "smooth", block: "start" });
  }));

  $("#sensitivity-form").addEventListener("submit", runButton($("#sensitivity-form"), "Evaluating…", async () => {
    const scenario = readScenario();
    currentScenario = scenario;
    const ranges = parseEditor($("#sensitivity-form"), "ranges");
    const steps = numberValue($("#sensitivity-form"), "steps", true);
    const report = await request("/api/v1/sensitivity", { scenario, ranges, steps });
    renderSensitivity(report);
    $("#sensitivity-results").scrollIntoView({ behavior: "smooth", block: "start" });
  }));

  $("#compare-form").addEventListener("submit", runButton($("#compare-form"), "Comparing…", async () => {
    const scenarios = parseEditor($("#compare-form"), "scenarios");
    const report = await request("/api/v1/compare", { scenarios });
    renderComparison(report);
    $("#compare-results").scrollIntoView({ behavior: "smooth", block: "start" });
  }));

  $("#load-examples").addEventListener("click", () => {
    if (!metadata) return;
    $("#compare-form").elements.namedItem("scenarios").value = JSON.stringify(metadata.example_scenarios, null, 2);
    showToast("Example scenario portfolio loaded.");
  });

  $$("[data-reset-scenario]").forEach((button) => button.addEventListener("click", () => {
    try {
      currentScenario = readScenario();
      showToast("Scenario form values are ready for analysis.");
    } catch (error) {
      showToast(error.message, true);
    }
  }));

  $("#import-scenario").addEventListener("click", () => $("#scenario-file").click());
  $("#scenario-file").addEventListener("change", async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    try {
      const scenario = JSON.parse(await file.text());
      fillScenario(scenario);
      showToast("Scenario inputs imported. Run validation by starting a simulation.");
    } catch (error) {
      showToast(error.message || "Could not read scenario file.", true);
    } finally {
      event.target.value = "";
    }
  });

  $("#export-scenario").addEventListener("click", () => {
    try {
      const scenario = readScenario();
      downloadText("pesif-scenario.json", JSON.stringify(scenario, null, 2), "application/json");
    } catch (error) {
      showToast(error.message, true);
    }
  });

  $("#download-json").addEventListener("click", () => {
    if (!lastSimulation) return;
    downloadText("pesif-simulation.json", JSON.stringify(lastSimulation, null, 2), "application/json");
  });
  $("#download-csv").addEventListener("click", () => {
    if (!lastSimulation?.records?.length) return;
    const columns = Object.keys(lastSimulation.records[0]);
    const csv = [
      columns.map(csvCell).join(","),
      ...lastSimulation.records.map((row) => columns.map((column) => csvCell(row[column])).join(","))
    ].join("\r\n");
    downloadText("pesif-simulation.csv", csv, "text/csv;charset=utf-8");
  });

  initialize();
})();

// Only record known metric identifiers, never option text, form data or URLs.
(() => {
  const metrics = new Map([
    ["Duration chart", "duration"],
    ["Distance chart", "distance"],
    ["Average pace chart", "pace"],
    ["Average speed chart", "speed"],
  ]);
  const allowed = new Set(metrics.values());
  const metric = (value) => (allowed.has(value) ? value : "unavailable");
  const events = [];
  const processed = new WeakSet();
  const form = "#exercise-progress-filters";
  let requested = "unavailable";

  function record(event) {
    events.push(event);
    if (events.length > 24) events.shift();
  }

  document.addEventListener("htmx:afterProcessNode", (event) => {
    if (event.target.matches(form)) {
      processed.add(event.target);
      record("form-processed");
    }
  });
  document.addEventListener(
    "change",
    (event) => {
      if (event.target.matches(form + " select[name=metric]")) {
        requested = metric(event.target.value);
        record("change:" + requested);
      }
    },
    true,
  );
  for (const name of ["beforeRequest", "afterRequest", "afterSwap", "afterSettle"]) {
    document.addEventListener("htmx:" + name, (event) => {
      if (event.target.closest("#progress-view")) record(name);
    });
  }

  window.exerciseChartDiagnostic = () => {
    const filters = document.querySelector(form);
    if (!filters && !events.length) return null;
    const chart = document.querySelector('#progress-view [role="group"]');
    return {
      selected: metric(filters?.elements.metric?.value),
      requested,
      rendered: chart?.checkVisibility()
        ? metrics.get(chart.getAttribute("aria-label")) ?? "unavailable"
        : "unavailable",
      htmx: processed.has(filters) ? "processed" : "unavailable",
      events,
    };
  };
})();

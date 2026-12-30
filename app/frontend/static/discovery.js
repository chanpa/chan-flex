function filterChips(form, scope, search, criteria) {
  const chips = document.querySelector(".catalog-chips");
  const clear = chips.querySelector("a");
  let count = 0;
  for (const field of form.elements) {
    if (
      !field.name ||
      field.type === "hidden" ||
      field.disabled ||
      !field.value ||
      (field.type === "checkbox" && !field.checked)
    )
      continue;
    if (clear) clear.hidden = false;
    if (field !== search) count++;
    if (field === scope) continue;
    const chip = document.createElement("button");
    const label =
      field.labels[0]?.querySelector("span")?.textContent.trim() ||
      field.labels[0]?.firstChild.textContent.trim() ||
      "Search";
    const text =
      field.type === "checkbox"
        ? field.labels[0].textContent.trim()
        : label +
          " · " +
          (field.selectedOptions?.[0].textContent.trim() || field.value);
    const without = criteria(field);
    chip.onclick = () => location.assign(without);
    chip.append(
      text,
      document.getElementById("remove-filter-icon").content.cloneNode(true),
    );
    chip.setAttribute("aria-label", "Remove " + text);
    chips.insertBefore(chip, clear);
  }
  document.getElementById("filter-count").textContent = count || "";
}

function catalogFilters() {
  const form = document.getElementById("filter-form");
  const dialog = form.querySelector("dialog");
  const search = form.querySelector('input[type="search"]');
  const scope =
    form.elements.namedItem("type") || form.elements.namedItem("source");
  dialog.querySelector("[aria-label=Close]").onclick = () => dialog.close();

  function criteria(skip) {
    const params = new URLSearchParams();
    for (const field of form.elements) {
      if (
        !field.name ||
        field === skip ||
        field.disabled ||
        !field.value ||
        (field.type === "checkbox" && !field.checked)
      )
        continue;
      params.append(field.name, field.value);
    }
    return location.pathname + "?" + params;
  }
  function compatibleFields() {
    if (scope.name !== "type") return;
    for (const field of dialog.querySelectorAll("[data-exercise-type]")) {
      const incompatible =
        scope.value !== "" && field.dataset.exerciseType !== scope.value;
      field.disabled = incompatible;
      field.parentElement.hidden = incompatible;
      if (incompatible) field.value = "";
    }
  }
  compatibleFields();
  scope.addEventListener("change", compatibleFields);
  const draft = document.getElementById("draft-results");
  function summarizeSelections() {
    for (const group of dialog.querySelectorAll(".catalog-selection")) {
      const checked = group.querySelectorAll("input:checked");
      group.querySelector("[data-selection]").textContent =
        checked.length > 1
          ? `${checked.length} selected`
          : checked[0]?.labels[0].textContent.trim() || "All";
    }
  }
  let pending;
  async function updateCount() {
    summarizeSelections();
    pending?.abort();
    pending = new AbortController();
    const { signal } = pending;
    const url = new URL(criteria(), location.href);
    url.searchParams.set("count_only", "true");
    draft.textContent = "Show results (…)";
    try {
      const response = await fetch(url, { signal });
      if (!response.ok) throw new Error();
      const { count } = await response.json();
      if (!signal.aborted) draft.textContent = `Show results (${count})`;
    } catch {
      if (!signal.aborted) draft.textContent = "Show results";
    }
  }
  document.getElementById("open-filters").onclick = () => {
    dialog.showModal();
    updateCount();
  };
  document.getElementById("clear-filters")?.addEventListener("click", () => {
    location.assign(document.getElementById("reset-catalog").href);
  });
  dialog.addEventListener("change", updateCount);
  dialog.addEventListener("close", () => {
    pending?.abort();
    for (const group of dialog.querySelectorAll("details[open]"))
      group.open = false;
    const query = search.value;
    form.reset();
    search.value = query;
    compatibleFields();
  });
  function applyFilters() {
    const url = criteria();
    // Let Back restore the filters for the current results.
    dialog.close();
    form.reset();
    compatibleFields();
    location.assign(url);
  }
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    applyFilters();
  });
  for (const button of document.querySelectorAll(".catalog-scopes button")) {
    button.onclick = () => {
      scope.value = button.value;
      compatibleFields();
      applyFilters();
    };
  }
  filterChips(form, scope, search, criteria);
}
catalogFilters();

{
  const form = document.getElementById("filter-form");
  const dialog = form.querySelector("dialog");
  const search = form.querySelector('input[type="search"]');
  const scope =
    form.elements.namedItem("type") || form.elements.namedItem("source");
  const chips = document.querySelector(".catalog-chips");
  const clear = chips.querySelector("a");
  const catalog = document.getElementById("catalog");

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
    for (const field of dialog.querySelectorAll("input, select")) {
      const incompatible =
        scope.value === "cardio"
          ? ["muscle", "category", "body_area", "tendon", "isometric"].includes(
              field.name,
            )
          : scope.value === "strength" && field.name === "activity_type";
      field.disabled = incompatible;
      field.parentElement.hidden = incompatible;
    }
  }
  scope.addEventListener("change", compatibleFields);
  const draft = document.getElementById("draft-results");
  let pending;
  async function updateCount() {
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
    const query = search.value;
    form.reset();
    search.value = query;
    compatibleFields();
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    location.assign(criteria());
  });
  for (const button of document.querySelectorAll(".catalog-scopes button")) {
    button.onclick = () => {
      scope.value = button.value;
      compatibleFields();
      location.assign(criteria());
    };
  }
  let count = 0;
  for (const field of form.elements) {
    if (
      !field.name ||
      field.type === "hidden" ||
      !field.value ||
      (field.type === "checkbox" && !field.checked)
    )
      continue;
    clear.hidden = false;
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
    chip.textContent = text + " ×";
    chip.setAttribute("aria-label", "Remove " + text);
    chips.insertBefore(chip, clear);
  }
  document.getElementById("filter-count").textContent = count || "";

  const modes = document.querySelectorAll(".catalog-results button");
  const key = "view:" + location.pathname;
  function setView(list) {
    catalog.classList.toggle("catalog-list", list);
    modes[0].setAttribute("aria-pressed", !list);
    modes[1].setAttribute("aria-pressed", list);
  }
  modes.forEach(
    (mode, index) =>
      (mode.onclick = () => {
        setView(index === 1);
        try {
          localStorage.setItem(key, index === 1 ? "list" : "grid");
        } catch {}
      }),
  );
  try {
    setView(localStorage.getItem(key) === "list");
  } catch {}
}

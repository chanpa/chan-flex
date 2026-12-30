function equipmentSuggestions() {
  const fieldset = document.querySelector("fieldset[data-items]");
  const summary = document.querySelector("#required-equipment [aria-live]");
  const category = document.getElementById("equipment");
  const required = JSON.parse(fieldset.dataset.items);
  const choices = JSON.parse(fieldset.dataset.choices);
  const boxes = Array.from(fieldset.querySelectorAll("input"));
  const suggested = new Set();

  function updateSummary() {
    if (!summary) return;
    const selected = boxes
      .filter((box) => box.checked)
      .map((box) => box.labels[0].textContent.trim());
    summary.textContent =
      selected.length > 2
        ? selected.length + " selected"
        : selected.join(", ") || "Not specified";
  }

  category.addEventListener("change", () => {
    for (const box of suggested) box.checked = false;
    suggested.clear();
    const defaults = [...(required[category.value] || [])];
    const alternatives = choices[category.value];
    if (
      alternatives &&
      !boxes.some((box) => box.checked && alternatives.includes(box.value))
    )
      defaults.push(alternatives[0]);
    for (const box of boxes) {
      if (defaults.length && box.value === "none") box.checked = false;
      if (!box.checked && defaults.includes(box.value)) {
        box.checked = true;
        suggested.add(box);
      }
    }
    updateSummary();
  });

  fieldset.addEventListener("change", (event) => {
    const changed = event.target;
    suggested.delete(changed);
    if (changed.checked) {
      for (const box of boxes) {
        if (
          box !== changed &&
          (box.value === "none" || changed.value === "none")
        ) {
          box.checked = false;
          suggested.delete(box);
        }
      }
    }
    updateSummary();
  });
  updateSummary();
}
equipmentSuggestions();

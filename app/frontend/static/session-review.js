function setName(row) {
  const {setNumber, side} = row.dataset;
  if (!setNumber) return "Cardio";
  return "Set " + setNumber + (side ? " · " + side[0].toUpperCase() + side.slice(1) : "");
}

function savedValues(row) {
  if (!row.dataset.setNumber) {
    const saved = row.closest("[data-exercise-card]").querySelector("[data-cardio-saved]") || row;
    return Array.from(saved.querySelectorAll("dd"), field => field.textContent.trim()).join(" · ");
  }
  return [["weight_kg", "kg"], ["reps_completed", "reps"], ["duration_seconds", "seconds"]]
    .map(([name, unit]) => {
      const value = row.querySelector('[name="' + name + '"]')?.defaultValue;
      return value ? value + " " + unit : "";
    }).filter(Boolean).join(" · ") || "Logged";
}

export function lastResultText(row, formatTime) {
  const values = row.dataset.savedMeasurements
    ? formatTime(JSON.parse(row.dataset.savedMeasurements).duration)
    : savedValues(row);
  return setName(row) + " saved · " + values;
}

// Leave the original controls in place. Cancelling must not leak a half-edited
// value into another set or reset a timer elsewhere in the workout.
function correctionFields(row) {
  const fields = document.createDocumentFragment();
  const groups = row.dataset.cardioUrl ? "[data-cardio-fields]" : ".set-fields, .effort-notes";
  for (const group of row.querySelectorAll(groups)) {
    const copy = group.cloneNode(true);
    copy.hidden = false;
    copy.querySelector("[data-set-action]")?.remove();
    copy.querySelector("[data-previous-rates]")?.remove();
    fields.append(copy);
  }
  for (const input of fields.querySelectorAll("input, textarea")) {
    const label = fields.querySelector('label[for="' + CSS.escape(input.id) + '"]');
    input.id = "correct-" + input.id;
    if (label) label.htmlFor = input.id;
    input.disabled = false;
    input.readOnly = false;
    input.removeAttribute("data-suggestion");
    if (input.type === "number" && row.dataset.setNumber) input.removeAttribute("placeholder");
    if (input.value && input.closest("details")) input.closest("details").open = true;
  }
  return fields;
}

export function resultReview(corrections, updated) {
  const dialog = document.getElementById("result-review");
  const heading = dialog.querySelector("h2");
  heading.tabIndex = -1;
  const description = dialog.querySelector("[data-result-description]");
  const list = dialog.querySelector("[data-result-list]");
  const rating = dialog.querySelector("[data-result-rating]");
  const editor = dialog.querySelector("form");
  const status = dialog.querySelector("[role=alert]");
  const save = dialog.querySelector("[type=submit]");
  const done = dialog.querySelector(".btn-primary[data-dismiss]");
  const template = document.getElementById("result-line");
  const close = dialog.querySelector("[aria-label=Close]");

  const feedback = dialog.querySelector("[aria-live]");
  const saveDraft = dialog.querySelector("[data-save-rating]");
  let ratingForm;
  let picker;

  function ratingChanged() {
    const saved = ratingForm.elements.rating.querySelector("[selected]")?.value || "";
    return picker.value !== saved;
  }

  // Viewing a result saves rating changes immediately. In the correction
  // form only Save changes should commit them.
  async function saveRating() {
    if (!picker || picker.disabled) return true;
    if (!ratingChanged()) {
      // Choosing the persisted value explicitly discards an unsaved draft.
      if (ratingForm.elements.rating.value !== picker.value) {
        ratingForm.elements.rating.value = picker.value;
        ratingForm.querySelector("[aria-live]").textContent = "";
      }
      return true;
    }
    const focused = document.activeElement === picker;
    picker.disabled = true;
    const saved = await corrections.get(ratingForm)(picker.value);
    const message = ratingForm.querySelector("[aria-live]").textContent;
    if (saved) feedback.textContent = message;
    else status.textContent = message;
    picker.disabled = false;
    if (focused && dialog.open && [document.body, dialog].includes(document.activeElement)) {
      picker.focus({preventScroll: true});
    }
    return saved;
  }

  function busy(value) {
    editor.inert = list.inert = save.disabled = close.disabled = done.disabled = saveDraft.disabled = value;
  }

  function edit(row) {
    heading.textContent = "Edit " + setName(row).toLowerCase();
    description.textContent = row.closest("[data-exercise-card]").dataset.name;
    editor.replaceChildren(correctionFields(row));
    if ([...editor.querySelectorAll("input,textarea")].some(input => input.value !== input.defaultValue)) {
      status.textContent = "This result has unsaved changes. Review them before saving.";
    }
    const details = editor.querySelector("details");
    if (picker && ratingChanged()) {
      if (details) details.open = true;
      status.textContent = "Save changes will also save your draft discomfort rating.";
    }
    editor.classList.toggle("cardio-entry", !row.dataset.setNumber);
    list.hidden = done.hidden = saveDraft.hidden = true;
    editor.hidden = save.hidden = false;
    let saved = false;
    editor.onsubmit = async event => {
      event.preventDefault();
      if (save.disabled) return;
      busy(true);
      status.textContent = "";
      try {
        if (!saved) saved = await corrections.get(row)(editor);
        if (saved) {
          if (await saveRating()) dialog.close();
          else {
            if (details) details.open = true;
            save.textContent = "Retry rating";
            status.textContent = "Result saved. " + status.textContent;
            picker.focus();
          }
          updated(row.closest("[data-exercise-card]"));
        } else {
          status.textContent = row.querySelector('[role="status"]').textContent;
          if (row.querySelector("[data-set-action], [data-cardio-action]").hidden) {
            // Finish won in another tab. The same address now shows the
            // read-only report, including the accepted result.
            location.reload();
          }
        }
      } finally {
        busy(false);
        if (!saved && row.dataset.setNumber && dialog.open) {
          save.textContent = "Retry changes";
          save.focus();
        }
        if (saved && dialog.open) {
          // A separate rating write failed. The saved fields are read-only,
          // but Notes can still be opened and the rating can be retried.
          for (const field of editor.querySelectorAll("input,textarea,button")) field.disabled = true;
        }
      }
    };
    if (dialog.open) heading.focus();
  }

  dialog.oncancel = event => {
    if (save.disabled) event.preventDefault();
  };
  function reset() {
    picker?.remove();
    editor.inert = false;
    editor.replaceChildren();
    editor.onsubmit = null;
    list.replaceChildren();
    save.textContent = "Save changes";
    status.textContent = feedback.textContent = "";
  }
  dialog.onclose = () => {
    // close is queued. A keyboard user may already have reopened the sheet.
    if (dialog.open) return;
    reset();
    if (document.activeElement === document.body) {
      const summary = document.getElementById("all-logged");
      (summary.hidden ? document.getElementById("log-effort") : summary).focus({preventScroll:true});
    }
  };
  return (card, selected) => {
    reset();
    ratingForm = card.querySelector("[data-discomfort]");
    picker = ratingForm?.elements.rating.cloneNode(true);
    rating.hidden = !picker;
    saveDraft.hidden = true;
    if (picker) {
      picker.value = ratingForm.elements.rating.value;
      rating.append(picker);
      picker.disabled = ratingForm.elements.rating.disabled;
      saveDraft.hidden = picker.disabled || !ratingChanged();
      if (picker.disabled) {
        const pending = picker;
        ratingForm.addEventListener("rating-settled", () => {
          if (!pending.isConnected) return;
          pending.value = ratingForm.elements.rating.value;
          pending.disabled = false;
          saveDraft.hidden = !editor.hidden || !ratingChanged();
        }, {once:true});
      }
      picker.onchange = saveDraft.onclick = async () => {
        if (!editor.hidden) return;
        busy(true);
        status.textContent = "";
        saveDraft.hidden = await saveRating();
        busy(false);
      };
    }
    if (selected) {
      edit(selected);
    } else {
      heading.textContent = card.dataset.name;
      description.textContent = card.querySelector(".target-line b")?.textContent.trim() || "";
      list.hidden = done.hidden = false;
      editor.hidden = save.hidden = true;
      const rows = card.querySelectorAll("[data-set-url], [data-cardio-url], [data-read-only-cardio]");
      list.replaceChildren(...Array.from(rows, row => {
        const button = template.content.firstElementChild.cloneNode(true);
        const label = setName(row);
        button.querySelector("span").textContent = label;
        button.querySelector("b").textContent = savedValues(row);
        button.querySelector("small").textContent = row.querySelector("[name=notes]")?.defaultValue || "";
        button.disabled = !corrections.has(row);
        if (!button.disabled) {
          button.setAttribute("aria-label", "Edit " + label.toLowerCase() + " · " + savedValues(row));
          button.onclick = () => edit(row);
        }
        return button;
      }));
    }
    dialog.showModal();
  };
}

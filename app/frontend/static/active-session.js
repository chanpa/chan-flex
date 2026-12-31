function sessionTime(seconds) {
  const values = [Math.floor(seconds / 60) % 60, seconds % 60];
  if (seconds >= 3600) values.unshift(Math.floor(seconds / 3600));
  return values.map(value => String(value).padStart(2, "0")).join(":");
}

function sessionIcon(name) {
  return document.getElementById("session-icon-" + name).content.firstElementChild.cloneNode(true);
}

function updateTimer() {
  const timer = document.getElementById("elapsed-time");
  const startedAt = new Date(timer.dataset.startedAt);
  const elapsed = Math.max(0, Math.floor((Date.now() - startedAt) / 1000));

  timer.textContent = sessionTime(elapsed);
  for (const field of document.querySelectorAll("[data-elapsed]")) field.textContent = timer.textContent;
}
function trackElapsedTime() {
  updateTimer();
  setInterval(updateTimer, 1000);
}
trackElapsedTime();

const exerciseList = document.getElementById("exercise-list");
const setRowSelector = "[data-set-url]";
const cardioFormSelector = "[data-cardio-url]";
// A correction sheet uses the row's existing request, retry and conflict handling.
const corrections = new WeakMap();

function resultSaved(row, response) {
  const revision = Number(response.headers.get("X-Result-Revision"));
  const undoId = response.headers.get("X-Undo-Result");
  row.dispatchEvent(new CustomEvent("result-saved", {bubbles: true, detail: {revision, undoId}}));
}

// Rebuild only missing suggestions from saved sets, never from draft edits.
function refreshWeightSuggestions(card) {
  const weights = new Map();
  for (const row of card.querySelectorAll(setRowSelector)) {
    const field = row.querySelector("[name=weight_kg]");
    if (!field) continue;
    const side = row.dataset.side;
    if (row.hasAttribute("data-completed")) {
      if (field.defaultValue !== "") weights.set(side, field.defaultValue);
    } else if (field.hasAttribute("data-carry-weight")) {
      const weight = weights.get(side);
      field.placeholder = weight ?? "—";
      if (weight === undefined) delete field.dataset.suggestion;
      else field.dataset.suggestion = weight;
    }
  }
}

function initializeSetRow(row) {
  const button = row.querySelector("[data-set-action]");
  const fields = row.querySelectorAll("input[name]");
  const status = row.querySelector('[role="status"]');
  const adjust = row.querySelector("[data-adjust-preparation]");
  if (adjust) {
    const prep = row.querySelector("[data-preparation]");
    adjust.onclick = () => {
      const open = adjust.getAttribute("aria-expanded") === "true";
      if (open && !prep.reportValidity()) return;
      adjust.setAttribute("aria-expanded", String(!open));
      if (!open) prep.focus();
    };
    row.dispatchEvent(new Event("hold-ready", { bubbles: true }));
  }
  let action = row.hasAttribute("data-completed") ? "edit" : "log";
  let pending = false;

  function setDisabled(disabled) {
    for (const field of fields) field.disabled = disabled;
  }

  function labelAction(label) {
    button.textContent = label;
    button.setAttribute("aria-label", `${label} set ${row.dataset.setNumber}`);
  }

  const last = row.querySelector("[data-last-weight]");
  last?.addEventListener("click", () => {
    if (pending || action === "edit" || action === "finished") return;
    for (const field of row.querySelectorAll("input[type=number][name]")) {
      const value = field.name === "weight_kg" ? last.dataset.lastWeight : last.dataset.lastCount;
      if (value !== "" && !field.disabled && !field.readOnly) field.value = Number(value);
    }
  });

  button.addEventListener("click", () => submit());
  corrections.set(row, submit);

  async function submit(correction) {
    if (pending || action === "finished") return;

    if (!correction && action === "edit") {
      action = "save";
      labelAction("Save");
      status.textContent = "";
      setDisabled(false);
      fields[0].focus();
      return;
    }

    const logging = !correction && action === "log";
    const draft = row.querySelector("[data-review-seconds]");
    if (logging && draft && !window.confirm(
      `The hold changed to ${draft.dataset.reviewSeconds} seconds. Save your entry of ${draft.value} seconds instead?`,
    )) return;
    const form = new FormData();
    const revision = row.querySelector("[data-timer-revision]")?.dataset.timerRevision;
    if (revision) form.set("timer_revision", revision);
    for (const field of correction ? correction.querySelectorAll("input[name]") : fields) {
      const value = field.value || (logging ? field.dataset.suggestion : "");
      if (value) form.append(field.name, value);
    }
    pending = true;
    setDisabled(true);
    // Keep focus on the action while the pending guard prevents resubmission.
    button.setAttribute("aria-disabled", "true");
    status.textContent = "Saving…";

    let saved;
    let response;
    let finished;
    let completionIndex;
    try {
      const endpoint = logging ? "log" : "edit";
      response = await fetch(`${row.dataset.setUrl}/${endpoint}`, {
        method: "POST",
        body: form,
      });
      if (logging && response.status === 409) {
        setDisabled(false);
        button.removeAttribute("aria-disabled");
        status.textContent =
          "The hold changed. Refresh to review it before saving. Refreshing discards unsaved entries.";
        return;
      }
      finished = !logging && response.status === 409;
      if (!response.ok && !finished) throw new Error("Set save rejected");
      saved = await response.json();
      completionIndex = savedCompletionIndex(response);
      if (saved.ok !== !finished || typeof saved.completed !== "boolean") {
        throw new Error("Invalid saved set");
      }
    } catch {
      setDisabled(action === "edit");
      button.removeAttribute("aria-disabled");
      if (!correction) labelAction("Retry");
      status.textContent = "Could not save this set. Try again.";
      return false;
    } finally {
      pending = false;
    }

    for (const field of fields) {
      field.defaultValue = field.value = saved[field.name] ?? "";
      if (saved.completed && field.type === "number") {
        field.removeAttribute("placeholder");
      }
    }
    row.toggleAttribute("data-completed", saved.completed);
    const card = row.closest("[data-exercise-card]");
    if (saved.completed) card.querySelector("[data-resistance]")?.remove();
    refreshWeightSuggestions(card);
    const pair = [...row.parentElement.querySelectorAll(`[data-set-number="${row.dataset.setNumber}"]`)];
    const partial = pair.length === 2 && pair.filter(side => side.hasAttribute("data-completed")).length === 1;
    for (const side of pair) {
      const label = side.querySelector("[data-partial]");
      if (label) label.hidden = !partial;
    }
    row.classList.toggle("bg-elevated", saved.completed);
    if (finished) {
      action = "finished";
      button.removeAttribute("aria-disabled");
      button.hidden = true;
      status.textContent = "Session finished. Showing saved values.";
      return;
    }

    action = "edit";
    labelAction("Edit");
    button.removeAttribute("aria-disabled");
    status.textContent = "Saved.";
    resultSaved(row, response);
    if (logging && saved.completed) {
      row.dispatchEvent(new CustomEvent("hold-completed", {detail: saved.completed_at}));
      moveCompletedExercise(row, completionIndex);
    }
    return true;
  }
}

function savedCompletionIndex(response) {
  return Number.parseInt(response.headers.get("X-Exercise-Completion-Index"), 10);
}

function moveCompletedExercise(record, completionIndex) {
  const exercise = record.closest("[data-exercise-card]");
  exercise.querySelector(".switch-choice")?.remove();
  if (!Number.isInteger(completionIndex) || exercise.hasAttribute("data-completed"))
    return;
  exercise.dataset.completionIndex = completionIndex;
  exercise.setAttribute("data-completed", "");
  // The server assigns the position under the session write lock, so a
  // response delivered late can insert its card ahead of a newer completion.
  const following = exerciseCards().find(
    (card) =>
      card.hasAttribute("data-completed") &&
      Number(card.dataset.completionIndex) > Number(exercise.dataset.completionIndex),
  );
  exerciseList.insertBefore(exercise, following ?? null);
}

function showCardioResult(form, saved) {
  const recorded = form.parentElement.querySelector("[data-cardio-saved]");
  const list = recorded.querySelector("dl");
  const template = recorded.querySelector("template");
  list.replaceChildren();
  for (const row of saved.rows) {
    const item = template.content.cloneNode(true);
    item.querySelector("dt span").textContent = row.label;
    item.querySelector("[data-cardio-value]").textContent = row.display;
    list.append(item);
  }
  recorded.querySelector("[data-cardio-notes]").textContent = saved.notes ?? "";
  recorded.hidden = false;
}

const durationParts = ["hours", "minutes", "seconds"];

function setCardioDuration(form, seconds) {
  const values = [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60];
  durationParts.forEach((name, i) => {
    form.elements[name].value = String(values[i]).padStart(2, "0");
  });
  updateCardioRate(form);
}

function fillCardioMeasurements(form, measurements) {
  for (const input of form.querySelectorAll('input[type="number"]')) {
    input.value = measurements[input.name] ?? "";
  }
  setCardioDuration(form, measurements.duration);
}

// Match the recorded result's round-to-even formatting. Pass enough digits
// to distinguish an exact tie from a value just above or below it.
const rateOptions = { useGrouping: false, roundingMode: "halfEven" };
const paceSeconds = new Intl.NumberFormat("en-US", { ...rateOptions, maximumFractionDigits: 0 });
const speedKmh = new Intl.NumberFormat("en-US", {
  ...rateOptions, minimumFractionDigits: 1, maximumFractionDigits: 1,
});

function updateCardioRate(form) {
  const rate = form.querySelector("[data-cardio-rate]");
  if (!rate || !form.elements.distance) return;
  const fields = durationParts.map(name => form.elements[name]);
  const seconds = fields.reduce((total, input) => total * 60 + Number(input.value), 0);
  const km = form.elements.distance.valueAsNumber / (rate.dataset.distanceUnit === "m" ? 1000 : 1);
  const pace = seconds * (rate.dataset.paceMetres / 1000) / km;
  const speed = km * (3600 / seconds);
  if (!(seconds > 0 && km > 0) || !fields.every(input => input.validity.valid)
      || !Number.isFinite(pace) || !Number.isFinite(speed)) {
    rate.textContent = "";
    return;
  }
  const paceTime = sessionTime(Number(paceSeconds.format(pace.toPrecision(17))));
  rate.textContent = paceTime + " " + rate.dataset.paceUnit + " · " + speedKmh.format(speed.toPrecision(17)) + " km/h";
}

function listenForMeasurements() {
  // Both the inline editor and the correction dialog use these same fields.
  document.addEventListener("input", event => {
    if (event.target.matches(".duration-field input, [data-cardio-fields] [name=distance]"))
      updateCardioRate(event.target.form);
  });
  document.addEventListener("focusin", event => {
    if (event.target.matches(".duration-field input")) event.target.select();
  });
  document.addEventListener("invalid", event => {
    const details = event.target.closest("[data-cardio-fields] details");
    if (details) details.open = true;
  }, true);
}
listenForMeasurements();

function initializeCardioForm(form) {
  const button = form.querySelector("[data-cardio-action]");
  const fields = form.querySelector("[data-cardio-fields]");
  const status = form.querySelector('[role="status"]');
  const last = form.parentElement.querySelector("[data-last-cardio]");
  let pending = false;

  updateCardioRate(form);
  form.addEventListener("cardio-stopped", ({detail}) => {
    // A snapshot from another timer or tab must not overwrite a manual draft.
    if (detail.stoppedHere || durationParts.every(name => !form.elements[name].value)) {
      setCardioDuration(form, detail.seconds);
    }
  });
  last?.addEventListener("click", () => {
    if (pending || fields.hidden || form.elements.hours.readOnly) return;
    fillCardioMeasurements(form, JSON.parse(last.dataset.lastCardio));
    const details = fields.querySelector("details");
    if ([...details.querySelectorAll("input")].some(input => input.value)) details.open = true;
    status.textContent = "";
  });

  button.addEventListener("click", (event) => {
    if (button.type !== "button" || pending) return;
    event.preventDefault();
    fields.hidden = false;
    button.type = "submit";
    button.textContent = "Save result";
    status.textContent = "";
    form.elements.hours.focus();
  });

  form.addEventListener("submit", event => {
    event.preventDefault();
    submit();
  });
  corrections.set(form, submit);

  async function submit(correction) {
    if (pending || (!correction && fields.hidden) || button.hidden) return;
    const editing = form.hasAttribute("data-completed");
    const body = new FormData(correction || form);
    body.set("duration", durationParts.map(name => body.get(name) || "0").join(":"));
    for (const name of durationParts) body.delete(name);
    const selection = form.closest("[data-exercise-card]").dataset.selectionId;
    if (selection) body.set("selection_id", selection);
    pending = true;
    button.setAttribute("aria-disabled", "true");
    if (fields.contains(document.activeElement)) (document.getElementById("log-effort") || button).focus();
    fields.inert = true;
    status.textContent = "Saving…";
    try {
      const response = await fetch(
        `${form.dataset.cardioUrl}/${editing ? "edit" : "log"}`,
        { method: "POST", body },
      );
      const saved = await response.json();
      const finished = editing && response.status === 409;
      if (response.status === 422) {
        status.textContent = saved.detail;
        return;
      }
      if ((!response.ok && !finished) || !Array.isArray(saved.rows)) {
        throw new Error("Cardio result save rejected");
      }
      fillCardioMeasurements(form, saved.measurements);
      form.elements.notes.value = saved.notes ?? "";
      for (const input of fields.querySelectorAll("input, textarea")) input.defaultValue = input.value;
      showCardioResult(form, saved);
      form.dataset.savedMeasurements = JSON.stringify(saved.measurements);
      form.setAttribute("data-completed", "");
      form.dispatchEvent(new Event("cardio-completed", { bubbles: true }));
      fields.hidden = true;
      fields.querySelector("details").open = false;
      button.type = "button";
      button.textContent = "Edit result";
      button.hidden = finished;
      status.textContent = finished
        ? "Session finished. Showing saved values."
        : "Saved.";
      if (!finished) resultSaved(form, response);
      if (!editing) moveCompletedExercise(form, savedCompletionIndex(response));
      if (!finished) return true;
    } catch {
      status.textContent = "Could not save this result. Try again.";
      return false;
    } finally {
      pending = false;
      fields.inert = false;
      button.removeAttribute("aria-disabled");
    }
  }
}

async function chooseExercise(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const fields = form.querySelector("fieldset");
  if (fields.hasAttribute("aria-disabled")) return;
  const option = event.submitter.value;
  const card = form.closest("[data-exercise-card]");
  const body = new FormData(form, event.submitter);
  const inputs = card.querySelectorAll("input:not([type=hidden]), textarea");
  const revision = Array.from(card.querySelectorAll("[data-timer-revision]"))
    .reduce((sum, controls) => sum + Number(controls.dataset.timerRevision), 0);
  if (card.dataset.selectionId) body.set("selection_id", card.dataset.selectionId);
  if (revision) body.set("timer_revision", revision);
  const hasDraft = card.querySelector("[data-discomfort] select")?.value ||
    Array.from(inputs).some(input =>
      input.type === "checkbox" ? input.checked : input.value || input.validity.badInput);
  if (body.has("previous_id") && (revision || hasDraft) &&
      !window.confirm("Discard unsaved input and any timer for this exercise?")) return;
  const status = form.querySelector('[role="status"]');
  fields.setAttribute("aria-disabled", "true");
  const actions = card.querySelectorAll(
    "[data-timer-action], [data-cardio-action], [data-last-cardio], [data-set-action]",
  );
  for (const action of actions) action.disabled = true;
  for (const input of inputs) input.readOnly = true;
  status.textContent = "";
  try {
    const response = await fetch(form.action, {
      method: "POST",
      body,
    });
    if (!response.ok) throw new Error("Choice rejected");
    const page = new DOMParser().parseFromString(await response.text(), "text/html");
    const chosen = page.getElementById(`exercise-${option}`);
    if (!chosen || chosen.querySelector("[data-pending-choice]"))
      throw new Error("Missing chosen exercise");

    // Each order tracks the card for this position, even across a choice.
    const keepFocus = form.contains(document.activeElement);
    card.querySelector(cardioFormSelector)?.dispatchEvent(new Event("cardio-completed"));
    for (const row of card.querySelectorAll(setRowSelector))
      row.dispatchEvent(new Event("hold-completed"));
    card.id = chosen.id;
    card.dataset.name = chosen.dataset.name;
    card.dataset.exerciseId = option;
    card.dataset.selectionId = chosen.dataset.selectionId;
    if (chosen.hasAttribute("data-completion-index"))
      card.dataset.completionIndex = chosen.dataset.completionIndex;
    card.replaceChildren(...chosen.childNodes);
    initializeExercise(card);
    if (keepFocus) card.querySelector("input:enabled:not([type=hidden])")?.focus({preventScroll:true});
  } catch {
    for (const action of actions) action.disabled = false;
    for (const input of inputs) input.readOnly = false;
    fields.removeAttribute("aria-disabled");
    status.textContent = "Could not load this exercise. Try again or refresh the session.";
  }
}

function initializeExercise(card, restoredRow) {
  const choice = card.querySelector("[data-pending-choice]");
  if (choice) {
    choice.addEventListener("submit", chooseExercise);
    return;
  }
  card.querySelector("[data-switch-choice]")?.addEventListener("submit", chooseExercise);
  const rating = card.querySelector("[data-discomfort]");
  if (rating && !restoredRow) initializeRating(rating);
  const review = card.querySelector("[data-resistance] form");
  review?.addEventListener("submit", (event) => {
    event.preventDefault();
    let filled = false;
    for (const field of card.querySelectorAll('[data-set-url]:not([data-completed]) [name=weight_kg]:enabled')) {
      if (field.value || field.validity.badInput) continue;
      field.value = review.elements.load.value;
      filled = true;
    }
    review.querySelector("[aria-live]").textContent = filled
      ? "Weight entered. Log each set to save."
      : "No empty weights to fill.";
  });
  for (const row of card.querySelectorAll(setRowSelector)) {
    if (!restoredRow || row === restoredRow) initializeSetRow(row);
  }
  refreshWeightSuggestions(card);
  const form = card.querySelector(cardioFormSelector);
  if (form) {
    initializeCardioForm(form);
    form.dispatchEvent(new Event("cardio-ready", { bubbles: true }));
  }
  if (card.hasAttribute("data-completion-index")) card.setAttribute("data-completed", "");
}

function exerciseCards() {
  return Array.from(exerciseList.querySelectorAll("[data-exercise-card]"));
}

for (const card of exerciseCards()) initializeExercise(card);

const queueCards = new WeakMap();

function initializeExerciseOrder() {
  const status = document.getElementById("exercise-order-status");
  const completed = (card) => card.hasAttribute("data-completed");
  const unfinished = (cards) => cards.filter((card) => !completed(card));
  const pending = [];
  let confirmed = unfinished(exerciseCards());
  exerciseList.addEventListener("exercise-reopened", () => {
    confirmed = unfinished(exerciseCards());
  });

  function showOrder(order) {
    const focused = document.activeElement;
    unfinished(order).forEach((card, index) => {
      const current = exerciseList.children[index];
      if (current !== card) exerciseList.insertBefore(card, current);
    });
    if (exerciseList.contains(focused) && document.activeElement !== focused)
      focused.focus({ preventScroll: true });
  }

  async function save(order) {
    // Choices and completions can change while this move waits its turn.
    const cards = [...unfinished(order), ...exerciseCards().filter(completed)];
    const response = await fetch(exerciseList.dataset.orderUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        exercise_ids: cards.map((card) => card.dataset.exerciseId),
      }),
    });
    if (!response.ok) throw new Error("Exercise order was rejected");
  }

  async function saveCurrentOrder() {
    const order = unfinished(exerciseCards());
    showOrder(order);
    pending.push(order);
    if (pending.length > 1) return;

    while (pending.length) {
      try {
        await save(pending[0]);
        confirmed = pending[0];
        status.textContent = "";
      } catch {
        // The drag preview stays in the queue until drop or cancellation.
        if (pending.length === 1) {
          showOrder(confirmed);
          status.textContent =
            "Could not save Exercise order. The previous order was restored.";
        }
      }
      pending.shift();
    }
  }

  const queue = document.getElementById("session-order");
  if (!queue) return;
  queue.addEventListener("click", event => {
    const move = event.target.closest("[data-move]");
    if (!move || queue.hasAttribute("data-dragging")) return;
    const card = queueCards.get(move.closest("li"));
    const down = move.dataset.move === "down";
    const sibling = down ? card.nextElementSibling : card.previousElementSibling;
    if (!sibling || completed(card) || completed(sibling)) return;
    if (down) exerciseList.insertBefore(sibling, card);
    else exerciseList.insertBefore(card, sibling);
    saveCurrentOrder();
    move.focus({preventScroll: true});
  });

  window.Sortable?.create(queue, {
    draggable: ".queue-movable",
    // Keep edge scrolling on touch devices even with a desktop user agent.
    forceFallback: matchMedia("(pointer: coarse)").matches,
    // A quick swipe still scrolls the dialog.
    delayOnTouchOnly: true,
    delay: 150,
    animation: 150,
    ghostClass: "queue-drop",
    fallbackClass: "queue-float",
    onStart() {
      queue.dataset.dragging = "";
    },
    onEnd({oldIndex, newIndex, originalEvent}) {
      delete queue.dataset.dragging;
      // A native drop fires "drop". Escape or releasing outside only fires "dragend".
      const canceled = originalEvent.type === "dragend" || originalEvent.type === "touchcancel";
      if (!canceled && oldIndex !== newIndex) {
        showOrder(Array.from(queue.children, item => queueCards.get(item)));
        saveCurrentOrder();
      }
      queue.dispatchEvent(new Event("reordered"));
    },
  });
}

initializeExerciseOrder();

function initializeRating(form) {
  const status = form.querySelector("[aria-live]");
  const select = form.elements.rating;
  select.addEventListener("change", () => (status.textContent = "Unsaved"));
  form.addEventListener("submit", event => {
    event.preventDefault();
    submit(select.value);
  });
  corrections.set(form, submit);

  async function submit(value) {
    if (select.disabled) return;
    const data = new FormData(form);
    data.set("rating", value);
    // At least one of the efforts this rating describes must survive Undo.
    const card = form.closest("[data-exercise-card]");
    for (const row of card.querySelectorAll("[data-set-url][data-completed]")) {
      data.append("effort_id", row.dataset.setUrl.split("/").pop());
    }
    if (card.querySelector("[data-saved-measurements]")) {
      data.append("effort_id", card.dataset.selectionId || card.dataset.exerciseId);
    }
    if (!data.has("effort_id")) {
      status.textContent = "Log this exercise in an active session first.";
      return;
    }
    const button = form.querySelector("button");
    button.disabled = select.disabled = true;
    try {
      const response = await fetch(form.action, {method: "POST", body: data});
      if (response.status === 409) {
        status.textContent = "This result changed. Refresh the session before rating.";
        return;
      }
      if (!response.ok) throw new Error();
      const {rating} = await response.json();
      select.value = rating ?? "";
      for (const option of select.options) option.defaultSelected = option.selected;
      status.textContent = rating === null ? "Rating cleared" : "Rating saved";
      return true;
    } catch {
      status.textContent = "Could not save rating. Try again.";
    } finally {
      button.disabled = select.disabled = false;
      form.dispatchEvent(new Event("rating-settled"));
    }
  }
}

// Keep sibling editors and their timers alive when the server assigns a
// new set URL or cardio selection after an undo.
function reopenResult(page, card, row) {
  const fresh = page.getElementById(card.id);
  const position = [...card.querySelectorAll(setRowSelector)].indexOf(row);
  const restored = position < 0
    ? fresh.querySelector(cardioFormSelector)
    : fresh.querySelectorAll(setRowSelector)[position];
  if (!restored || restored.hasAttribute("data-completed")) throw new Error("Result changed");
  const next = fresh.nextElementSibling;
  const rating = card.querySelector("[data-discomfort]");
  if (rating && fresh.querySelector("[data-set-url][data-completed]")) {
    fresh.querySelector("[data-discomfort]").replaceWith(rating);
  } else if (rating) {
    initializeRating(fresh.querySelector("[data-discomfort]"));
  }
  for (const other of card.querySelectorAll(setRowSelector)) {
    if (other === row) continue;
    const replacement = page.getElementById(other.id);
    const partial = other.querySelector("[data-partial]");
    if (partial) partial.hidden = replacement.querySelector("[data-partial]").hidden;
    replacement.replaceWith(other);
  }
  for (const field of restored.querySelectorAll("input[name], textarea[name]")) {
    const saved = row.querySelector('[name="' + field.name + '"]');
    if (saved && field.type !== "hidden") field.value = saved.value;
  }
  card.removeAttribute("data-completed");
  delete card.dataset.completionIndex;
  if (fresh.dataset.selectionId) card.dataset.selectionId = fresh.dataset.selectionId;
  card.replaceChildren(...fresh.childNodes);
  exerciseList.insertBefore(card, next ? document.getElementById(next.id) : null);
  initializeExercise(card, restored);
  exerciseList.dispatchEvent(new Event("exercise-reopened"));
  return restored;
}

function initializeLastResult(undo, jump, reviewResult, lastResultText) {
  const bar = document.getElementById("saved-bar");
  const edit = document.getElementById("last-result");
  const status = document.getElementById("undo-status");
  let latest;
  let lastRevision = Number(exerciseList.dataset.resultRevision);
  function show(row, undoId) {
    const card = row.closest("[data-exercise-card]");
    const payload = {
      selection_id: card.dataset.selectionId,
      result_id: row.dataset.setUrl?.split("/").pop() ?? card.dataset.exerciseId,
      previous_index: exerciseCards().indexOf(card),
    };
    if (payload.result_id !== undoId) return;
    latest = {row, card, payload};
    edit.querySelector("span").textContent = lastResultText(row, sessionTime);
    edit.onclick = () => reviewResult(card, row);
    status.textContent = "";
    bar.hidden = false;
  }

  // Resume only the server's eligible result. A correction can retain the
  // latest completion time while invalidating Undo.
  const initial = exerciseList.dataset.undoResult;
  if (initial) {
    const row = document.getElementById("set-" + initial) ??
      document.getElementById("exercise-" + initial)?.querySelector(cardioFormSelector);
    if (row?.hasAttribute("data-completed")) show(row, initial);
  }
  exerciseList.addEventListener("result-saved", ({target: row, detail: {revision, undoId}}) => {
    if (revision < lastRevision) return;
    lastRevision = revision;
    if (!undoId || undoId !== latest?.payload.result_id) bar.hidden = true;
    if (undoId) show(row, undoId);
  });
  undo.onclick = async () => {
    const {card, row, payload} = latest;
    undo.disabled = true;
    const session = bar.closest(".session-layout");
    session.inert = true;
    status.textContent = "Undoing…";
    try {
      const response = await fetch(undo.dataset.undoUrl, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error("Undo rejected");
      const page = new DOMParser().parseFromString(await response.text(), "text/html");
      lastRevision = Math.max(lastRevision, Number(page.getElementById("exercise-list").dataset.resultRevision));
      const restored = reopenResult(page, card, row);
      if (latest.row === row) bar.hidden = true;
      status.textContent = "";
      session.inert = false;
      jump(card, restored);
    } catch {
      status.textContent = "Could not undo this result. Refresh to check the latest saved work.";
    } finally {
      session.inert = false;
      undo.disabled = false;
    }
  };
}

export function initializeTraining({resultReview, lastResultText}) {
  const dock = document.querySelector(".session-dock");
  const next = document.getElementById("up-next");
  const log = document.getElementById("log-effort");
  const order = document.getElementById("session-order");
  const progress = document.getElementById("session-progress");
  const effortSelector = "[data-set-url], [data-cardio-url], [data-read-only-cardio], [data-pending-choice]";
  const finish = document.getElementById("finish-form");
  const timerReview = document.querySelector("[data-unfinished]");
  initializeSteps();
  initializeHoldPreferences();
  initializeRest();
  let selected;

  const summary = document.getElementById("all-logged");
  const back = document.getElementById("return-to-review");
  const reviewResult = resultReview(corrections, card => {
    if (!summary.hidden) {
      refreshTotals();
      updateSummaryItem(card);
    }
    updateAction();
  });
  const undo = document.getElementById("undo-result");
  initializeLastResult(undo, jump, reviewResult, lastResultText);
  let correcting = false;

  function refreshTotals() {
    // Read accepted values only. A draft correction may still be in the editor.
    let count = 0, holds = 0, cardioTime = 0;
    let sets, volume, distance, calories;
    const skipped = [];
    for (const card of exerciseCards()) {
      const remaining = [...card.querySelectorAll(effortSelector)].filter(unfinished);
      if (remaining.length) skipped.push(card.dataset.name + " (" + remaining.length + ")");
      const results = setCompletion(card);
      if (results.size) sets = (sets ?? 0) + [...results.values()].filter(Boolean).length;
      for (const row of card.querySelectorAll(setRowSelector + "[data-completed]")) {
        const weight = row.querySelector("[name=weight_kg]").defaultValue;
        const reps = row.querySelector("[name=reps_completed]")?.defaultValue;
        if (weight !== "" && reps != null && reps !== "") volume = (volume ?? 0) + Number(weight) * Number(reps);
        holds += Number(row.querySelector("[name=duration_seconds]")?.defaultValue || 0);
        count++;
      }
      const form = card.querySelector("[data-saved-measurements]");
      if (!form) continue;
      const saved = JSON.parse(form.dataset.savedMeasurements);
      cardioTime += saved.duration;
      const unit = form.dataset.distanceUnit;
      if (saved.distance != null && (unit === "km" || unit === "m")) {
        distance = (distance ?? 0) + saved.distance / (unit === "m" ? 1000 : 1);
      }
      if (saved.calories != null) calories = (calories ?? 0) + saved.calories;
      count++;
    }
    function display(metric, value, unit = "") {
      for (const field of document.querySelectorAll(".session-stats [data-" + metric + "]")) {
        field.parentElement.hidden = value == null;
        if (value != null) field.textContent = value.toLocaleString("en-US", {maximumFractionDigits: metric === "volume" ? 9 : 3}) + unit;
      }
    }
    display("total-sets", sets);
    display("volume", volume, " kg");
    display("holds", holds ? sessionTime(holds) : null);
    display("cardio-time", cardioTime ? sessionTime(cardioTime) : null);
    display("distance", distance, " km");
    display("calories", calories, " kcal");
    for (const label of document.querySelectorAll("[data-results]")) {
      label.textContent = count + (count === 1 ? " saved result" : " saved results");
    }
    const pending = review.querySelector("[data-skipped]");
    pending.hidden = !skipped.length;
    pending.querySelector("span").textContent = skipped.length +
      (skipped.length === 1 ? " exercise" : " exercises") +
      " unfinished. " + (count ? "Skipped work stays out of your totals."
        : "An empty session won’t count toward your weekly goal.");
    pending.querySelector("p").textContent = skipped.join(", ");
    const dirty = [...exerciseList.querySelectorAll("input[name], textarea[name]")].some(
      input => input.type !== "hidden" && (input.validity.badInput || input.value !== input.defaultValue)
    );
    const ratingDirty = [...exerciseList.querySelectorAll("[data-discomfort] select")].some(
      select => select.value !== (select.querySelector("[selected]")?.value ?? "")
    );
    const paused = exerciseList.querySelector('[data-state="paused"]');
    review.querySelector("[data-unsaved]").textContent = dirty || paused || ratingDirty
      ? "Unsaved values and paused timers will be discarded." : "";
    if (!review.classList.contains("notes-only")) {
      document.getElementById("finish-heading").textContent = skipped.length ? "Finish early?" : "Finish workout?";
    }
    if (timerReview) timerReview.textContent = "Exercises with unfinished work: " + skipped.length + ".";
    updateTimer();
  }

  const summaryItems = new WeakMap();
  function updateSummaryItem(card) {
    const entry = summaryItems.get(card);
    const sets = setCompletion(card).size;
    const duration = card.querySelector("[data-saved-measurements]")?.dataset.savedMeasurements;
    entry.querySelector("small").textContent = sets ? sets + (sets === 1 ? " set" : " sets") :
      duration ? sessionTime(JSON.parse(duration).duration) : "Cardio";
  }

  function showSummary(cards) {
    const list = document.getElementById("logged-exercises");
    const template = document.getElementById("logged-entry");
    list.replaceChildren(...cards.map(card => {
      const entry = template.content.firstElementChild.cloneNode(true);
      entry.querySelector("b").textContent = card.dataset.name;
      entry.setAttribute("aria-label", "Review " + card.dataset.name);
      entry.setAttribute("aria-haspopup", "dialog");
      entry.onclick = () => reviewResult(card);
      summaryItems.set(card, entry);
      updateSummaryItem(card);
      return entry;
    }));
    refreshTotals();
  }

  function returnToReview() {
    correcting = false;
    update();
    scrollToStart();
    summary.focus({preventScroll:true});
  }

  let active;
  const dialog = document.getElementById("order-dialog");
  const lineup = document.getElementById("session-lineup");
  const reorder = document.getElementById("reorder");
  const review = document.getElementById("session-end");
  const notes = document.getElementById("session-notes");
  function openReview(notesOnly = false) {
    if (!notesOnly && headerFinish.hasAttribute("aria-disabled")) return;
    review.classList.toggle("notes-only", notesOnly);
    review.querySelector("[data-skipped]").open = false;
    for (const panel of review.querySelectorAll("[data-review-summary]")) panel.hidden = notesOnly;
    review.querySelector("[data-notes-done]").hidden = !notesOnly;
    if (notesOnly) document.getElementById("finish-heading").textContent = "Workout notes";
    refreshTotals();
    review.showModal();
    if (notesOnly) notes.focus();
  }
  const headerFinish = finish.querySelector("[data-review]");
  function bindReview() {
    headerFinish.onclick = () => openReview();
    back.onclick = () => returnToReview();
    finish.addEventListener("submit", () => review.close());
  }
  bindReview();
  function bindTrainingMenu() {
    for (const button of document.querySelectorAll("[data-training-dialog] [data-dismiss]")) {
      button.onclick = () => button.closest("dialog").close();
    }
    dock.querySelector(".order-link").onclick = () => openOrder();
    const options = document.getElementById("workout-options");
    const openOptions = document.querySelector('[aria-controls="workout-options"]');
    openOptions.disabled = false;
    openOptions.onclick = () => {
      options.querySelector('[data-option="notes"] small').textContent = notes.value.trim() || "Add a note for this session";
      options.showModal();
    };
    options.addEventListener("click", event => {
      const action = event.target.closest("[data-option]")?.dataset.option;
      if (!action) return;
      options.close();
      if (action === "order") openOrder(true);
      if (action === "notes") openReview(true);
      if (action === "preferences") document.getElementById("training-preferences").showModal();
      if (action === "discard") {
        refreshTotals();
        document.getElementById("discard-workout").showModal();
      }
    });
    setReordering(false);
    reorder.onclick = () => {
      if (!dialog.open) openOrder(true);
      else if (reorder.getAttribute("aria-pressed") === "true") dialog.close();
      else setReordering(true);
    };
    dialog.addEventListener("close", () => {
      if (dialog.open) return;
      document.querySelector(".queue-home").append(lineup);
      setReordering(false);
      reorder.setAttribute("aria-haspopup", "dialog");
      if (fromSidebar && !exerciseList.contains(document.activeElement)) reorder.focus({preventScroll:true});
    });
  }
  bindTrainingMenu();
  let fromSidebar = false;
  function openOrder(reordering = false) {
    fromSidebar = document.activeElement === reorder;
    setReordering(reordering);
    reorder.removeAttribute("aria-haspopup");
    dialog.append(lineup);
    dialog.showModal();
  }
  function setReordering(enabled) {
    document.getElementById("order-help").textContent = enabled
      ? "Applies to this session only."
      : "Select an exercise to jump to it.";
    reorder.setAttribute("aria-pressed", String(enabled));
    reorder.replaceChildren(sessionIcon(enabled ? "check" : "swap"), enabled ? "Done" : "Reorder");
    reorder.setAttribute("aria-label", reorder.textContent);
    if (order.childElementCount) renderQueue(exerciseCards());
  }
  const completed = row => row.hasAttribute("data-completed");
  const unfinished = row => !completed(row);
  const runningTimer = () => exerciseList.querySelector('[data-state=running]:not([hidden])');
  const number = value => String(value).padStart(2, "0");

  function scrollToStart() {
    document.querySelector(".log-scroll").scrollTop = 0;
    window.scrollTo(0, 0);
  }

  function jump(card, effort = null) {
    dialog.close();
    correcting = true;
    active = card;
    selected = effort;
    update();
    card.tabIndex = -1;
    card.focus({preventScroll: true});
    scrollToStart();
  }

  function setCompletion(card) {
    const sets = new Map();
    for (const row of card.querySelectorAll(setRowSelector)) {
      const key = row.dataset.setNumber;
      sets.set(key, (sets.get(key) ?? true) && completed(row));
    }
    return sets;
  }

  function queueItem(card, index, cards) {
    const item = document.createElement("li");
    queueCards.set(item, card);
    const sets = setCompletion(card);
    const link = document.createElement("a");
    link.href = "#" + card.id;
    link.draggable = false;
    if (active === card && !completed(card)) link.setAttribute("aria-current", "step");
    link.setAttribute("aria-label", "Jump to " + card.dataset.name);
    link.addEventListener("click", event => {
      event.preventDefault();
      jump(card);
    });
    const badge = document.createElement("span");
    if (completed(card)) {
      item.className = "queue-complete";
      if (!index || !completed(cards[index - 1])) {
        const heading = document.createElement("h3");
        heading.textContent = "Completed";
        item.append(heading);
      }
      badge.append(sessionIcon("checkCircle"));
    } else {
      badge.textContent = number(index + 1);
    }
    const title = document.createElement("b");
    title.textContent = card.dataset.name;
    const subtitle = document.createElement("small");
    if (card.querySelector("[data-state=running]:not([hidden])")) {
      subtitle.textContent = "Timer running";
    } else if (sets.size) {
      const bothSides = card.querySelector("[data-side=left]") && card.querySelector("[data-side=right]");
      const saved = [...sets.values()].filter(Boolean).length;
      subtitle.textContent = saved + " / " + sets.size + " sets" + (bothSides ? " · Each side" : "");
    } else {
      subtitle.textContent = completed(card) ? "Completed" : card.querySelector(".live-move").dataset.queueInfo;
    }
    title.append(subtitle);
    link.append(badge, title);
    item.append(link);
    if (unfinished(card) && reorder.getAttribute("aria-pressed") === "true") {
      item.className = "queue-movable";
      link.title = "Drag to reorder";
      for (const direction of ["up", "down"]) {
        const neighbor = cards[index + (direction === "up" ? -1 : 1)];
        if (!neighbor || completed(neighbor)) continue;
        const move = document.createElement("button");
        move.type = "button";
        move.dataset.move = direction;
        move.setAttribute("aria-label", "Move " + card.dataset.name + " " + direction);
        move.append(sessionIcon("down"));
        item.append(move);
      }
    } else {
      link.append(sessionIcon(active === card ? "play" : "next"));
    }
    return item;
  }

  function renderQueue(cards) {
    if (order.hasAttribute("data-dragging")) return;
    const focused = document.activeElement;
    const card = queueCards.get(focused.closest("li"));
    const items = cards.map(queueItem);
    order.replaceChildren(...items);
    if (!card) return;
    const item = items[cards.indexOf(card)];
    const direction = focused.dataset.move;
    const move = direction && (item.querySelector(`[data-move="${direction}"]`) || item.querySelector("[data-move]"));
    const target = move || item.querySelector("a");
    target.focus({preventScroll: true});
    target.scrollIntoView({block: "nearest", inline: "nearest"});
  }

  function update() {
    const cards = exerciseCards();
    const efforts = Array.from(exerciseList.querySelectorAll(effortSelector));
    const remaining = efforts.filter(unfinished);
    progress.max = efforts.length || 1;
    progress.value = efforts.length - remaining.length;
    // The final reply can mark a card complete before an earlier set response arrives.
    const saving = exerciseList.querySelector('[aria-disabled="true"], [data-discomfort] select:disabled');
    const waitingForTotals = Boolean(saving || undo.disabled);
    document.querySelector('[data-option="discard"]').disabled = waitingForTotals;
    // Keep Finish focusable for keyboard users while waiting for accepted totals.
    headerFinish.disabled = false;
    if (waitingForTotals) headerFinish.setAttribute("aria-disabled", "true");
    else headerFinish.removeAttribute("aria-disabled");
    const allDone = cards.length > 0 && cards.every(completed) && !remaining.length;
    const pending = saving && summary.hidden;
    const reviewing = allDone && !correcting && !pending;
    const justCompleted = reviewing && summary.hidden;
    summary.hidden = !reviewing;
    back.hidden = !allDone || reviewing || pending;
    exerciseList.hidden = reviewing;
    if (justCompleted) {
      exerciseList.dispatchEvent(new Event("training-complete"));
      showSummary(cards);
      if (!document.querySelector("dialog[open]")) summary.focus({preventScroll: true});
    }
    if (review.open) refreshTotals();
    active ??= cards.find(unfinished) || cards[0];
    if (!active?.contains(selected)) {
      const rows = efforts.filter(row => active?.contains(row));
      selected = rows.find(unfinished) || rows[0];
    }
    // Number completed exercises first, even though the queue locks them at the end.
    const done = cards.filter(completed);
    [...done, ...cards.filter(unfinished)].forEach((card, index) => {
      card.hidden = card !== active;
      card.querySelector(".exercise-count").textContent =
        "Exercise " + number(index + 1) + " / " + number(cards.length);
    });
    for (const row of efforts) row.hidden = row !== selected;
    renderQueue(cards);
    lineup.querySelector("h2 span").textContent = done.length + "/" + cards.length;
    for (const link of exerciseList.querySelectorAll(".set-strip button")) {
      const row = document.getElementById(link.getAttribute("aria-controls"));
      if (row === selected) link.setAttribute("aria-current", "step");
      else link.removeAttribute("aria-current");
      link.toggleAttribute("data-done", completed(row));
      link.setAttribute("aria-label", "Go to set " + link.textContent.trim() +
        (completed(row) ? ", completed" : ""));
    }
    showUpcoming(cards);
    updateAction();
    dock.hidden = false;
  }

  function showUpcoming(cards) {
    const index = cards.indexOf(active);
    const upcoming = cards.slice(index + 1).find(unfinished) || cards.slice(0, index).find(unfinished);
    next.hidden = !upcoming;
    if (upcoming) {
      const name = document.createElement("b");
      name.textContent = upcoming.dataset.name;
      const label = document.createElement("span");
      label.append("Up next", name);
      next.replaceChildren(label, sessionIcon("next"));
      const anatomy = upcoming.querySelector(".live-anatomy");
      next.prepend(anatomy ? anatomy.cloneNode(true) : sessionIcon("swap"));
      next.onclick = () => jump(upcoming);
    }
    const resume = document.getElementById("running-effort");
    const running = runningTimer();
    const timedCard = running?.closest("[data-exercise-card]");
    const timedRow = running?.closest(setRowSelector) || timedCard?.querySelector(cardioFormSelector);
    resume.hidden = !running || timedRow === selected;
    if (!resume.hidden) {
      resume.replaceChildren(sessionIcon("timer"), "Timer running · " + timedCard.dataset.name);
      resume.onclick = () => jump(timedCard, timedRow);
    }
  }

  function updateAction() {
    if (!summary.hidden) {
      log.replaceChildren(sessionIcon("check"), "Finish workout");
      if (headerFinish.hasAttribute("aria-disabled")) log.setAttribute("aria-disabled", "true");
      else log.removeAttribute("aria-disabled");
      log.removeAttribute("aria-label");
      return;
    }
    const action = selected?.querySelector("[data-set-action], [data-cardio-action]");
    const side = selected?.dataset.side;
    let label = !selected || selected.hasAttribute("data-read-only-cardio") ? "Review" :
      !action ? (next.hidden ? "Choose" : "Decide later") :
      action.hidden ? "Review" :
      action.disabled ? (selected.querySelector("[data-state=running]") ? "Stop & review" : "Show hold") :
      completed(selected) || action.textContent === "Retry" ? (action.getAttribute("aria-label") || action.textContent.trim()) :
      selected.matches(setRowSelector) ? "Log set " + selected.dataset.setNumber :
      "Save effort";
    if (side) label += " · " + side;
    const icon = !action ? "arrow" : action.disabled ? "stop" : label.startsWith("Edit") ? "pen" : "check";
    log.replaceChildren(sessionIcon(icon), label);
    log.setAttribute("aria-label", label);
    if (action?.getAttribute("aria-disabled") === "true") log.setAttribute("aria-disabled", "true");
    else log.removeAttribute("aria-disabled");
  }

  function bindLoggingDock() {
    exerciseList.addEventListener("click", event => {
      const link = event.target.closest(".set-strip button");
      if (!link) return;
      selected = document.getElementById(link.getAttribute("aria-controls"));
      update();
    });
    exerciseList.addEventListener("hold-state", event => {
      // A paused hold may follow the running cardio timer in the same snapshot.
      // Cardio controls are outside the selected form.
      if (event.detail === "running" || (event.detail === "paused" && !runningTimer())) {
        active = event.target.closest("[data-exercise-card]");
        selected = event.target;
      }
      update();
    });
    exerciseList.addEventListener("cardio-running", event => {
      active = event.target;
      selected = active.querySelector(cardioFormSelector);
      update();
    });
    log.addEventListener("click", event => {
      if (event.detail > 1) return;
      const button = selected?.querySelector("[data-set-action], [data-cardio-action]");
      if (log.hasAttribute("aria-disabled")) return;
      if (!summary.hidden || !selected || button?.hidden) return openReview();
      if (selected.hasAttribute("data-read-only-cardio")) return openReview();
      if (!button && !next.hidden) return next.click();
      if (!button) return selected.querySelector("button")?.focus();
      if (button.disabled) {
        const stop = selected.querySelector("[data-state=running] [data-timer-action=stop]");
        if (stop) {
          stop.focus();
          stop.click();
        } else {
          selected.querySelector("[data-timer-action]:not([hidden])")?.focus();
        }
        return;
      }
      button.click();
      updateAction();
    });
  }
  bindLoggingDock();

  function followActiveExercise() {
    order.addEventListener("reordered", update);
    new MutationObserver(update).observe(exerciseList, {childList: true});
    const changes = new MutationObserver(records => {
      if (records.some(record => record.target === selected &&
          record.attributeName === "data-completed" && record.oldValue === null)) {
        const focused = document.activeElement;
        const follow = focused === log || focused === document.body || active.contains(focused);
        correcting = false;
        if (completed(active)) {
          active = exerciseCards().find(unfinished) || active;
          active.tabIndex = -1;
          active.hidden = false;
          if (follow) active.focus({preventScroll:true});
        }
        selected = null;
        if (follow) scrollToStart();
      }
      update();
    });
    changes.observe(undo, {attributeFilter: ["disabled"]});
    changes.observe(exerciseList, {
      subtree: true, attributeOldValue: true,
      attributeFilter: ["data-completed", "data-exercise-id", "aria-disabled", "disabled", "data-state"],
    });
    update();
  }
  followActiveExercise();
}


function initializeSteps() {
  const form = document.getElementById("weight-step");
  const select = form.elements.grams;
  let grams = Number(select.querySelector("[selected]").value);
  const status = form.querySelector("[role=status]");
  select.addEventListener("change", () => status.textContent = "Unsaved");
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const body = new FormData(form);
    const button = form.querySelector("button");
    button.disabled = select.disabled = true;
    try {
      const response = await fetch(form.action, {
        method: "POST", body, headers: {Accept: "application/json"},
      });
      if (!response.ok) throw new Error();
      grams = (await response.json()).grams;
      document.querySelector("[data-increment]").textContent = grams / 1000;
      status.textContent = "Increment saved";
    } catch {
      status.textContent = "Could not save increment. Try again.";
    } finally {
      button.disabled = select.disabled = false;
    }
  });

  document.addEventListener("click", event => {
    const button = event.target.closest("[data-adjust]");
    if (!button) return;
    const field = button.parentElement.querySelector("input");
    if (field.disabled || field.readOnly || field.validity.badInput) return;
    const step = field.name === "weight_kg" ? grams / 1000 : 1;
    const value = Number(field.value || field.dataset.suggestion || 0);
    const adjusted = value + step * Number(button.dataset.adjust);
    field.value = Math.max(Number(field.min), Number(adjusted.toFixed(10)));
    field.dispatchEvent(new Event("input", {bubbles: true}));
  });
}

function initializeRest() {
  const bar = document.getElementById("rest-actions");
  let active;
  let key;
  let until;

  function tick() {
    const seconds = Math.ceil((until - Date.now()) / 1000);
    bar.hidden = !(seconds > 0);
    if (!bar.hidden) {
      const duration = Math.max(1, (until - Date.parse(active.dataset.saved)) / 1000);
      bar.querySelector("b").textContent = sessionTime(seconds);
      bar.querySelector("i").style.width = Math.min(100, 100 * seconds / duration) + "%";
    }
  }

  function start(rest) {
    if (active && Date.parse(active.dataset.saved) >= Date.parse(rest.dataset.saved)) return;
    active = rest;
    key = "rest:" + rest.closest(setRowSelector).id + ":" + rest.dataset.saved;
    until = Date.parse(rest.dataset.saved) + Number(rest.dataset.rest) * 1000;
    try {
      const override = sessionStorage.getItem(key);
      if (override !== null) until = Number(override);
    } catch { /* Continue without storage. */ }
    tick();
  }

  function adjust(deadline) {
    until = deadline;
    try {
      sessionStorage.setItem(key, String(until));
    } catch { /* Continue without storage. */ }
    tick();
  }

  function endRest() {
    if (active && !bar.hidden) adjust(0);
  }
  exerciseList.addEventListener("training-complete", endRest);
  exerciseList.addEventListener("exercise-reopened", endRest);
  bar.querySelector("[data-extend]").addEventListener("click", () => adjust(until + 30000));
  bar.querySelector("[data-skip]").addEventListener("click", () => adjust(0));
  for (const rest of exerciseList.querySelectorAll("[data-rest][data-saved]:not([data-saved=''])")) start(rest);
  exerciseList.addEventListener("hold-completed", event => {
    const rest = event.target.querySelector("[data-rest]");
    if (rest && event.detail) {
      rest.dataset.saved = event.detail + "Z";
      start(rest);
    }
  }, true);
  setInterval(() => {
    if (!active || bar.hidden) return;
    tick();
    if (bar.hidden) document.dispatchEvent(new Event("rest-ended"));
  }, 500);
}

function initializeHoldPreferences() {
  const form = document.getElementById("hold-preferences");
  const status = form.querySelector("[role=status]");
  let enabled = form.elements.cues.defaultChecked;
  let audio;
  function enableAudio() {
    try {
      audio ??= new AudioContext();
      if (audio.state === "suspended") void audio.resume().catch(() => {});
    } catch {
      // Audio may be unavailable even when vibration works.
    }
  }

  function cue(targetReached) {
    if (!enabled) return;
    try {
      navigator.vibrate?.(targetReached ? [120, 80, 120] : 120);
    } catch {
      // Some mobile browsers restrict haptics.
    }
    if (!audio || audio.state !== "running") return;
    const tone = audio.createOscillator();
    const gain = audio.createGain();
    tone.frequency.value = targetReached ? 880 : 550;
    gain.gain.value = 0.12;
    gain.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.35);
    tone.connect(gain).connect(audio.destination);
    tone.start();
    tone.stop(audio.currentTime + 0.35);
  }

  document.addEventListener("hold-cue", event => cue(event.detail));
  document.addEventListener("rest-ended", () => cue(true));
  document.addEventListener("click", () => {
    if (enabled) enableAudio();
  });
  form.addEventListener("change", () => status.textContent = "Unsaved");
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (form.elements.cues.checked) enableAudio();
    const body = new FormData(form);
    for (const control of form.elements) control.disabled = true;
    try {
      const response = await fetch(form.action, {
        method: "POST", body, headers: {Accept: "application/json"},
      });
      if (!response.ok) throw new Error();
      const saved = await response.json();
      enabled = saved.cues;
      document.querySelector("[data-preparation-time]").textContent = saved.seconds;
      for (const field of exerciseList.querySelectorAll("[data-preparation]")) {
        const useDefault = field.value === field.defaultValue;
        field.defaultValue = saved.seconds;
        if (useDefault) field.value = saved.seconds;
      }
      status.textContent = "Timer settings saved";
    } catch {
      status.textContent = "Could not save timer settings. Try again.";
    } finally {
      for (const control of form.elements) control.disabled = false;
    }
  });
}

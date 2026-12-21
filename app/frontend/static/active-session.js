const timer = document.getElementById("elapsed-time");
const startedAt = new Date(timer.dataset.startedAt);

function updateTimer() {
  const elapsed = Math.floor((Date.now() - startedAt) / 1000);
  const minutes = Math.floor(elapsed / 60);
  const seconds = elapsed % 60;
  timer.textContent = `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}

updateTimer();
setInterval(updateTimer, 1000);

const exerciseList = document.getElementById("exercise-list");
const setRowSelector = "[data-set-url]";
const cardioFormSelector = "[data-cardio-url]";

function initializeSetRow(row) {
  const button = row.querySelector("[data-set-action]");
  const fields = row.querySelectorAll("input[name]");
  const status = row.querySelector('[role="status"]');
  if (row.querySelector("[data-hold-timer]")) row.dispatchEvent(new Event("hold-ready", { bubbles: true }));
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

  button.addEventListener("click", async () => {
    if (pending || action === "finished") return;

    if (action === "edit") {
      action = "save";
      labelAction("Save");
      status.textContent = "";
      setDisabled(false);
      fields[0].focus();
      return;
    }

    const logging = action === "log";
    const draft = row.querySelector("[data-review-seconds]");
    if (logging && draft && !window.confirm(
      `The hold changed to ${draft.dataset.reviewSeconds} seconds. Save your entry of ${draft.value} seconds instead?`,
    )) return;
    const form = new FormData();
    const revision = row.querySelector("[data-timer-revision]")?.dataset.timerRevision;
    if (revision) form.set("timer_revision", revision);
    for (const field of fields) {
      const value = field.value || (logging ? field.dataset.suggestion : "");
      if (value) form.append(field.name, value);
    }
    pending = true;
    setDisabled(true);
    // Keep focus on the action while the pending guard prevents resubmission.
    button.setAttribute("aria-disabled", "true");
    status.textContent = "Saving…";

    let saved;
    let finished;
    let completionIndex;
    try {
      const endpoint = logging ? "log" : "edit";
      const response = await fetch(`${row.dataset.setUrl}/${endpoint}`, {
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
      setDisabled(false);
      button.removeAttribute("aria-disabled");
      labelAction("Retry");
      status.textContent = "Could not save this set. Try again.";
      return;
    } finally {
      pending = false;
    }

    for (const field of fields) {
      field.value = saved[field.name] ?? "";
      if (saved.completed && field.type === "number") {
        field.removeAttribute("placeholder");
      }
    }
    row.toggleAttribute("data-completed", saved.completed);
    if (saved.completed) row.closest("[data-exercise-card]")?.querySelector("[data-resistance]")?.remove();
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
    if (logging && saved.completed) {
      row.dispatchEvent(new CustomEvent("hold-completed", {detail: saved.completed_at}));
      moveCompletedExercise(row, completionIndex);
    }
  });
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
  markCompletedExercise(exercise);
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
  list.replaceChildren();
  for (const row of saved.rows) {
    const item = document.createElement("div");
    const label = document.createElement("dt");
    const value = document.createElement("dd");
    label.className = "text-faint";
    label.textContent = row.label;
    value.textContent = row.display;
    item.append(label, value);
    list.append(item);
  }
  recorded.querySelector("[data-cardio-notes]").textContent = saved.notes ?? "";
  recorded.hidden = false;
}

function initializeCardioForm(form) {
  const button = form.querySelector("[data-cardio-action]");
  const fields = form.querySelector("[data-cardio-fields]");
  const status = form.querySelector('[role="status"]');
  let pending = false;

  button.addEventListener("click", (event) => {
    if (button.type !== "button" || pending) return;
    event.preventDefault();
    fields.hidden = false;
    button.type = "submit";
    button.textContent = "Save result";
    status.textContent = "";
    form.elements.duration.focus();
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (pending || fields.hidden) return;
    const editing = form.hasAttribute("data-completed");
    const body = new FormData(form);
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
      for (const input of fields.querySelectorAll("input")) {
        input.value = saved.measurements[input.name] ?? "";
      }
      form.elements.duration.value = saved.rows[0].display;
      form.elements.notes.value = saved.notes ?? "";
      showCardioResult(form, saved);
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
      if (!editing) moveCompletedExercise(form, savedCompletionIndex(response));
    } catch {
      status.textContent = "Could not save this result. Try again.";
    } finally {
      pending = false;
      fields.inert = false;
      button.removeAttribute("aria-disabled");
    }
  });
}

function markCompletedExercise(exercise) {
  exercise.setAttribute("data-completed", "");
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
  if (body.has("previous_id") &&
      (revision || Array.from(inputs).some(input => input.value || input.validity.badInput)) &&
      !window.confirm("Discard unsaved input and any timer for this exercise?")) return;
  const status = form.querySelector('[role="status"]');
  fields.setAttribute("aria-disabled", "true");
  const actions = card.querySelectorAll(
    "[data-timer-action], [data-cardio-action], [data-set-action]",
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

function initializeExercise(card) {
  const choice = card.querySelector("[data-pending-choice]");
  if (choice) {
    choice.addEventListener("submit", chooseExercise);
    return;
  }
  card.querySelector("[data-switch-choice]")?.addEventListener("submit", chooseExercise);
  const rating = card.querySelector("[data-discomfort]");
  if (rating) initializeRating(rating);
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
  for (const row of card.querySelectorAll(setRowSelector)) initializeSetRow(row);
  const form = card.querySelector(cardioFormSelector);
  if (form) {
    initializeCardioForm(form);
    form.dispatchEvent(new Event("cardio-ready", { bubbles: true }));
  }
  if (card.hasAttribute("data-completion-index")) markCompletedExercise(card);
}

const exerciseCards = () =>
  Array.from(exerciseList.querySelectorAll("[data-exercise-card]"));
exerciseCards().forEach(initializeExercise);

const queueCards = new WeakMap();

function initializeExerciseOrder() {
  const status = document.getElementById("exercise-order-status");
  const completed = (card) => card.hasAttribute("data-completed");
  const unfinished = (cards) => cards.filter((card) => !completed(card));
  const pending = [];
  let confirmed = unfinished(exerciseCards());
  let dragging = false;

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

  async function finishDrag() {
    dragging = false;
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
        // Sortable previews the next move in the list before the drop.
        if (pending.length === 1 && !dragging) {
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
    if (!move || dragging) return;
    const card = queueCards.get(move.closest("li"));
    const down = move.dataset.move === "down";
    const sibling = down ? card.nextElementSibling : card.previousElementSibling;
    if (!sibling || completed(card) || completed(sibling)) return;
    if (down) exerciseList.insertBefore(sibling, card);
    else exerciseList.insertBefore(card, sibling);
    finishDrag();
    document.getElementById("session-lineup").focus({preventScroll:true});
  });

  window.Sortable?.create(queue, {
    draggable: "li:has(.drag-handle)",
    handle: ".drag-handle",
    animation: 150,
    ghostClass: "opacity-40",
    onStart() {
      dragging = true;
      queue.dataset.dragging = "";
    },
    onEnd() {
      delete queue.dataset.dragging;
      showOrder(Array.from(queue.children, item => queueCards.get(item)));
      finishDrag();
      queue.dispatchEvent(new Event("reordered"));
    },
  });
}

initializeExerciseOrder();

function initializeRating(form) {
  const status = form.querySelector("[aria-live]");
  const select = form.elements.rating;
  select.addEventListener("change", () => (status.textContent = "Unsaved"));
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = new FormData(form);
    const button = form.querySelector("button");
    button.disabled = select.disabled = true;
    try {
      const response = await fetch(form.action, {method: "POST", body: data});
      if (response.status === 409) {
        status.textContent = "Log this exercise in an active session first.";
        return;
      }
      if (!response.ok) throw new Error();
      const {rating} = await response.json();
      status.textContent = rating === null ? "Rating cleared" : "Rating saved";
    } catch {
      status.textContent = "Could not save rating. Try again.";
    } finally {
      button.disabled = select.disabled = false;
    }
  });
}

function initializeTraining() {
  const dock = document.querySelector(".session-dock");
  const next = document.getElementById("up-next");
  const log = document.getElementById("log-effort");
  const order = document.getElementById("session-order");
  const progress = document.getElementById("session-progress");
  const effortSelector = "[data-set-url], [data-cardio-url], [data-pending-choice]";
  const finish = document.getElementById("finish-form");
  const timerReview = document.querySelector("[data-unfinished]");
  initializeSteps();
  initializeHoldPreferences();
  initializeRest();
  let selected;

  finish.addEventListener("submit", event => {
    const incomplete = [];
    for (const card of exerciseCards()) {
      const count = Array.from(card.querySelectorAll(effortSelector))
        .filter(row => !row.hasAttribute("data-completed")).length;
      if (count) incomplete.push(card.dataset.name + " (" + count + ")");
    }
    const review = incomplete.length ? "Unfinished: " + incomplete.join(", ") + "." : "";
    const message = "Finish workout? Keep logged results and session notes. Unsaved entries will be lost. " + review;
    if (timerReview) {
      timerReview.textContent = "Exercises with unfinished work: " + incomplete.length + ".";
      finish.dataset.review = message;
    } else if (!window.confirm(message)) {
      event.preventDefault();
    }
  }, true);

  let active;
  const dialog = document.getElementById("order-dialog");
  const lineup = document.getElementById("session-lineup");
  const reorder = document.getElementById("reorder");
  const review = document.getElementById("session-end");
  for (const button of document.querySelectorAll("[data-review]")) {
    button.addEventListener("click", () => {
      button.closest("dialog")?.close();
      review.showModal();
      document.getElementById("session-notes").focus();
    });
  }
  review.querySelector('[type=button]').addEventListener("click", () => review.close());
  dock.querySelector(".order-link").addEventListener("click", () => {
    dialog.append(lineup);
    dialog.showModal();
  });
  document.getElementById("close-order").onclick = () => dialog.close();
  dialog.addEventListener("close", () => {
    if (dialog.open) return;
    document.querySelector(".queue-home").append(lineup);
    setReordering(false);
  });
  function setReordering(enabled) {
    reorder.setAttribute("aria-pressed", String(enabled));
    reorder.textContent = enabled ? "Done" : "Reorder";
    reorder.setAttribute("aria-label", reorder.textContent);
  }
  setReordering(false);
  reorder.onclick = () => setReordering(reorder.getAttribute("aria-pressed") !== "true");
  const completed = row => row.hasAttribute("data-completed");
  const unfinished = row => !completed(row);
  const number = value => String(value).padStart(2, "0");

  function jump(card, effort = null) {
    dialog.close();
    active = card;
    selected = effort;
    update();
    card.tabIndex = -1;
    card.focus({preventScroll: true});
    window.scrollTo(0, 0);
  }

  function queueItem(card, index, cards) {
    const item = document.createElement("li");
    queueCards.set(item, card);
    const sets = new Map();
    for (const row of card.querySelectorAll(setRowSelector)) {
      const key = row.dataset.setNumber;
      sets.set(key, (sets.get(key) ?? true) && completed(row));
    }
    const link = document.createElement("a");
    link.href = "#" + card.id;
    if (active === card) link.setAttribute("aria-current", "step");
    link.setAttribute("aria-label", "Jump to " + card.dataset.name);
    link.addEventListener("click", event => {
      event.preventDefault();
      jump(card);
    });
    const badge = document.createElement("span");
    badge.textContent = completed(card) ? "✓" : number(index + 1);
    const title = document.createElement("b");
    title.textContent = card.dataset.name;
    const subtitle = document.createElement("small");
    subtitle.textContent = sets.size
      ? [...sets.values()].filter(Boolean).length + " / " + sets.size + " sets"
      : completed(card) ? "Completed" : card.querySelector(cardioFormSelector) ? "Cardio" : "Choose";
    title.append(subtitle);
    link.append(badge, title);
    item.append(link);
    if (!completed(card)) {
      const handle = document.createElement("span");
      handle.className = "drag-handle";
      handle.title = "Drag to reorder";
      handle.textContent = "⠿";
      item.append(handle);
      for (const direction of ["up", "down"]) {
        const neighbor = cards[index + (direction === "up" ? -1 : 1)];
        if (!neighbor || completed(neighbor)) continue;
        const move = document.createElement("button");
        move.type = "button";
        move.dataset.move = direction;
        move.setAttribute("aria-label", "Move " + card.dataset.name + " " + direction);
        move.textContent = direction === "up" ? "↑" : "↓";
        item.append(move);
      }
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
    const move = direction && item.querySelector(`[data-move="${direction}"]`);
    (move || item.querySelector("a")).focus({preventScroll: true});
  }

  function update() {
    const cards = exerciseCards();
    const efforts = Array.from(exerciseList.querySelectorAll(effortSelector));
    const remaining = efforts.filter(unfinished);
    progress.max = efforts.length || 1;
    progress.value = efforts.length - remaining.length;
    document.getElementById("all-logged").hidden = !cards.length || cards.some(unfinished);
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
    const index = cards.indexOf(active);
    const upcoming = cards.slice(index + 1).find(unfinished) || cards.slice(0, index).find(unfinished);
    next.hidden = !upcoming;
    if (upcoming) {
      const name = document.createElement("b");
      name.textContent = upcoming.dataset.name;
      const label = document.createElement("span");
      label.append("Up next", name);
      next.replaceChildren(label);
      const anatomy = upcoming.querySelector(".live-anatomy");
      if (anatomy) next.prepend(anatomy.cloneNode(true));
      next.onclick = () => jump(upcoming);
    }
    const resume = document.getElementById("running-effort");
    const running = exerciseList.querySelector('[data-state=running]:not([hidden])');
    const timedCard = running?.closest("[data-exercise-card]");
    const timedRow = running?.closest(setRowSelector) || timedCard?.querySelector(cardioFormSelector);
    resume.hidden = !running || timedRow === selected;
    if (!resume.hidden) {
      resume.textContent = "Timer running · " + timedCard.dataset.name;
      resume.onclick = () => jump(timedCard, timedRow);
    }
    updateAction();
    dock.hidden = false;
  }

  function updateAction() {
    const action = selected?.querySelector("[data-set-action], [data-cardio-action]");
    const side = selected?.dataset.side;
    log.textContent = !selected ? "Review" :
      !action ? (next.hidden ? "Choose" : "Decide later") :
      action.hidden ? "Review" :
      action.disabled ? (selected.querySelector("[data-state=running]") ? "Stop & review" : "Show hold") :
      completed(selected) || action.textContent === "Retry" ? (action.getAttribute("aria-label") || action.textContent.trim()) :
      selected.matches(setRowSelector) ? "Log set " + selected.dataset.setNumber :
      "Log cardio";
    if (side) log.textContent += " · " + side;
    log.setAttribute("aria-label", log.textContent);
    if (action?.getAttribute("aria-disabled") === "true") log.setAttribute("aria-disabled", "true");
    else log.removeAttribute("aria-disabled");
  }

  exerciseList.addEventListener("click", event => {
    const link = event.target.closest(".set-strip button");
    if (!link) return;
    selected = document.getElementById(link.getAttribute("aria-controls"));
    update();
  });
  exerciseList.addEventListener("hold-state", event => {
    if (event.detail === "running" || (event.detail === "paused" && !selected?.querySelector("[data-timer-action=pause]:not([hidden])"))) {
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
    if (!selected || button?.hidden) return review.showModal();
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
  order.addEventListener("reordered", update);
  new MutationObserver(update).observe(exerciseList, {childList: true});
  new MutationObserver(records => {
    if (records.some(record => record.target === selected &&
        record.attributeName === "data-completed" && record.oldValue === null)) {
      const focused = document.activeElement;
      const follow = focused === log || focused === document.body || active.contains(focused);
      if (completed(active)) {
        active = exerciseCards().find(unfinished) || active;
        active.tabIndex = -1;
        active.hidden = false;
        if (follow) active.focus({preventScroll:true});
      }
      selected = null;
      if (follow) window.scrollTo(0, 0);
    }
    update();
  }).observe(exerciseList, {
    subtree: true, attributeOldValue: true,
    attributeFilter: ["data-completed", "data-exercise-id", "aria-disabled", "data-state"],
  });
  update();
}

if (document.querySelector(".session-dock")) initializeTraining();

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
      status.textContent = "Increment saved";
    } catch {
      status.textContent = "Could not save increment. Try again.";
    } finally {
      button.disabled = select.disabled = false;
    }
  });

  exerciseList.addEventListener("click", event => {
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
    bar.hidden = active.hidden = !(seconds > 0);
    if (!bar.hidden) {
      const label = "Rest · " + Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
      bar.querySelector("span").textContent = active.textContent = label;
    }
  }

  function start(rest) {
    if (active && Date.parse(active.dataset.saved) >= Date.parse(rest.dataset.saved)) return;
    if (active) active.hidden = true;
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

const timer = document.getElementById("elapsed-time");
const startedAt = new Date(timer.dataset.startedAt);

function updateTimer() {
  const elapsed = Math.floor((Date.now() - startedAt) / 1000);
  const minutes = Math.floor(elapsed / 60);
  const seconds = elapsed % 60;
  timer.textContent = `${minutes}:${String(seconds).padStart(2, "0")}`;
}

updateTimer();
setInterval(updateTimer, 1000);

const mobileNotes = document.getElementById("mobile-session-notes");
mobileNotes.addEventListener("input", () => {
  document.getElementById("session-notes").value = mobileNotes.value;
});

const exerciseList = document.getElementById("exercise-list");
const setRowSelector = "[data-set-url]";

function initializeSetRow(row) {
  const button = row.querySelector("[data-set-action]");
  const fields = row.querySelectorAll("input[name]");
  const status = row.querySelector('[role="status"]');
  let action = row.hasAttribute("data-completed") ? "edit" : "log";
  let pending = false;

  function setDisabled(disabled) {
    for (const field of fields) field.disabled = disabled;
  }

  function labelAction(label) {
    button.textContent = label;
    button.setAttribute("aria-label", `${label} set ${row.dataset.setNumber}`);
  }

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
    const form = new FormData();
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
    try {
      const endpoint = logging ? "log" : "edit";
      const response = await fetch(`${row.dataset.setUrl}/${endpoint}`, {
        method: "POST",
        body: form,
      });
      finished = !logging && response.status === 409;
      if (!response.ok && !finished) throw new Error("Set save rejected");
      saved = await response.json();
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
    row.classList.toggle("bg-elevated", saved.completed);
    row.classList.toggle("opacity-60", saved.completed);
    if (finished) {
      action = "finished";
      button.hidden = true;
      status.textContent = "Session finished. Showing saved values.";
      return;
    }

    action = "edit";
    labelAction("Edit");
    button.removeAttribute("aria-disabled");
    status.textContent = "Saved.";
    if (logging && saved.completed) {
      const exercise = row.closest("[data-exercise-card]");
      const restoreActionFocus = document.activeElement === button;
      markCompletedExercise(exercise);
      if (exercise.hasAttribute("data-completed")) {
        exerciseList.appendChild(exercise);
        lastSavedOrder = exerciseCards().map((card) => card.dataset.exerciseId);
      }
      if (restoreActionFocus) button.focus();
    }
  });
}

function markCompletedExercise(exercise) {
  if (
    exercise.hasAttribute("data-completed") ||
    exercise.querySelector(`${setRowSelector}:not([data-completed])`)
  )
    return;

  exercise.setAttribute("data-completed", "");
  const handle = exercise.querySelector(".drag-handle");
  if (handle) {
    handle.classList.remove("drag-handle", "cursor-grab");
    handle.style.opacity = "0.3";
    handle.title = "Completed exercise";
  }
}

for (const row of exerciseList.querySelectorAll(setRowSelector)) {
  initializeSetRow(row);
}
for (const exercise of exerciseList.querySelectorAll("[data-exercise-card]")) {
  markCompletedExercise(exercise);
}

const exerciseCards = () =>
  Array.from(exerciseList.querySelectorAll("[data-exercise-card]"));
let lastSavedOrder = exerciseCards().map((card) => card.dataset.exerciseId);
let dragStartOrder = [];

function restoreOrder(order) {
  const cardsById = new Map(
    exerciseCards().map((card) => [card.dataset.exerciseId, card]),
  );
  for (const exerciseId of order) {
    const card = cardsById.get(exerciseId);
    if (card) exerciseList.appendChild(card);
  }
}

function restoreCompletedPositions() {
  const unfinished = exerciseCards().filter(
    (card) => !card.hasAttribute("data-completed"),
  );
  let nextUnfinished = 0;
  const restored = dragStartOrder.map((card) =>
    card.hasAttribute("data-completed") ? card : unfinished[nextUnfinished++],
  );
  exerciseList.replaceChildren(...restored);
}

async function saveExerciseOrder() {
  const exerciseIds = exerciseCards().map((card) => card.dataset.exerciseId);
  const status = document.getElementById("exercise-order-status");
  try {
    const response = await fetch(exerciseList.dataset.orderUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ exercise_ids: exerciseIds }),
    });
    if (!response.ok) throw new Error("Exercise order was rejected");
    lastSavedOrder = exerciseIds;
    if (status) status.textContent = "";
  } catch {
    restoreOrder(lastSavedOrder);
    if (status) {
      status.textContent =
        "Could not save Exercise order. The previous order was restored.";
    }
  }
}

window.Sortable?.create(exerciseList, {
  draggable: "[data-exercise-card]:not([data-completed])",
  handle: ".drag-handle",
  animation: 150,
  ghostClass: "opacity-40",
  onStart: () => {
    dragStartOrder = exerciseCards();
  },
  onEnd: () => {
    restoreCompletedPositions();
    void saveExerciseOrder();
  },
});

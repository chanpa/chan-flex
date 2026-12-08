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
      moveCompletedExercise(row.closest("[data-exercise-card]"), true);
    }
  });
}

function moveCompletedExercise(exercise, animate) {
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

  if (!animate) {
    exerciseList.appendChild(exercise);
    return;
  }

  // Slide the whole exercise card to the bottom using FLIP-style animation
  const fromRect = exercise.getBoundingClientRect();
  const focused = document.activeElement;
  exerciseList.appendChild(exercise);
  if (exercise.contains(focused) && document.activeElement === document.body) {
    focused.focus({ preventScroll: true });
  }
  const toRect = exercise.getBoundingClientRect();
  const offsetY = fromRect.top - toRect.top;

  // Animation duration scales with distance so perceived speed is constant.
  const distance = Math.abs(offsetY);
  const pxPerMs = 1; // ~1px per millisecond
  let duration = distance / pxPerMs;
  const minDuration = 200;
  const maxDuration = 450;
  if (duration < minDuration) duration = minDuration;
  if (duration > maxDuration) duration = maxDuration;

  // Start from the old visual position
  exercise.style.transition = "none";
  exercise.style.transform = `translateY(${offsetY}px)`;
  // Force a reflow so the transform is applied before we animate back to 0
  void exercise.offsetHeight;
  exercise.style.transition = `transform ${duration}ms ease-out`;
  requestAnimationFrame(() => {
    exercise.style.transform = "translateY(0)";
  });
  exercise.addEventListener(
    "transitionend",
    () => {
      exercise.style.transition = "";
      exercise.style.transform = "";
    },
    { once: true },
  );
}

for (const row of exerciseList.querySelectorAll(setRowSelector)) {
  initializeSetRow(row);
}
for (const exercise of exerciseList.querySelectorAll("[data-exercise-card]")) {
  moveCompletedExercise(exercise, false);
}

window.Sortable?.create(exerciseList, {
  draggable: "[data-exercise-card]:not([data-completed])",
  handle: ".drag-handle",
  animation: 150,
  ghostClass: "opacity-40",
  onMove: ({ related, willInsertAfter }) =>
    !willInsertAfter || !related.hasAttribute("data-completed"),
});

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
exerciseList.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-set-action]");
  if (!button || button.disabled) return;

  const row = button.closest(".set-row");
  const fields = row.querySelectorAll("input[name]");
  const status = row.querySelector('[role="status"]');
  const action = button.dataset.setAction;
  if (action === "edit") {
    button.dataset.setAction = "save";
    labelAction(button, "Save");
    status.textContent = "";
    fields.forEach((field) => {
      field.disabled = false;
    });
    fields[0].focus();
    return;
  }

  const logging = action === "log";
  const form = new FormData();
  for (const field of fields) {
    let value = field.value;
    if (logging && field.type === "number" && value === "") {
      const placeholder = Number(field.placeholder);
      if (field.placeholder.trim() && Number.isFinite(placeholder)) {
        value = String(placeholder);
      }
    }
    if (value !== "") form.append(field.name, value);
    field.disabled = true;
  }
  button.disabled = true;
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
    fields.forEach((field) => {
      field.disabled = false;
    });
    button.disabled = false;
    labelAction(button, "Retry");
    status.textContent = "Could not save this set. Try again.";
    return;
  }

  for (const field of fields) {
    field.value = saved[field.name] ?? "";
    if (saved.completed && field.type === "number") {
      field.removeAttribute("placeholder");
    }
  }
  row.classList.toggle("bg-elevated", saved.completed);
  row.classList.toggle("opacity-60", saved.completed);
  if (finished) {
    button.hidden = true;
    status.textContent = "Session finished. Showing saved values.";
    return;
  }

  button.dataset.setAction = "edit";
  labelAction(button, "Edit");
  button.disabled = false;
  status.textContent = "Saved.";
  if (logging && saved.completed) moveCompletedExercise(row);
});

function labelAction(button, action) {
  button.textContent = action;
  button.setAttribute(
    "aria-label",
    `${action} set ${button.dataset.setNumber}`,
  );
}

function moveCompletedExercise(row) {
  // If all sets for this exercise are completed, move the whole exercise
  // card to the bottom of the exercise-list and make it non-draggable.
  const exercise = row.closest('[id^="exercise-"]');
  if (!exercise) return;

  const remainingIncomplete = exercise.querySelectorAll(
    ".set-row:not(.opacity-60)",
  );
  if (remainingIncomplete.length > 0) {
    return;
  }

  // Disable dragging for this exercise by disabling its handle
  const handle = exercise.querySelector(".drag-handle");
  if (handle) {
    handle.style.pointerEvents = "none";
    handle.style.opacity = "0.3";
    handle.title = "Completed exercise";
  }

  // Slide the whole exercise card to the bottom using FLIP-style animation
  const fromRect = exercise.getBoundingClientRect();
  exerciseList.appendChild(exercise);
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

window.Sortable?.create(exerciseList, {
  handle: ".drag-handle",
  animation: 150,
  ghostClass: "opacity-40",
});

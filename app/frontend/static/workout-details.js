function setupWorkoutActions() {
  for (const button of document.querySelectorAll("[data-workout-dialog]")) {
    button.onclick = () =>
      document.getElementById(button.dataset.workoutDialog).showModal();
  }
  const assign = document.querySelector("[data-destination]");
  if (assign)
    assign.onsubmit = () => {
      assign.action = assign.elements.destination.value;
    };
  for (const form of document.querySelectorAll("[data-remove-exercise]")) {
    form.onsubmit = () => confirm(`Remove ${form.dataset.exerciseName}?`);
  }
  function revealWorkoutOption() {
    const target = document.getElementById(location.hash.slice(1));
    const details =
      target?.id === "workout-reminder"
        ? target
        : target?.matches(".routine-option") && target.querySelector("details");
    if (details) details.open = true;
  }
  revealWorkoutOption();
  window.addEventListener("hashchange", revealWorkoutOption);
}
setupWorkoutActions();

function restoreWorkoutOrder() {
  // A move redirects to this Workout. Capture focus at navigation
  // time so a person can tab away while the request is pending.
  const focusKey = "move-focus:" + location.pathname;
  document.addEventListener("submit", (event) => {
    if (!event.target.matches("[data-move]")) return;
    window.addEventListener(
      "pagehide",
      () => {
        sessionStorage.setItem(focusKey, document.activeElement.id);
      },
      { once: true },
    );
  });
  const focusId = sessionStorage.getItem(focusKey);
  sessionStorage.removeItem(focusKey);
  if (focusId) {
    const control =
      document.getElementById(focusId) ||
      document.getElementById(
        focusId.replace(/-(up|down)$/, (_, direction) =>
          direction === "up" ? "-down" : "-up",
        ),
      );
    window.addEventListener("DOMContentLoaded", () => {
      const details = control?.closest("details");
      if (details) details.open = true;
      control?.focus();
    });
  }
}
restoreWorkoutOrder();

function renderExerciseMatch(exercise, choose) {
  const button = document
    .querySelector("#exercise-match")
    .content.firstElementChild.cloneNode(true);
  button.querySelector("[data-name]").textContent = exercise.name;
  button.querySelector("[data-source]").textContent = exercise.author
    ? "By " + exercise.author
    : exercise.source || (exercise.private ? "Private" : "");
  const equipment = button.querySelector("[data-equipment]");
  if (exercise.equipment)
    equipment.textContent = exercise.equipment.replaceAll("_", " ");
  else equipment.remove();
  button.querySelector("[data-kind]").textContent =
    exercise.exercise_type === "cardio"
      ? (exercise.activity_type || "cardio").replaceAll("_", " ")
      : exercise.strength_unit === "seconds"
        ? "Seconds"
        : exercise.category;
  button.onclick = () => choose(exercise);
  return button;
}

function setupExerciseSearch() {
  const input = document.getElementById("exercise-search");
  if (!input) return;
  const results = document.getElementById("exercise-results");
  const editor = document.getElementById("exercise-editor");
  let searchTimeout;
  let latestSearch = 0;
  function dismiss() {
    ++latestSearch;
    clearTimeout(searchTimeout);
    results.classList.add("hidden");
  }
  input.parentElement.addEventListener("focusout", (event) => {
    if (!input.parentElement.contains(event.relatedTarget)) dismiss();
  });
  input.parentElement.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      input.focus();
      dismiss();
    }
  });
  input.onfocus = input.oninput = () => {
    dismiss();
    const search = latestSearch;
    searchTimeout = setTimeout(async () => {
      try {
        const response = await fetch(
          "/exercises/search?q=" + encodeURIComponent(input.value),
        );
        if (!response.ok) throw new Error();
        const matches = await response.json();
        if (search !== latestSearch) return;
        results.replaceChildren(
          ...matches.map((exercise) =>
            renderExerciseMatch(exercise, selectExercise),
          ),
        );
        if (!matches.length)
          results.append(
            document.querySelector("#empty-matches").content.cloneNode(true),
          );
      } catch {
        if (search !== latestSearch) return;
        results.replaceChildren(
          document.querySelector("#failed-matches").content.cloneNode(true),
        );
      }
      results.classList.remove("hidden");
      if (results.getBoundingClientRect().bottom > innerHeight - 80)
        input.scrollIntoView({ block: "start" });
    }, 250);
  };
  document.querySelector("[data-new-exercise]").onsubmit = (event) => {
    event.preventDefault();
    openPrivateExercise(
      (exercise) => selectExercise(exercise, true),
      input.value,
    );
  };
  const plank = document.querySelector("[data-plank]");
  if (plank)
    plank.onclick = () => {
      selectExercise(JSON.parse(plank.dataset.plank), true);
      document.getElementById("target-seconds").focus();
    };
  function selectExercise(exercise, restore = false) {
    const cardio = exercise.exercise_type === "cardio";
    document.getElementById("selected-exercise-id").value = exercise.id;
    document.getElementById("selected-exercise-revision").value =
      exercise.revision || "";
    document.getElementById("selected-exercise-name").textContent =
      exercise.author
        ? exercise.name + " by " + exercise.author
        : exercise.name;
    document.getElementById("selected-private").hidden = !exercise.private;
    const strengthTargets = document.getElementById("strength-targets");
    strengthTargets.classList.toggle("hidden", cardio);
    for (const input of strengthTargets.querySelectorAll("input,select")) {
      const wrongUnit =
        ["seconds", "reps"].includes(input.name) &&
        input.name !== (exercise.strength_unit || "reps");
      input.parentElement.hidden = wrongUnit;
      input.disabled = cardio || wrongUnit;
      if (!restore) input.value = input.dataset.default;
    }
    const cardioTargets = document.getElementById("cardio-targets");
    cardioTargets.classList.toggle("hidden", !cardio);
    document.querySelector('label[for="target-distance"]').textContent =
      exercise.distance_unit
        ? `Distance (${exercise.distance_unit})`
        : "Distance (unit unknown)";
    for (const input of cardioTargets.querySelectorAll("input")) {
      const allowed =
        cardio && exercise.target_measurements.includes(input.name);
      input.disabled = !allowed;
      input.parentElement.hidden = !allowed;
      if (!restore) input.value = "";
    }
    if (!restore) document.getElementById("target-notes").value = "";
    document.getElementById("add-exercise-form").classList.remove("hidden");
    dismiss();
    input.value = "";
    if (!restore)
      document
        .querySelector("#add-exercise-form input:not(:disabled,[type=hidden])")
        .focus();
  }
  document.querySelector("[data-clear-selection]").onclick = () => {
    document.getElementById("selected-exercise-id").value = "";
    document.getElementById("selected-exercise-revision").value = "";
    document.getElementById("selected-exercise-name").textContent = "";
    document.getElementById("add-exercise-form").classList.add("hidden");
    input.focus();
  };
  const selectedExercise = JSON.parse(editor.dataset.selected);
  if (selectedExercise) selectExercise(selectedExercise, true);
}
setupExerciseSearch();

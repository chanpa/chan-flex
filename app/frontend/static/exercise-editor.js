function exerciseEditor() {
  const editor = document.querySelector(".exercise-builder");
  function cancelExercise() {
    if (frameElement?.cancelExercise) frameElement.cancelExercise();
    else location.assign("/exercises");
  }
  for (const cancel of document.querySelectorAll(
    "[data-return-workout], #cancel-draft",
  ))
    cancel.onclick = cancelExercise;
  if (window !== parent) {
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !event.defaultPrevented) {
        event.preventDefault();
        cancelExercise();
      }
    });
  }
  const builder = document.getElementById("exercise-builder");
  if (frameElement?.submitExercise) {
    builder.onsubmit = (event) => {
      event.preventDefault();
      frameElement.submitExercise(builder);
    };
  }
  const colors = JSON.parse(editor.dataset.colors);
  const rows = document.getElementById("muscle-rows");
  const activityTypeSelect = document.getElementById("activity_type");

  function syncExerciseControls() {
    const type = builder.elements.exercise_type.value;
    const strength = type === "strength";
    document
      .querySelectorAll("[data-strength-only]")
      .forEach((el) => (el.hidden = !strength));
    document
      .querySelectorAll("[data-cardio-only]")
      .forEach((el) => (el.hidden = strength));
    const isOther = !strength && activityTypeSelect.value === "other";
    document.querySelector("[data-other-only]").hidden = !isOther;
    builder
      .querySelectorAll('input[name="measurements"]')
      .forEach((input) => (input.disabled = !isOther));
    document.getElementById("move-name").textContent =
      builder.elements.namedItem("name").value.trim() || "My exercise";
    const equipment = builder.elements.equipment;
    const strengthType =
      builder.elements.strength_unit.value === "seconds"
        ? "Timed strength"
        : "Strength";
    const meta = [strength ? strengthType : "Cardio"];
    if (!strength && activityTypeSelect.value)
      meta.push(activityTypeSelect.selectedOptions[0].text);
    if (equipment.value) meta.push(equipment.selectedOptions[0].text);
    document.getElementById("move-meta").textContent = meta.join(" · ");
  }
  const assigned = new Map();
  for (let i = 0; i < rows.children.length; i += 2) {
    const muscle = rows.children[i].value;
    const role = rows.children[i + 1].value;
    if (Object.hasOwn(colors, role)) assigned.set(muscle, role);
  }
  function renderRegions() {
    rows.replaceChildren();
    for (const [muscle, role] of assigned) {
      const index = rows.children.length / 2;
      for (const [key, value] of Object.entries({ muscle, role })) {
        const field = document.createElement("input");
        field.type = "hidden";
        field.name = `muscles[${index}][${key}]`;
        field.value = value;
        rows.append(field);
      }
    }
    for (const button of builder.querySelectorAll("[data-region]")) {
      const muscle = button.dataset.region;
      const role = assigned.get(muscle);
      button.ariaPressed = String(!!role);
      button.querySelector("small").textContent = role
        ? role[0].toUpperCase() + role.slice(1)
        : "";
      button.style.setProperty("--tone", colors[role] || "");
      editor.style.setProperty("--" + muscle, colors[role] || "");
    }
  }
  const roles = builder.querySelectorAll("[data-role]");
  for (const choice of roles) {
    const role = choice.dataset.role;
    editor.style.setProperty("--role-" + role, colors[role]);
    choice.querySelector("i").style.backgroundColor = colors[role];
    choice.onclick = () => {
      for (const option of roles)
        option.ariaPressed = String(option === choice);
    };
  }
  renderRegions();
  for (const button of builder.querySelectorAll("[data-region]")) {
    button.onclick = () => {
      const key = button.dataset.region;
      const role = builder.querySelector("[data-role][aria-pressed=true]")
        .dataset.role;
      if (assigned.get(key) === role) assigned.delete(key);
      else assigned.set(key, role);
      renderRegions();
    };
  }
  builder.addEventListener("input", syncExerciseControls);
  const firstError = document.querySelector(
    ".exercise-builder [role=alert]:not([hidden])",
  );
  if (firstError) {
    firstError.tabIndex = -1;
    firstError.focus();
  }
  syncExerciseControls();
}
exerciseEditor();

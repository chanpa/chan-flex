function workoutDraft() {
  const form = document.getElementById("workout-draft");
  const state = {
    form,
    controls: form.elements,
    labels: JSON.parse(form.dataset.measurements),
    list: document.getElementById("positions"),
    undo: document.getElementById("undo"),
    error: document.getElementById("draft-error"),
    toggle: document.getElementById("toggle-targets"),
    expanded: new WeakSet(),
    groups: [],
    origin: {},
    removed: null,
    rejectedChoice: null,
    sides: {
      together: "Together",
      left: "Left only",
      right: "Right only",
      separate: "Each separately",
    },
  };
  state.clearError = () => {
    state.rejectedChoice = null;
    state.error.textContent = "";
  };
  state.list.oninput = (event) => {
    if (state.rejectedChoice?.contains(event.target)) state.clearError();
  };
  form.oninput = () => caption(state);
  bindAddChoice(state);
  bindWorkoutRecovery(state);
  bindWorkoutSave(state);
}
workoutDraft();

function workoutIcon(symbol) {
  return document
    .getElementById("draft-" + symbol)
    .content.firstElementChild.cloneNode(true);
}

function workoutButton(label, symbol, action, compact = false) {
  const b = document.createElement("button");
  if (compact) b.className = "draft-order";
  else b.className = "plan-link";
  b.append(workoutIcon(symbol));
  if (compact) {
    b.title = label;
    b.setAttribute("aria-label", label);
  } else b.append(label);
  b.type = "button";
  b.onclick = action;
  return b;
}

function durationSeconds(text) {
  if (!text) return 0;
  const parts = text.trim().split(":");
  if (parts.length > 3 || parts.some((s) => !/^\d+$/.test(s))) return null;
  if (parts.length > 1 && parts.slice(-2).some((s) => +s >= 60)) return null;
  return parts.reduce((total, part) => total * 60 + Number(part), 0);
}

function durationLabel(seconds) {
  if (seconds % 60 === 0) return seconds / 60 + " min";
  const minutes = Math.floor(seconds / 60);
  const clock = [minutes % 60, seconds % 60].map((n) =>
    String(n).padStart(2, "0"),
  );
  if (minutes >= 60) clock.unshift(Math.floor(minutes / 60));
  return clock.join(":");
}

function workload(groups) {
  let sets = 0,
    seconds = 0;
  for (const group of groups) {
    const first = group[0].fields;
    const duration = durationSeconds(first.duration);
    if (
      group.some(
        ({ fields }) =>
          Number(fields.sets || 0) !== Number(first.sets || 0) ||
          durationSeconds(fields.duration) !== duration,
      )
    )
      return "Varies by choice";
    sets += Number(first.sets || 0);
    seconds += duration || 0;
  }
  return [
    sets && sets + (sets === 1 ? " set" : " sets"),
    seconds && durationLabel(seconds),
  ]
    .filter(Boolean)
    .join(" · ");
}

function caption({ form, controls, groups }) {
  const title = form.querySelector("h1");
  title.textContent = controls.name.value.trim() || "New Workout";
  title.classList.toggle("long", title.textContent.length > 25);
  form
    .querySelector("header")
    .style.setProperty("--art", "var(--cover-" + controls.cover.value + ")");
  const count =
    groups.length + (groups.length === 1 ? " exercise" : " exercises");
  document.getElementById("draft-count").textContent = [count, workload(groups)]
    .filter(Boolean)
    .join(" · ");
  document.getElementById("exercise-count").textContent = groups.length;
}

function targets({ selection, fields }, state) {
  const { sides, labels } = state;
  const grid = document.createElement("div");
  grid.className = "draft-targets";
  function field(key, title, required = false) {
    const label = document.createElement("label");
    label.textContent = title;
    const input = document.createElement(key === "side" ? "select" : "input");
    input.className = "input-field";
    input.dataset.density = "target";
    input.dataset.stacked = "";
    if (key === "side") {
      for (const [value, name] of Object.entries(sides))
        input.add(new Option(name, value));
    } else if (key !== "duration") {
      input.type = "number";
      if (!required) input.placeholder = "—";
      input.min = required ? "1" : "0";
      input.step = [
        "sets",
        "reps",
        "seconds",
        "rest_seconds",
        "floors",
        "jumps",
      ].includes(key)
        ? "1"
        : "any";
      input.inputMode = input.step === "1" ? "numeric" : "decimal";
    }
    input.required = required;
    input.value = fields[key] ?? (key === "side" ? "together" : "");
    input.oninput = () => (fields[key] = input.value);
    label.append(input);
    grid.append(label);
  }
  if (selection.exercise_type === "cardio" && fields.sets) {
    const legacy = document.createElement("p");
    legacy.className = "draft-note";
    legacy.textContent =
      "Legacy targets · " +
      dose({ selection, fields }, state) +
      ". Replace this Exercise to change its targets.";
    grid.append(legacy);
  } else if (selection.exercise_type === "cardio") {
    for (const key of selection.target_measurements) {
      const title =
        key === "duration"
          ? "Duration (hh:mm:ss)"
          : key === "distance"
            ? "Distance (" + (selection.distance_unit || "unit unknown") + ")"
            : labels[key];
      field(key, title);
    }
  } else {
    field("sets", "Sets", true);
    if (selection.strength_unit === "seconds")
      field("seconds", "Seconds", true);
    else field("reps", "Reps", true);
    field("rest_seconds", "Rest (s)");
    field("load_kg", "Load (kg)");
    field("side", "Side");
  }
  const notes = document.createElement("textarea");
  notes.className = "input-field";
  notes.dataset.density = "draft";
  notes.dataset.stacked = "";
  notes.rows = 1;
  notes.setAttribute("aria-label", "Coaching notes for " + selection.name);
  notes.placeholder = "Add a cue or note…";
  notes.value = fields.notes || "";
  notes.oninput = () => (fields.notes = notes.value);
  const inputs = document.createDocumentFragment();
  inputs.append(grid, notes);
  return inputs;
}

function describe(ex, timed = "Timed strength") {
  return [
    ex.exercise_type === "cardio"
      ? "Cardio"
      : ex.strength_unit === "seconds"
        ? timed
        : "Strength",
    ex.equipment?.replaceAll("_", " "),
    ex.private ? "Private" : ex.source,
    ex.author,
  ]
    .filter(Boolean)
    .join(" · ");
}

function thumbnail(item) {
  const image = document
    .getElementById(
      item.exercise_type === "cardio" ? "cardio-thumbnail" : "muscle-thumbnail",
    )
    .content.querySelector("svg")
    .cloneNode(true);
  for (const [muscle, color] of Object.entries(item.colors || {}))
    image.style.setProperty("--" + muscle, color);
  return image;
}

function choose(state, group, index) {
  const { labels, groups, expanded } = state;
  const search = document.querySelector("#order-picker input");
  async function exercises(collection, scope, q, offset, signal) {
    const params = new URLSearchParams({ collection, q, offset });
    if (scope === "Holds") params.set("holds", "true");
    else if (scope !== "All") params.set("type", scope.toLowerCase());
    const response = await fetch("/exercises/search?" + params, { signal });
    if (!response.ok) throw Error();
    const { items, total } = await response.json();
    return {
      total,
      items: items.map((item) => ({
        key: item.id,
        item,
        name: item.name,
        image: thumbnail(item),
        detail: [
          describe(item, "Hold"),
          ...item.target_measurements.map((key) =>
            key === "distance" && item.distance_unit
              ? "Distance (" + item.distance_unit + ")"
              : labels[key],
          ),
        ].join(" · "),
      })),
    };
  }
  function newChoice(selection) {
    const fields = {
      exercise_id: selection.id,
      exercise_revision: String(selection.revision ?? ""),
    };
    if (selection.exercise_type !== "cardio")
      Object.assign(
        fields,
        { sets: "3", side: "together" },
        selection.strength_unit === "seconds"
          ? { seconds: "30" }
          : { reps: "10" },
      );
    return { selection, fields };
  }
  document.getElementById("order-title").textContent = !group
    ? "Add exercises"
    : index === undefined
      ? "Add alternative"
      : "Replace exercise";
  const finish = draftPicker(
    "exercise",
    exercises,
    (items) => {
      const choices = items.map(newChoice);
      if (!group) {
        const positions = choices.map((choice) => [choice]);
        expanded.add(positions[0]);
        groups.push(...positions);
      } else if (index === undefined) group.push(choices[0]);
      else group[index] = choices[0];
      renderWorkout(state, choices[0]);
    },
    !!group,
  );
  document.getElementById("private-choice").onclick = () =>
    openPrivateExercise((item) => finish([item]), search.value);
}

function bindAddChoice(state) {
  document.getElementById("add-choice").onclick = () => choose(state);
  document.getElementById("add-choice").disabled = false;
}

function toggleLabel(state) {
  const { groups, list, toggle } = state;
  toggle.hidden = !groups.length;
  const closed = list.querySelector("details:not([open])");
  const label = closed ? "Expand all targets" : "Collapse targets";
  toggle.title = label;
  toggle.setAttribute("aria-label", label);
  toggle.replaceChildren(workoutIcon(closed ? "list" : "sets"));
  toggle.onclick = () => {
    const expand = !!list.querySelector("details:not([open])");
    list
      .querySelectorAll("details")
      .forEach((section) => (section.open = expand));
    toggleLabel(state);
  };
}

function dose({ selection, fields }, { labels, sides }) {
  if (selection.exercise_type === "cardio" && fields.sets)
    return (
      fields.sets +
      " × " +
      fields.reps +
      " reps" +
      (fields.rest_seconds ? " · " + fields.rest_seconds + " s rest" : "")
    );
  if (selection.exercise_type === "cardio") {
    const duration = durationSeconds(fields.duration);
    return (
      [
        duration ? durationLabel(duration) : fields.duration,
        fields.distance &&
          fields.distance + " " + (selection.distance_unit || "unit unknown"),
        ...selection.target_measurements
          .filter(
            (key) => key !== "duration" && key !== "distance" && fields[key],
          )
          .map((key) => labels[key] + " " + fields[key]),
      ]
        .filter(Boolean)
        .join(" · ") || "Set cardio targets"
    );
  }
  const count =
    selection.strength_unit === "seconds"
      ? (fields.seconds || "—") + "s"
      : (fields.reps || "—") + " reps";
  return (
    (fields.sets || "—") +
    " × " +
    count +
    (fields.load_kg ? " · " + Number(fields.load_kg) + " kg" : "") +
    (fields.side && fields.side !== "together"
      ? " · " + sides[fields.side]
      : "")
  );
}

function orderControls(state, group, i, j) {
  const { groups, undo } = state;
  const choice = j !== undefined;
  const tools = document
    .getElementById(choice ? "order-choice" : "order-position")
    .content.firstElementChild.cloneNode(true);
  const collection = choice ? group : groups;
  const index = j ?? i;
  const item = collection[index];
  tools.setAttribute(
    "aria-label",
    choice ? item.selection.name : "Position " + (i + 1),
  );
  for (const [offset, selector] of [
    [-1, "[data-up]"],
    [1, "[data-down]"],
  ]) {
    const move = tools.querySelector(selector);
    move.disabled = !collection[index + offset];
    move.onclick = () => {
      collection.splice(index, 1);
      collection.splice(index + offset, 0, item);
      renderWorkout(state, item);
    };
  }
  tools.querySelector("[data-remove]").onclick = () => {
    collection.splice(index, 1);
    state.removed = item;
    undo.onclick = () => {
      collection.splice(index, 0, item);
      state.removed = null;
      renderWorkout(state, group);
    };
    renderWorkout(state);
    undo.focus();
  };
  return tools;
}

function exerciseLabel(selection, subtitle) {
  const label = document.createElement("span");
  label.className = "draft-exercise";
  const title = document.createElement("span");
  title.textContent = selection.name;
  const detail = document.createElement("small");
  detail.textContent = subtitle;
  title.append(detail);
  label.append(thumbnail(selection), title);
  return label;
}

function position(state, group, i) {
  const { expanded } = state;
  const details = document.createElement("details");
  details.open = expanded.has(group);
  const summary = document.createElement("summary");
  const number = "Position " + String(i + 1).padStart(2, "0");
  const alternatives = group.length - 1;
  const index = document.createElement("span");
  index.className = "tag";
  index.textContent =
    number + (alternatives ? " · " + group.length + " choices" : "");
  index.append(workoutIcon("down"));
  const brief = exerciseLabel(group[0].selection, "");
  brief.append(workoutIcon("pen"));
  summary.append(index, brief);
  details.append(summary);
  function updateSummary() {
    const extra = alternatives
      ? " · " +
        alternatives +
        (alternatives === 1 ? " alternative" : " alternatives")
      : "";
    brief.querySelector("small").textContent = dose(group[0], state) + extra;
  }
  updateSummary();
  details.ontoggle = () => {
    if (!details.isConnected) return;
    details.open ? expanded.add(group) : expanded.delete(group);
    updateSummary();
    toggleLabel(state);
  };
  group.forEach((choice, j) => {
    if (j) {
      const separator = document.createElement("p");
      separator.className = "tag";
      separator.textContent = "or";
      details.append(separator);
    }
    const option = document.createElement("div");
    option.className = "draft-choice";
    const head = document.createElement("div");
    head.className = "draft-tools";
    head.tabIndex = -1;
    head.append(
      exerciseLabel(choice.selection, describe(choice.selection)),
      workoutButton(
        "Replace exercise",
        "swap",
        () => choose(state, group, j),
        true,
      ),
    );
    option.append(head);
    if (alternatives) option.append(orderControls(state, group, i, j));
    option.append(targets(choice, state));
    details.append(option);
  });
  details.append(
    workoutButton("Add alternative", "plus", () => choose(state, group)),
  );
  const row = document.createElement("article");
  row.className = "draft-row";
  row.setAttribute("aria-label", number);
  row.append(orderControls(state, group, i), details);
  return row;
}

function renderWorkout(state, focus) {
  const { groups, removed, undo, list, rejectedChoice, clearError } = state;
  let active;
  // The choice numbers in a validation error belong to the previous order.
  if (rejectedChoice) clearError();
  list.replaceChildren();
  caption(state);
  undo.hidden = !removed;
  groups.forEach((group, i) => {
    const row = position(state, group, i);
    if (group === focus) active = row.querySelector("summary");
    if (group.includes(focus))
      active = row.querySelectorAll(".draft-choice [tabindex]")[
        group.indexOf(focus)
      ];
    list.append(row);
  });
  toggleLabel(state);
  active?.focus();
}

function bindWorkoutRecovery(state) {
  const { controls, form, clearError } = state;

  function load(draft) {
    for (const key of ["name", "notes", "cover", "role"])
      if (controls[key] && draft[key] != null) controls[key].value = draft[key];
    state.groups = draft.choices;
    state.origin = {
      template_id: draft.template_id || "",
      template_revision: draft.template_revision || "",
    };
    state.removed = null;
    clearError();
    renderWorkout(state);
  }
  const existing = document.getElementById("existing-choices");
  if (existing) load({ choices: JSON.parse(existing.value) });
  else renderWorkout(state);
  window.loadWorkoutDraft = (draft) => {
    if (draft.draft_id) controls.draft_id.value = draft.draft_id;
    load(structuredClone(draft));
    document.getElementById("draft-submit").textContent = "Update workout";
    document.getElementById("draft-kind").textContent = "Edit Workout";
  };
  templatePicker("/workouts/templates/", (id, data) => {
    const previous = {
      ...Object.fromEntries(new FormData(form)),
      ...state.origin,
      choices: state.groups,
    };
    load({
      ...data,
      choices: JSON.parse(data.choices),
      template_id: id,
      template_revision: data.revision,
    });
    controls.name.focus();
    return () => {
      load(previous);
      controls.name.focus();
    };
  });
}

function bindWorkoutSave(state) {
  const { form, list, error, clearError } = state;
  const cancel = document.getElementById("cancel-draft");

  function finish(draft) {
    window.parent.postMessage(
      { type: "workout-draft", draft },
      location.origin,
    );
  }
  if (cancel) cancel.onclick = () => finish(null);
  form.addEventListener(
    "invalid",
    (event) => {
      const details = event.target.closest("details");
      if (details) details.open = true;
    },
    true,
  );

  function positions() {
    return JSON.stringify(
      state.groups.map((group) => group.map((choice) => choice.fields)),
    );
  }
  function draftData() {
    const data = new FormData(form);
    for (const [k, v] of Object.entries(state.origin)) data.set(k, v);
    data.set("positions", positions());
    return data;
  }
  form.onsubmit = async (event) => {
    event.preventDefault();
    const save = document.querySelector('[form="workout-draft"]');
    if (save.disabled) return;
    const data = draftData();
    let accepted = false;
    setSaving(save, true);
    clearError();
    try {
      const res = await fetch(
        cancel ? "/workouts/validate-draft" : form.action,
        { method: "POST", headers: { Accept: "application/json" }, body: data },
      );
      if (!res.ok) {
        const body = await res.json().catch(() => null);
        const message = String(
          body?.detail || "Check your choices and try again.",
        );
        const invalid = message.match(/^Exercise (\d+), choice (\d+)/);
        if (invalid && data.get("positions") !== positions()) return;
        error.textContent = message;
        if (invalid) {
          const section =
            list.children[invalid[1] - 1]?.querySelector("details");
          if (section) {
            section.open = true;
            state.rejectedChoice =
              section.querySelectorAll(".draft-choice")[invalid[2] - 1];
            state.rejectedChoice?.querySelector(".draft-tools").focus();
          }
        }
      } else if (cancel && !res.redirected) {
        if (JSON.stringify([...data]) !== JSON.stringify([...draftData()])) {
          error.textContent = "Your workout changed. Review it and save again.";
          return;
        }
        finish({ ...Object.fromEntries(data), choices: state.groups });
        accepted = true;
      } else if (!cancel && res.redirected) {
        location.replace(res.url);
        accepted = true;
      } else error.textContent = "Check your sign-in and retry.";
    } catch {
      error.textContent = "Unable to save. Please retry.";
    } finally {
      if (!accepted) setSaving(save, false);
    }
  };
}

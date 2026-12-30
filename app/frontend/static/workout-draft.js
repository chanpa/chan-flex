(() => {
  const byId = (id) => document.getElementById(id);
  const form = byId("workout-draft"),
    controls = form.elements;
  const labels = JSON.parse(form.dataset.measurements);
  const list = byId("positions"),
    undo = byId("undo"),
    error = byId("draft-error");
  const picker = byId("order-picker"),
    search = picker.querySelector("input");
  const expanded = new WeakSet();
  const sides = {
    together: "Together",
    left: "Left only",
    right: "Right only",
    separate: "Each separately",
  };
  let groups = [],
    origin = {},
    removed = null,
    rejectedChoice = null;
  function clearError() {
    rejectedChoice = null;
    error.textContent = "";
  }
  list.oninput = (event) => {
    if (rejectedChoice?.contains(event.target)) clearError();
  };
  function element(tag, text, style) {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (style) el.className = style;
    return el;
  }
  function icon(symbol) {
    return byId("draft-" + symbol).content.firstElementChild.cloneNode(true);
  }
  function button(label, symbol, action, compact = false) {
    const b = element("button", null, compact ? "draft-order" : "plan-link");
    b.append(icon(symbol));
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
  function workload() {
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
  function caption() {
    const title = form.querySelector("h1");
    title.textContent = controls.name.value.trim() || "New Workout";
    title.classList.toggle("long", title.textContent.length > 25);
    form
      .querySelector("header")
      .style.setProperty("--art", "var(--cover-" + controls.cover.value + ")");
    const count =
      groups.length + (groups.length === 1 ? " exercise" : " exercises");
    byId("draft-count").textContent = [count, workload()]
      .filter(Boolean)
      .join(" · ");
    byId("exercise-count").textContent = groups.length;
  }
  form.oninput = caption;
  function targets({ selection, fields }) {
    const grid = element("div", null, "draft-targets");
    function field(key, title, required = false) {
      const label = element("label", title);
      const input = element(key === "side" ? "select" : "input");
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
      grid.append(
        element(
          "p",
          "Legacy targets · " +
            dose({ selection, fields }) +
            ". Replace this Exercise to change its targets.",
          "draft-note",
        ),
      );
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
    const notes = element("textarea", null, "input-field");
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
    const image = byId(
      item.exercise_type === "cardio" ? "cardio-thumbnail" : "muscle-thumbnail",
    )
      .content.querySelector("svg")
      .cloneNode(true);
    for (const [muscle, color] of Object.entries(item.colors || {}))
      image.style.setProperty("--" + muscle, color);
    return image;
  }
  function choose(group, index) {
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
    byId("order-title").textContent = !group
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
        render(choices[0]);
      },
      !!group,
    );
    byId("private-choice").onclick = () =>
      openPrivateExercise((item) => finish([item]), search.value);
  }
  function bindAddChoice() {
    byId("add-choice").onclick = () => choose();
    byId("add-choice").disabled = false;
  }
  bindAddChoice();
  const toggle = byId("toggle-targets");
  function toggleLabel() {
    toggle.hidden = !groups.length;
    const closed = list.querySelector("details:not([open])");
    const label = closed ? "Expand all targets" : "Collapse targets";
    toggle.title = label;
    toggle.setAttribute("aria-label", label);
    toggle.replaceChildren(icon(closed ? "list" : "sets"));
  }
  toggle.onclick = () => {
    const expand = !!list.querySelector("details:not([open])");
    list
      .querySelectorAll("details")
      .forEach((section) => (section.open = expand));
    toggleLabel();
  };
  function dose({ selection, fields }) {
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
  function remove(i, j) {
    const group = groups[i];
    const collection = j === undefined ? groups : group;
    const index = j ?? i;
    const [item] = collection.splice(index, 1);
    removed = { group, collection, index, item };
    render();
    undo.focus();
  }
  undo.onclick = () => {
    const { group, collection, index, item } = removed;
    collection.splice(index, 0, item);
    removed = null;
    render(group);
  };
  function orderControls(group, i) {
    const tools = element("div", null, "draft-tools draft-position-actions");
    for (const [offset, label] of [
      [-1, "Move up"],
      [1, "Move down"],
    ]) {
      const move = button(
        label,
        "down",
        () => {
          groups.splice(i, 1);
          groups.splice(i + offset, 0, group);
          render(group);
        },
        true,
      );
      move.disabled = !groups[i + offset];
      if (offset < 0) move.dataset.up = "";
      tools.append(move);
    }
    const drop = button("Remove position", "close", () => remove(i), true);
    drop.dataset.remove = "";
    tools.append(drop);
    return tools;
  }
  function exerciseLabel(selection, subtitle) {
    const label = element("span", null, "draft-exercise");
    const title = element("span", selection.name);
    title.append(element("small", subtitle));
    label.append(thumbnail(selection), title);
    return label;
  }
  function position(group, i) {
    const details = element("details");
    details.open = expanded.has(group);
    const summary = element("summary");
    const number = "Position " + String(i + 1).padStart(2, "0");
    const alternatives = group.length - 1;
    const index = element(
      "span",
      number + (alternatives ? " · " + group.length + " choices" : ""),
      "tag",
    );
    index.append(icon("down"));
    const brief = exerciseLabel(group[0].selection, "");
    brief.append(icon("pen"));
    summary.append(index, brief);
    details.append(summary);
    function updateSummary() {
      const extra = alternatives
        ? " · " +
          alternatives +
          (alternatives === 1 ? " alternative" : " alternatives")
        : "";
      brief.querySelector("small").textContent = dose(group[0]) + extra;
    }
    updateSummary();
    details.ontoggle = () => {
      if (!details.isConnected) return;
      details.open ? expanded.add(group) : expanded.delete(group);
      updateSummary();
      toggleLabel();
    };
    group.forEach((choice, j) => {
      if (j) details.append(element("p", "or", "tag"));
      const option = element("div", null, "draft-choice");
      const head = element("div", null, "draft-tools");
      head.tabIndex = -1;
      head.append(
        exerciseLabel(choice.selection, describe(choice.selection)),
        button("Replace exercise", "swap", () => choose(group, j), true),
      );
      if (alternatives) {
        const drop = button("Remove choice", "close", () => remove(i, j), true);
        drop.dataset.remove = "";
        head.append(drop);
      }
      option.append(head, targets(choice));
      details.append(option);
    });
    details.append(button("Add alternative", "plus", () => choose(group)));
    const row = element("article", null, "draft-row");
    row.setAttribute("aria-label", number);
    row.append(orderControls(group, i), details);
    return row;
  }
  function render(focus) {
    let active;
    // The choice numbers in a validation error belong to the previous order.
    if (rejectedChoice) clearError();
    list.replaceChildren();
    caption();
    undo.hidden = !removed;
    groups.forEach((group, i) => {
      const row = position(group, i);
      if (group === focus) active = row.querySelector("summary");
      if (group.includes(focus))
        active = row.querySelectorAll(".draft-choice .draft-tools")[
          group.indexOf(focus)
        ];
      list.append(row);
    });
    toggleLabel();
    active?.focus();
  }
  function load(draft) {
    for (const key of ["name", "notes", "cover", "role"])
      if (controls[key] && draft[key] != null) controls[key].value = draft[key];
    groups = draft.choices;
    origin = {
      template_id: draft.template_id || "",
      template_revision: draft.template_revision || "",
    };
    removed = null;
    clearError();
    render();
  }
  const existing = byId("existing-choices");
  if (existing) load({ choices: JSON.parse(existing.value) });
  window.loadWorkoutDraft = (draft) => {
    load(structuredClone(draft));
    byId("draft-submit").textContent = "Update workout";
    byId("draft-kind").textContent = "Edit Workout";
  };
  templatePicker("/workouts/templates/", (id, data) => {
    const previous = {
      ...Object.fromEntries(new FormData(form)),
      ...origin,
      choices: groups,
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
  const cancel = byId("cancel-draft");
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
      groups.map((group) => group.map((choice) => choice.fields)),
    );
  }
  form.onsubmit = async (event) => {
    event.preventDefault();
    const save = document.querySelector('[form="workout-draft"]');
    if (save.disabled) return;
    const data = new FormData(form);
    for (const [k, v] of Object.entries(origin)) data.set(k, v);
    data.set("positions", positions());
    save.disabled = true;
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
            rejectedChoice =
              section.querySelectorAll(".draft-choice")[invalid[2] - 1];
            rejectedChoice?.querySelector(".draft-tools").focus();
          }
        }
      } else if (cancel)
        finish({ ...Object.fromEntries(data), choices: groups });
      else if (res.redirected) location.replace(res.url);
      else error.textContent = "Check your sign-in and retry.";
    } catch {
      error.textContent = "Unable to save. Please retry.";
    } finally {
      save.disabled = false;
    }
  };
  caption();
})();

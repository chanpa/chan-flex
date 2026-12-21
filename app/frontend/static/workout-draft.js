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
  let groups = [],
    origin = {},
    removed = null;
  function element(tag, text, style) {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (style) el.className = style;
    return el;
  }
  function button(label, action, style = "accent-text") {
    const b = element("button", label, style);
    b.type = "button";
    b.onclick = action;
    return b;
  }
  function caption() {
    form.querySelector("h1").textContent =
      controls.name.value.trim() || "New Workout";
    form
      .querySelector("header")
      .style.setProperty("--art", "var(--cover-" + controls.cover.value + ")");
    byId("draft-count").textContent =
      groups.length + (groups.length === 1 ? " exercise" : " exercises");
    byId("exercise-count").textContent = groups.length;
  }
  form.oninput = caption;
  function targets({ selection, fields }) {
    const grid = element("div", null, "draft-targets");
    function field(key, title, required = false) {
      const label = element("label", title);
      const input = element(
        key === "side" ? "select" : key === "notes" ? "textarea" : "input",
      );
      input.className = "input-field";
      if (key === "side") {
        for (const [value, name] of Object.entries({
          together: "Together",
          left: "Left only",
          right: "Right only",
          separate: "Each separately",
        }))
          input.add(new Option(name, value));
      } else if (key === "notes") {
        input.rows = 2;
        label.className = "draft-note";
      } else if (key !== "duration") {
        input.type = "number";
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
      field("load_kg", "Load (kg)");
      field("rest_seconds", "Rest (s)");
      field("side", "Side");
    }
    field("notes", "Coaching notes");
    return grid;
  }
  function describe(ex) {
    return [
      ex.name,
      ex.private ? "Private" : ex.source,
      ex.author,
      ex.equipment,
      ex.strength_unit,
    ]
      .filter(Boolean)
      .join(" · ");
  }
  function thumbnail(item) {
    const image = byId(
      item.exercise_type === "cardio" ? "cardio-thumbnail" : "muscle-thumbnail",
    ).content.firstElementChild.cloneNode(true);
    for (const [muscle, color] of Object.entries(item.colors || {}))
      image.style.setProperty("--" + muscle, color);
    return image;
  }
  async function exercises(collection, scope, q, offset, signal) {
    const params = new URLSearchParams({ collection, q, offset });
    if (scope === "Holds") params.set("holds", "true");
    else if (scope !== "All") params.set("type", scope.toLowerCase());
    const response = await fetch("/exercises/search?" + params, { signal });
    if (!response.ok) throw Error();
    const { items, total } = await response.json();
    return {
      total,
      items: items.map((item) => {
        const cardio = item.exercise_type === "cardio";
        const image = thumbnail(item);
        const type = cardio
          ? "Cardio"
          : item.strength_unit === "seconds"
            ? "Hold"
            : "Strength";
        return {
          key: item.id,
          item,
          name: item.name,
          image,
          detail: [
            type,
            item.equipment?.replaceAll("_", " "),
            item.private ? "Private" : item.source,
            item.author,
          ]
            .filter(Boolean)
            .join(" · "),
        };
      }),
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
  function choose(group, index) {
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
          choices.forEach((choice, i) => {
            choice.closed = i !== 0;
            groups.push([choice]);
          });
        } else if (index === undefined) group.push(choices[0]);
        else group[index] = choices[0];
        render(choices[0]);
      },
      !!group,
    );
    byId("private-choice").onclick = () =>
      openPrivateExercise((item) => finish([item]), search.value);
  }
  byId("add-choice").onclick = () => choose();
  byId("add-choice").disabled = false;
  const toggle = byId("toggle-targets");
  function toggleLabel() {
    toggle.hidden = !groups.length;
    const closed = list.querySelector("details:not([open])");
    const label = closed ? "Expand all targets" : "Collapse targets";
    toggle.title = label;
    toggle.setAttribute("aria-label", label);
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
    if (selection.exercise_type === "cardio")
      return (
        [
          fields.duration,
          fields.distance &&
            fields.distance + " " + (selection.distance_unit || "unit unknown"),
        ]
          .filter(Boolean)
          .join(" · ") || "Set cardio targets"
      );
    const count =
      selection.strength_unit === "seconds"
        ? fields.seconds + " s"
        : fields.reps + " reps";
    return (
      fields.sets +
      " × " +
      count +
      (fields.load_kg ? " · " + fields.load_kg + " kg" : "")
    );
  }
  function render(focus) {
    let focusSummary;
    list.replaceChildren();
    caption();
    undo.hidden = !removed;
    form.querySelector(".draft-empty").hidden = !!groups.length;
    groups.forEach((group, i) => {
      const row = element("article", null, "draft-row");
      const head = element("div", null, "draft-tools");
      head.append(
        element(
          "strong",
          "Position " + String(i + 1).padStart(2, "0"),
          "tag accent-text",
        ),
      );
      for (const [offset, label] of [
        [-1, "↑ Move up"],
        [1, "↓ Move down"],
      ]) {
        if (groups[i + offset])
          head.append(
            button(label, () => {
              groups.splice(i, 1);
              groups.splice(i + offset, 0, group);
              render(group[0]);
            }),
          );
      }
      row.append(head);
      group.forEach((choice, j) => {
        if (j) row.append(element("p", "or", "tag text-muted"));
        const details = element("details");
        details.open = !choice.closed;
        const summary = element("summary");
        const image = thumbnail(choice.selection);
        image.classList.add("order-art");
        const title = element("span", describe(choice.selection));
        const prescription = element("small", dose(choice));
        title.append(prescription);
        summary.append(image, title);
        details.ontoggle = () => {
          if (!details.isConnected) return;
          choice.closed = !details.open;
          prescription.textContent = dose(choice);
          toggleLabel();
        };
        const actions = element("div", null, "draft-tools");
        actions.append(
          button("Replace", () => choose(group, j)),
          button("Remove choice", () => {
            removed = { choice, group, i, j };
            group.splice(j, 1);
            if (!group.length) groups.splice(i, 1);
            render();
            undo.focus();
          }),
        );
        details.append(summary, targets(choice), actions);
        if (focus === choice) focusSummary = summary;
        row.append(details);
      });
      row.append(button("+ Add alternative", () => choose(group)));
      list.append(row);
    });
    toggleLabel();
    focusSummary?.focus();
  }
  undo.onclick = () => {
    const { group, choice, i, j } = removed;
    if (!groups.includes(group)) groups.splice(i, 0, group);
    group.splice(j, 0, choice);
    removed = null;
    render(choice);
  };
  function load(draft) {
    for (const key of ["name", "notes", "cover", "role"])
      if (controls[key] && draft[key] != null) controls[key].value = draft[key];
    groups = structuredClone(draft.choices);
    origin = {
      template_id: draft.template_id || "",
      template_revision: draft.template_revision || "",
    };
    removed = null;
    error.textContent = "";
    render();
  }
  const existing = byId("existing-choices");
  if (existing) load({ choices: JSON.parse(existing.value) });
  window.loadWorkoutDraft = load;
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
  form.onsubmit = async (event) => {
    event.preventDefault();
    const save = document.querySelector('[form="workout-draft"]');
    if (save.disabled) return;
    const data = new FormData(form);
    for (const [k, v] of Object.entries(origin)) data.set(k, v);
    data.set(
      "positions",
      JSON.stringify(
        groups.map((group) => group.map((choice) => choice.fields)),
      ),
    );
    save.disabled = true;
    error.textContent = "";
    try {
      const res = await fetch(
        cancel ? "/workouts/validate-draft" : form.action,
        { method: "POST", headers: { Accept: "application/json" }, body: data },
      );
      if (!res.ok) {
        const body = await res.json().catch(() => null);
        error.textContent = body?.detail || "Check your choices and try again.";
        const invalid = error.textContent.match(
          /^Exercise (\d+), choice (\d+)/,
        );
        if (invalid) {
          const section =
            list.children[invalid[1] - 1]?.querySelectorAll("details")[
              invalid[2] - 1
            ];
          if (section) {
            section.open = true;
            section.querySelector("summary").focus();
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

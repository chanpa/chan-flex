(() => {
  const byId = (id) => document.getElementById(id);
  const form = byId("workout-draft"),
    controls = form.elements;
  const labels = JSON.parse(form.dataset.measurements);
  const list = byId("positions"),
    undo = byId("undo"),
    error = byId("draft-error");
  const picker = byId("choose-exercise"),
    search = picker.querySelector("input"),
    results = byId("draft-results");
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
    if (selection.exercise_type === "cardio") {
      for (const key of selection.target_measurements) {
        const title =
          key === "duration"
            ? "Duration (hh:mm:ss)"
            : key === "distance"
              ? "Distance (" + selection.distance_unit + ")"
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
  function choose(group, index) {
    function select(selection) {
      picker.close();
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
      const choice = { selection, fields };
      if (!group) {
        group = [choice];
        groups.push(group);
      } else if (index === undefined) group.push(choice);
      else group[index] = choice;
      render(choice);
    }
    byId("private-choice").onclick = () =>
      openPrivateExercise(select, search.value);
    search.value = "";
    search.oninput = async () => {
      const query = search.value;
      results.textContent = "Searching…";
      try {
        const response = await fetch(
          "/exercises/search?q=" + encodeURIComponent(query),
        );
        const matches = await response.json();
        if (search.value !== query || !picker.open) return;
        results.replaceChildren(
          ...matches.map((ex) =>
            button(describe(ex), () => select(ex), "draft-result"),
          ),
        );
        if (!matches.length)
          results.textContent =
            "No matches. Create a private Exercise or try another name.";
      } catch {
        results.textContent = "Could not load Exercises. Try searching again.";
      }
    };
    picker.showModal();
    search.oninput();
  }
  byId("add-choice").onclick = () => choose();
  function render(focus) {
    list.replaceChildren();
    caption();
    undo.hidden = !removed;
    form.querySelector(".draft-empty").hidden = !!groups.length;
    groups.forEach((group, i) => {
      const row = element("article", null, "draft-row");
      const head = element("div", null, "draft-tools");
      head.append(
        element("strong", String(i + 1).padStart(2, "0"), "tag accent-text"),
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
        details.ontoggle = () => (choice.closed = !details.open);
        const summary = element("summary", describe(choice.selection));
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
        if (focus === choice) requestAnimationFrame(() => summary.focus());
        row.append(details);
      });
      row.append(button("+ Add alternative", () => choose(group)));
      list.append(row);
    });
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
    groups = draft.choices;
    origin = {
      template_id: draft.template_id || "",
      template_revision: draft.template_revision || "",
    };
    removed = null;
    error.textContent = "";
    render();
  }
  window.loadWorkoutDraft = load;
  const templates = byId("choose-template"),
    options = byId("template-list"),
    preview = byId("template-preview");
  function resetTemplates() {
    options.hidden = false;
    preview.replaceChildren();
    templates.scrollTop = 0;
  }
  byId("templates").onclick = () => {
    resetTemplates();
    templates.showModal();
  };
  options.onclick = async (event) => {
    const id = event.target.dataset.template;
    if (!id) return;
    options.hidden = true;
    templates.scrollTop = 0;
    preview.textContent = "Loading…";
    try {
      const response = await fetch(
        "/workouts/templates/" + encodeURIComponent(id),
      );
      if (!response.ok) throw Error();
      preview.innerHTML = await response.text();
      const data = preview.querySelector("[data-choices]").dataset;
      for (const link of preview.querySelectorAll("a")) link.target = "_blank";
      byId("back-templates").onclick = resetTemplates;
      byId("replace-draft").onclick = () => {
        load({
          ...data,
          choices: JSON.parse(data.choices),
          template_id: id,
          template_revision: data.revision,
        });
        templates.close();
        controls.name.focus();
      };
    } catch {
      preview.replaceChildren(
        element("p", "Template unavailable. Choose another."),
        button("Back", resetTemplates),
      );
    }
  };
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
    if (!cancel && !groups.length && !origin.template_id) return;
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
      } else if (cancel)
        finish({ ...Object.fromEntries(data), choices: groups });
      else if (res.redirected) location.assign(res.url);
      else error.textContent = "Check your sign-in and retry.";
    } catch {
      error.textContent = "Unable to save. Please retry.";
    } finally {
      save.disabled = false;
    }
  };
  caption();
})();

function programDraft() {
  const form = document.getElementById("program-draft");
  const rows = JSON.parse(
    document.getElementById("existing-placements")?.dataset.rows || "[]",
  );
  const state = {
    form,
    rows,
    initialCount: rows.length,
    expanded: new WeakSet(),
    list: document.getElementById("placements"),
    undo: document.getElementById("undo"),
  };
  form.oninput = () => draftSummary(state);
  bindNestedWorkout(state);
  bindWorkoutPicker(state);
  if (document.getElementById("templates")) bindProgramReplacement(state);
  bindProgramSave(state);
  showPlacements(state);
}
programDraft();

function draftSummary({ form, rows }) {
  const fields = form.elements;
  const n = rows.length,
    weeks = fields.duration_weeks.value;
  const title = form.querySelector("h1");
  title.textContent =
    fields.name.value.trim() ||
    (fields.edit_revision ? "Edit Program" : "New Program");
  title.classList.toggle("long", title.textContent.length > 25);
  form
    .querySelector("header")
    .style.setProperty("--art", "var(--cover-" + fields.cover.value + ")");
  document.getElementById("count").textContent = n;
  const rest = Number(fields.rest_days.value);
  document.getElementById("recovery-preview").textContent = !fields.rest_days
    .validity.valid
    ? ""
    : rest
      ? "After a Regular Workout, allow " +
        rest +
        (rest === 1 ? " full rest day." : " full rest days.")
      : "No delay between sessions.";
  const duration = weeks
    ? weeks + (weeks === "1" ? " week" : " weeks")
    : "Open-ended";
  document.getElementById("summary").textContent =
    duration + " · " + n + (n === 1 ? " workout" : " workouts");
}

function showRotation({ list, rows }) {
  const week = document.getElementById("draft-week");
  const regular = [];
  rows.forEach((row, i) => {
    const el = list.children[i];
    const inRotation = row.role === "regular";
    if (inRotation) regular.push(row);
    el.querySelector("[data-number]").textContent = inRotation
      ? String(regular.length).padStart(2, "0")
      : "";
    const count = row.choices?.length ?? row.position_count;
    el.querySelector("small").textContent =
      (inRotation ? "Regular" : "Supplementary") +
      " · " +
      count +
      (count === 1 ? " exercise" : " exercises");
  });

  week.hidden = !regular.length;
  document.getElementById("week-help").textContent = regular.length
    ? "Assign regular workouts or leave days flexible."
    : "Add a regular workout to assign it to weekdays here.";
  const names = regular.map((row) => row.name);
  const numberOptions =
    new Set(names).size !== names.length || names.includes("Flexible");
  for (const select of week.querySelectorAll("select")) {
    const day = select.dataset.day;
    select.replaceChildren(new Option("Flexible", ""));
    regular.forEach((row, i) => {
      const label = numberOptions ? i + 1 + " · " + row.name : row.name;
      select.add(new Option(label, i, false, row.days?.includes(day)));
    });
    select.onchange = () => {
      for (const row of rows)
        row.days = (row.days || []).filter((d) => d !== day);
      if (select.value) regular[select.value].days.push(day);
    };
  }
}

function showPlacements(state) {
  const { rows, list, expanded, initialCount } = state;
  draftSummary(state);
  if (document.getElementById("archive-note"))
    document.getElementById("archive-note").hidden =
      rows.filter((row) => row.existing).length === initialCount;
  list.replaceChildren();
  rows.forEach((row, i) => {
    const el = document
      .getElementById("placement")
      .content.firstElementChild.cloneNode(true);
    const get = (selector) => el.querySelector(selector);
    const details = get("details");
    details.style.setProperty("--art", "var(--cover-" + (row.cover || 0) + ")");
    details.open = expanded.has(row);
    details.ontoggle = () => {
      if (el.isConnected)
        details.open ? expanded.add(row) : expanded.delete(row);
    };
    get("strong").textContent = row.name;
    get(".draft-tools").setAttribute("aria-label", row.name);
    bindPlacementOrder(state, get, row, i);
    bindPlacementRole(state, get, row);
    get("[data-edit]").hidden = !row.choices;
    get("[data-edit]").onclick = () => state.openEditor(row);
    list.append(el);
  });
  showRotation(state);
}

function bindPlacementOrder(state, get, row, i) {
  const { rows, list, undo } = state;
  function move(to) {
    rows.splice(i, 1);
    rows.splice(to, 0, row);
    showPlacements(state);
    list.children[to].querySelector("summary").focus();
  }
  get("[data-up]").disabled = i === 0;
  get("[data-down]").disabled = i === rows.length - 1;
  get("[data-up]").onclick = () => move(i - 1);
  get("[data-down]").onclick = () => move(i + 1);
  if (row.existing)
    get("[data-remove]").title = "Remove and archive when saved";
  get("[data-remove]").onclick = () => {
    undo.hidden = false;
    undo.onclick = () => {
      // Keep any days reassigned while this placement was removed.
      row.days = row.days?.filter(
        (day) => !rows.some((item) => item.days?.includes(day)),
      );
      rows.splice(i, 0, row);
      undo.hidden = true;
      showPlacements(state);
      list.children[i].querySelector("summary").focus();
    };
    undo.focus();
    rows.splice(i, 1);
    showPlacements(state);
  };
}

function bindPlacementRole(state, get, row) {
  const role = get("select"),
    every = get("input[type=number]");
  role.value = row.role;
  function showRole() {
    const regular = row.role === "regular";
    get("[data-reminder]").hidden = every.disabled = !!row.existing || regular;
    get("[data-role-help]").textContent = regular
      ? "In the rotation. Assign weekdays under Schedule & recovery."
      : "Optional, outside the rotation." +
        (row.existing ? " Manage reminders on the workout." : "");
  }
  showRole();
  role.onchange = () => {
    row.role = role.value;
    showRole();
    showRotation(state);
  };
  every.value = row.every || "";
  every.oninput = () => (row.every = every.value);
}

function bindNestedWorkout(state) {
  const { list } = state;
  let editing = null;
  const dialog = document.getElementById("child-editor"),
    frame = dialog.querySelector("iframe");
  function openEditor(row) {
    editing = row;
    frame.onload = () => {
      if (!dialog.open) return;
      if (row) frame.contentWindow.loadWorkoutDraft(row);
      frame.contentDocument?.getElementById("name")?.focus();
    };
    // Frame navigations also enter browser history and can reopen a spent draft.
    frame.contentWindow.location.replace("/workouts/new?nested=1");
    dialog.showModal();
  }
  dialog.onclose = () => {
    if (dialog.open) return;
    frame.onload = null;
    frame.contentWindow.location.replace("about:blank");
  };
  state.openEditor = openEditor;
  document.getElementById("new").onclick = () => openEditor(null);
  document.getElementById("new").disabled = false;
  window.addEventListener("message", (event) => {
    if (
      !dialog.open ||
      event.source !== frame.contentWindow ||
      event.origin !== location.origin ||
      event.data?.type !== "workout-draft"
    )
      return;
    const row = event.data.draft;
    dialog.close();
    if (!row) return;
    if (editing) Object.assign(editing, row);
    else state.rows.push(row);
    showPlacements(state);
    list.children[state.rows.indexOf(editing || row)]
      .querySelector("summary")
      .focus();
  });
}

function bindWorkoutPicker(state) {
  const { list } = state;
  function workouts(source, scope, query) {
    const selector = source === "Library" ? "[data-library]" : "[data-listing]";
    const options = document
      .getElementById("workout-options")
      .content.querySelectorAll(selector);
    const items = [];
    for (const option of options) {
      const { library, listing, name, revision, role } = option.dataset;
      const detail = option.textContent.trim();
      if (!(name + " " + detail).toLowerCase().includes(query.toLowerCase()))
        continue;
      const image = document.createElement("span");
      image.dataset.cover = option.dataset.cover;
      items.push({
        key: source + (library || listing),
        name,
        detail,
        image,
        item: {
          name,
          cover: option.dataset.cover,
          position_count: Number(option.dataset.count),
          revision,
          role: role || "regular",
          ...(library ? { library_id: library } : { listing_id: listing }),
        },
      });
    }
    return { items, total: items.length };
  }
  document.getElementById("add").onclick = () =>
    draftPicker("workout", workouts, (items) => {
      const first = state.rows.length;
      state.rows.push(...items);
      showPlacements(state);
      list.children[first].querySelector("summary").focus();
    });
}

function bindProgramReplacement(state) {
  const { form, undo } = state;
  const fields = form.elements;
  templatePicker("/programs/templates/", (id, data) => {
    const previous = Object.fromEntries(new FormData(form));
    const placements = state.rows;
    const snapshot = JSON.parse(data.snapshot);
    form.reset();
    undo.hidden = true;
    fields.program_template.value = id;
    fields.program_revision.value = data.revision;
    for (const key of [
      "description",
      "duration_weeks",
      "progression",
      "rest_days",
      "setup",
    ])
      fields[key].value = snapshot[key] ?? "";
    fields.name.value = (snapshot.name + " copy").slice(0, 100);
    fields.cover.value = snapshot.cover || "0";
    state.rows = snapshot.workouts.map((item, index) => ({
      index: String(index),
      name: item.name,
      cover: String(item.cover || 0),
      position_count: item.exercises.length,
      role: item.role || "regular",
      days: item.days || [],
      every: item.every || "",
    }));
    showPlacements(state);
    fields.name.focus();
    return () => {
      for (const [key, value] of Object.entries(previous))
        fields[key].value = value;
      state.rows = placements;
      undo.hidden = true;
      showPlacements(state);
      fields.name.focus();
    };
  });
}

function bindProgramSave(state) {
  const { form } = state;
  form.addEventListener(
    "invalid",
    (event) => {
      const section = event.target.closest("details");
      if (section) section.open = true;
    },
    true,
  );
  form.onsubmit = async (event) => {
    event.preventDefault();
    const save = form.querySelector("button[type=submit]");
    if (save.disabled) return;
    setSaving(save, true);
    const error = document.getElementById("placements-error");
    for (const alert of form.querySelectorAll("[role=alert]"))
      alert.textContent = "";
    for (const field of form.querySelectorAll("[aria-invalid]"))
      field.removeAttribute("aria-invalid");
    const data = new FormData(form);
    data.set(
      "placements",
      JSON.stringify(
        state.rows.map(({ choices, position_count, days, every, ...row }) => ({
          ...row,
          ...(row.role === "regular" ? { days } : { every }),
        })),
      ),
    );
    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: data,
      });
      if (
        res.redirected &&
        res.ok &&
        new URL(res.url).pathname.startsWith("/programs/")
      ) {
        location.replace(res.url);
        return;
      }
      const { detail } = await res.json();
      if (!detail || typeof detail !== "object") throw Error();
      for (const [key, message] of Object.entries(detail)) {
        const alert = document.getElementById(key + "-error") || error;
        alert.textContent = message;
        form.elements.namedItem(key)?.setAttribute("aria-invalid", "true");
        const section = alert.closest("details");
        if (section) section.open = true;
      }
      form
        .querySelector("[role=alert]:not(:empty)")
        ?.scrollIntoView({ block: "center" });
    } catch {
      error.textContent = "Unable to save. Please retry.";
    }
    setSaving(save, false);
  };
}

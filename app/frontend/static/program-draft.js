(() => {
  const byId = (id) => document.getElementById(id);
  const form = byId("program-draft"),
    fields = form.elements;
  const picker = byId("picker"),
    search = picker.querySelector("input"),
    preview = byId("template-preview");
  const dialog = byId("child-editor"),
    frame = dialog.querySelector("iframe");
  const undo = byId("undo");
  const folded = new WeakSet();
  let rows = [],
    editing = null;

  function summary() {
    const n = rows.length,
      weeks = fields.duration_weeks.value;
    form.querySelector("h1").textContent =
      fields.name.value.trim() || "New Program";
    form
      .querySelector("header")
      .style.setProperty("--art", "var(--cover-" + fields.cover.value + ")");
    byId("count").textContent = n;
    const rest = Number(fields.rest_days.value);
    byId("recovery-preview").textContent = !fields.rest_days.validity.valid
      ? ""
      : rest
        ? "After a Regular Workout, allow " +
          rest +
          (rest === 1 ? " full rest day." : " full rest days.")
        : "No delay between sessions.";
    const duration = weeks
      ? weeks + (weeks === "1" ? " week" : " weeks")
      : "Open-ended";
    byId("summary").textContent =
      duration + " · " + n + (n === 1 ? " workout" : " workouts");
  }
  form.oninput = summary;
  function showRows() {
    summary();
    form.querySelector(".draft-empty").hidden = rows.length !== 0;
    const list = byId("placements");
    list.replaceChildren();
    rows.forEach((row, i) => {
      const el = byId("placement").content.firstElementChild.cloneNode(true);
      const get = (selector) => el.querySelector(selector);
      el.style.setProperty("--art", "var(--cover-" + (row.cover || 0) + ")");
      el.open = !folded.has(row);
      el.ontoggle = () => {
        if (el.isConnected) el.open ? folded.delete(row) : folded.add(row);
      };
      get("strong").textContent = i + 1 + " · " + row.name;
      function move(to) {
        rows.splice(i, 1);
        rows.splice(to, 0, row);
        showRows();
        list.children[to].querySelector("summary").focus();
      }
      get("[data-up]").disabled = i === 0;
      get("[data-down]").disabled = i === rows.length - 1;
      get("[data-up]").onclick = () => move(i - 1);
      get("[data-down]").onclick = () => move(i + 1);
      get("[data-remove]").onclick = () => {
        undo.hidden = false;
        undo.onclick = () => {
          rows.splice(i, 0, row);
          undo.hidden = true;
          showRows();
          list.children[i].querySelector("summary").focus();
        };
        undo.focus();
        rows.splice(i, 1);
        showRows();
      };
      get("[data-edit]").hidden = !row.choices;
      get("[data-edit]").onclick = () => openEditor(row);
      const role = get("select"),
        every = get("input[type=number]");
      role.value = row.role;
      role.onchange = () => {
        row.role = role.value;
        get("fieldset").hidden = row.role !== "regular";
        get("[data-reminder]").hidden = every.disabled = row.role === "regular";
      };
      role.onchange();
      every.value = row.every || "";
      every.oninput = () => (row.every = every.value);
      for (const check of el.querySelectorAll("input[type=checkbox]")) {
        check.checked = row.days?.includes(check.value);
        check.onchange = () =>
          (row.days = Array.from(
            el.querySelectorAll(":checked[type=checkbox]"),
            (c) => c.value,
          ));
      }
      list.append(el);
    });
  }
  function openEditor(row) {
    editing = row;
    frame.onload = () => {
      if (row && dialog.open) frame.contentWindow.loadWorkoutDraft(row);
    };
    // Frame navigations also enter browser history and can reopen a spent draft.
    frame.contentWindow.location.replace("/workouts/new?nested=1");
    dialog.showModal();
  }
  dialog.onclose = () => {
    frame.onload = null;
    frame.contentWindow.location.replace("about:blank");
  };
  byId("new").onclick = () => openEditor(null);
  byId("new").disabled = false;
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
    else rows.push(row);
    showRows();
  });

  search.oninput = () => {
    for (const result of picker.querySelectorAll(".draft-result"))
      result.hidden = !result.textContent
        .toLowerCase()
        .includes(search.value.trim().toLowerCase());
  };
  byId("templates").onclick = () => {
    search.hidden = false;
    search.value = "";
    search.oninput();
    byId("program-list").hidden = false;
    preview.replaceChildren();
    picker.showModal();
    search.focus();
  };
  function workouts(source, scope, query) {
    const selector = source === "Library" ? "[data-library]" : "[data-listing]";
    const options = byId("workout-options").content.querySelectorAll(selector);
    const items = [];
    for (const option of options) {
      const { library, listing, name, revision, role } = option.dataset;
      const detail = option.textContent.trim();
      if (!(name + " " + detail).toLowerCase().includes(query.toLowerCase()))
        continue;
      const image = document.createElement("span");
      image.style.backgroundImage = option.style.backgroundImage;
      items.push({
        key: source + (library || listing),
        name,
        detail,
        image,
        item: {
          name,
          cover: option.dataset.cover,
          revision,
          role: role || "regular",
          ...(library ? { library_id: library } : { listing_id: listing }),
        },
      });
    }
    return { items, total: items.length };
  }
  byId("add").onclick = () =>
    draftPicker("workout", workouts, (items) => {
      const first = rows.length;
      rows.push(...items);
      showRows();
      byId("placements").children[first].querySelector("select").focus();
    });
  byId("program-list").onclick = (event) => {
    const id = event.target.dataset.program;
    if (!id) return;
    openDraftTemplate(event.target, "/programs/templates/", id, () => {
      const data = preview.querySelector("[data-snapshot]").dataset;
      const snapshot = JSON.parse(data.snapshot);
      byId("replace").onclick = () => {
        form.reset();
        undo.hidden = true;
        fields.program_template.value = id;
        fields.program_revision.value = data.revision;
        for (const key of [
          "description",
          "duration_weeks",
          "progression",
          "rest_days",
        ])
          fields[key].value = snapshot[key] ?? "";
        fields.name.value = (snapshot.name + " copy").slice(0, 100);
        fields.cover.value = snapshot.cover || "0";
        rows = snapshot.workouts.map((item, index) => ({
          index: String(index),
          name: item.name,
          cover: item.cover,
          role: item.role || "regular",
        }));
        picker.close();
        showRows();
        fields.name.focus();
      };
    });
  };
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
    save.disabled = true;
    const error = byId("placements-error");
    for (const alert of form.querySelectorAll("[role=alert]"))
      alert.textContent = "";
    const data = new FormData(form);
    data.set(
      "placements",
      JSON.stringify(
        rows.map(({ choices, days, every, ...row }) => ({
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
        const alert = byId(key + "-error") || error;
        alert.textContent = message;
        const section = alert.closest("details");
        if (section) section.open = true;
      }
      form
        .querySelector("[role=alert]:not(:empty)")
        ?.scrollIntoView({ block: "center" });
    } catch {
      error.textContent = "Unable to save. Please retry.";
    }
    save.disabled = false;
  };
  showRows();
})();

(() => {
  const byId = (id) => document.getElementById(id);
  const form = byId("program-draft"),
    fields = form.elements;
  const picker = byId("picker"),
    search = picker.querySelector("input"),
    preview = byId("template-preview");
  const dialog = byId("child-editor"),
    frame = dialog.querySelector("iframe");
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
    byId("summary").textContent =
      n +
      " workout" +
      (n === 1 ? "" : "s") +
      " · " +
      (weeks ? weeks + " weeks" : "Open-ended");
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
      get("strong").textContent = i + 1 + " · " + row.name;
      function move(to) {
        rows.splice(i, 1);
        rows.splice(to, 0, row);
        showRows();
        list.children[to].querySelector("select").focus();
      }
      get("[data-up]").disabled = i === 0;
      get("[data-down]").disabled = i === rows.length - 1;
      get("[data-up]").onclick = () => move(i - 1);
      get("[data-down]").onclick = () => move(i + 1);
      get("[data-remove]").onclick = () => {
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
    frame.src = "/workouts/new?nested=1";
    dialog.showModal();
  }
  dialog.onclose = () => {
    frame.onload = null;
    frame.src = "about:blank";
  };
  byId("new").onclick = () => openEditor(null);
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

  function source(library) {
    byId("library").hidden = !library;
    byId("discover").hidden = library;
    byId("library-tab").setAttribute("aria-pressed", library);
    byId("discover-tab").setAttribute("aria-pressed", !library);
  }
  byId("library-tab").onclick = () => source(true);
  byId("discover-tab").onclick = () => source(false);
  search.oninput = () => {
    for (const result of picker.querySelectorAll(".draft-result"))
      result.hidden = !result.textContent
        .toLowerCase()
        .includes(search.value.trim().toLowerCase());
  };
  function choose(program) {
    search.hidden = false;
    search.value = "";
    search.oninput();
    byId("program-list").hidden = !program;
    byId("workout-list").hidden = program;
    preview.replaceChildren();
    source(true);
    picker.showModal();
    search.focus();
  }
  byId("add").onclick = () => choose(false);
  byId("templates").onclick = () => choose(true);
  byId("workout-list").onclick = (event) => {
    const { library, listing, name, revision } = event.target.dataset;
    if (!library && !listing) return;
    rows.push({
      name,
      revision,
      role: "regular",
      ...(library ? { library_id: library } : { listing_id: listing }),
    });
    picker.close();
    showRows();
  };
  byId("program-list").onclick = async (event) => {
    const id = event.target.dataset.program;
    if (!id) return;
    search.hidden = true;
    byId("program-list").hidden = true;
    preview.textContent = "Loading…";
    picker.scrollTop = 0;
    try {
      const response = await fetch(
        "/programs/templates/" + encodeURIComponent(id),
      );
      if (!response.ok || response.redirected) throw Error();
      preview.innerHTML = await response.text();
      for (const link of preview.querySelectorAll("a")) link.target = "_blank";
      const data = preview.querySelector("[data-snapshot]").dataset;
      const snapshot = JSON.parse(data.snapshot);
      byId("replace").onclick = () => {
        form.reset();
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
          role: item.role || "regular",
        }));
        picker.close();
        showRows();
        fields.name.focus();
      };
    } catch {
      preview.textContent = "Template unavailable. Choose another.";
    }
  };
  form.onsubmit = async (event) => {
    if (
      !rows.length &&
      !fields.program_template.value &&
      fields.name.value.trim()
    )
      return;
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
        location.assign(res.url);
        return;
      }
      const { detail } = await res.json();
      if (!detail || typeof detail !== "object") throw Error();
      for (const [key, message] of Object.entries(detail)) {
        (byId(key + "-error") || error).textContent = message;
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

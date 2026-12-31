function setupPersonalSchedule() {
  for (const link of document.querySelectorAll(
    "a[data-schedule], button[data-schedule]",
  )) {
    const dialog = document.getElementById(link.dataset.schedule);
    if (!dialog?.showModal) continue;
    link.removeAttribute("disabled");
    link.addEventListener("click", (event) => {
      if (link.href && (event.ctrlKey || event.metaKey || event.shiftKey))
        return;
      event.preventDefault();
      const form = dialog.querySelector('form[method="post"]');
      form.reset();
      dialog.showModal();
      if (link.dataset.weekday)
        form.elements.namedItem(link.dataset.weekday).focus();
    });
  }
  if (location.hash === "#weekly-schedule")
    document.querySelector("button[data-schedule]")?.click();
}
setupPersonalSchedule();

function setupReminderDialogs() {
  for (const dialog of document.querySelectorAll("details > .reminder-sheet")) {
    if (!dialog.showModal) continue;
    const menu = dialog.parentElement;
    const trigger = menu.querySelector("summary");
    trigger.setAttribute("aria-haspopup", "dialog");
    // The same controls work inside the disclosure without JavaScript.
    dialog.firstElementChild.append(
      menu.querySelector("[data-reminder-controls]"),
    );
    document.body.append(dialog);
    function openReminder() {
      if (menu.open && !dialog.open) {
        dialog.showModal();
        dialog.scrollTop = 0;
      }
    }
    menu.addEventListener("toggle", openReminder);
    openReminder();
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener("close", () => {
      if (dialog.open) return;
      menu.open = false;
      // A late close event must not steal focus from the next disclosure.
      if (document.activeElement === document.body)
        trigger.focus({ preventScroll: true });
    });
  }
}
setupReminderDialogs();

function setupReminderReset() {
  const confirmation = document.getElementById("reset-reminder");
  if (!confirmation) return;
  const reset = document.querySelector("[data-reset-reminder]");
  reset.addEventListener("click", () => {
    if (confirmation.showModal) confirmation.showModal();
    else if (confirm(confirmation.querySelector("p").textContent))
      confirmation.querySelector("[value=reset]").click();
  });
  reset.hidden = false;
}
setupReminderReset();

function setupReminderFields() {
  for (const form of document.querySelectorAll("form[data-schedule]")) {
    const { mode, scope, every } = form.elements;
    function updateFields() {
      const cadence = mode.value;
      const unit = cadence === "count" ? "regular workouts" : cadence;
      form.querySelector("[data-unit]").textContent = "(" + unit + ")";
      for (const field of form.querySelectorAll("[data-modes]")) {
        const applicable = field.dataset.modes.split(" ").includes(cadence);
        field.hidden =
          !applicable ||
          (field.hasAttribute("data-selected-programs") &&
            scope.value !== "selected");
        for (const input of field.querySelectorAll("input, select")) {
          input.disabled = field.hidden;
        }
        if (field.matches("fieldset")) {
          const first = field.querySelector("input");
          if (first)
            first.required = !field.hidden && !field.querySelector(":checked");
        }
      }
      every.required = !every.disabled;
    }
    form.addEventListener("change", updateFields);
    window.addEventListener("pageshow", updateFields);
    updateFields();
  }
}
setupReminderFields();

function setupOnDemand() {
  const demand = document.querySelector("#on-demand details");
  for (const link of document.querySelectorAll('a[href="#on-demand"]'))
    link.addEventListener("click", () => (demand.open = true));
}
setupOnDemand();

function previewVisit(form, regular) {
  const minutes = [
    Number(regular.dataset.minutes),
    ...Array.from(
      form.querySelectorAll('input:checked:not([value="omit"])'),
      (input) => Number(input.closest("fieldset").dataset.minutes),
    ),
  ];
  form.querySelector("[data-total]").textContent = minutes.every(Boolean)
    ? " · ~" + minutes.reduce((sum, duration) => sum + duration) + " min"
    : "";
  const ordered = (order) =>
    Array.from(
      form.querySelectorAll('input[value="' + order + '"]:checked'),
      (input) => input.closest("fieldset").dataset.title,
    );
  form.querySelector("output").value = [
    ...ordered("before"),
    regular.textContent,
    ...ordered("after"),
  ].join(" → ");
}

function setupVisit() {
  const dialog = document.querySelector("#visit-plan");
  if (!dialog) return;
  const form = dialog.querySelector('form[method="post"]');
  const regular = dialog.querySelector("strong");
  const placements = Array.from(form.querySelectorAll("fieldset"));
  const titles = placements.map((group) => group.dataset.title);
  for (const { dataset } of placements) {
    if (titles.indexOf(dataset.title) !== titles.lastIndexOf(dataset.title))
      dataset.title += " · " + dataset.program;
  }
  const preview = () => previewVisit(form, regular);
  form.addEventListener("change", preview);
  const actions = [...document.querySelectorAll("[data-pair]")];
  const trigger = document.getElementById("pair-workouts");
  const picker = document.getElementById("visit-workout");
  function choose(action) {
    form.action = action.dataset.visit;
    regular.textContent = action.dataset.pair;
    regular.dataset.minutes = action.dataset.minutes;
    preview();
  }
  function openVisit(action) {
    form.reset();
    choose(action);
    dialog.showModal();
    dialog.scrollTop = 0;
  }
  if (trigger && actions.length) {
    for (const action of actions) {
      const program = action.dataset.program;
      picker.add(new Option(action.dataset.pair + " · " + program));
    }
    picker.parentElement.hidden = actions.length < 2;
    picker.onchange = () => choose(actions[picker.selectedIndex]);
    trigger.hidden = false;
    trigger.onclick = () => openVisit(actions[picker.selectedIndex]);
  } else {
    for (const action of actions) {
      action.hidden = false;
      action.onclick = () => openVisit(action);
    }
  }
}
setupVisit();

function setupAccount() {
  const menu = document.querySelector(".account-menu");
  if (!menu) return;
  const trigger = menu.querySelector("summary");
  const panel = menu.querySelector(".menu-panel");
  const edit = panel.querySelector('a[href="/settings#weekly-goal"]');
  let goalLink;
  const dialog = menu.querySelector("template").content.querySelector("dialog");
  const title = dialog.querySelector("h2");
  const name = title.textContent;
  const close = dialog.querySelector("button");
  const form = dialog.querySelector("form[method=post]");
  const error = form.querySelector('[role="alert"]');
  const toast = document.querySelector(".preference-toast");
  let timer;
  let previous;

  panel.className = "account-links";
  form.before(panel);
  menu.append(dialog);

  function render() {
    const view = history.state?.account;
    // Keep Settings and Workout options as the only forms on their pages.
    if (view === "preferences" || view === "goal") panel.after(form);
    else form.remove();
    if (!view) {
      if (dialog.open) {
        dialog.close();
        menu.open = false;
        (previous === "goal" && goalLink ? goalLink : trigger).focus({
          preventScroll: true,
        });
      }
    } else {
      const editing = view !== "menu";
      title.textContent = editing ? "Training preferences" : name;
      panel.hidden = editing;
      form.reset();
      error.hidden = true;
      menu.open = true;
      if (!dialog.open) dialog.showModal();
      if (previous === "preferences" && !editing) edit.focus();
      else close.focus();
      dialog.scrollTop = 0;
    }
    previous = view;
  }
  function bind(link, account) {
    link.setAttribute("aria-haspopup", "dialog");
    link.addEventListener("click", (event) => {
      if (
        link !== trigger &&
        (event.ctrlKey || event.shiftKey || event.metaKey || event.altKey)
      )
        return;
      event.preventDefault();
      history.pushState({ ...history.state, account }, "");
      render();
    });
  }
  bind(trigger, "menu");
  bind(edit, "preferences");
  document.addEventListener("DOMContentLoaded", () => {
    goalLink = document.querySelector(".goal-ring");
    if (goalLink) bind(goalLink, "goal");
  });
  close.form.onsubmit = (event) => {
    event.preventDefault();
    history.back();
  };
  dialog.onclick = (event) => {
    if (event.target === dialog) history.back();
  };
  dialog.oncancel = (event) => {
    event.preventDefault();
    history.back();
  };
  addEventListener("popstate", render);
  // A native disclosure can already be open when the script arrives.
  if (menu.open && !history.state?.account)
    history.pushState({ ...history.state, account: "menu" }, "");
  render();

  function saved(data) {
    for (const select of form.querySelectorAll("select")) {
      for (const option of select.options)
        option.defaultSelected = option.value === String(data[select.name]);
    }
    form.elements.cues.defaultChecked = data.cues;
    const goal = data.goal;
    const kg = data.grams / 1000;
    panel.querySelector("[data-summary]").textContent =
      `${goal} session${goal === 1 ? "" : "s"} per week · ${kg} kg steps`;
    if (goalLink) {
      const total = goalLink.dataset.total;
      goalLink.setAttribute(
        "aria-label",
        `${total} of ${goal} sessions. Change weekly goal`,
      );
      goalLink.querySelector("small").textContent = " / " + goal;
      goalLink
        .querySelector("[pathLength]")
        .setAttribute(
          "stroke-dasharray",
          Math.min(100, (total * 100) / goal) + " 100",
        );
    }
    for (const id of ["weekly-goal", "weight-step", "hold-preferences"]) {
      const field = document.querySelector(`form#${id} select`);
      if (field) field.value = data[field.name];
    }
    const cues = document.querySelector("#hold-preferences input");
    if (cues) cues.checked = data.cues;
    if (dialog.open) history.go(previous === "preferences" ? -2 : -1);
    toast.textContent = data.detail;
    clearTimeout(timer);
    timer = setTimeout(() => (toast.textContent = ""), 3500);
  }
  form.onsubmit = async (event) => {
    event.preventDefault();
    const data = new FormData(form);
    const button = form.querySelector("button");
    if (button.disabled) return;
    setSaving(button, true);
    error.hidden = true;
    try {
      const response = await fetch(form.action, { method: "POST", body: data });
      const result = await response.json();
      if (response.ok) return saved(result);
      error.textContent = result.detail;
    } catch {
      error.textContent =
        "Could not verify the save. Check Settings and try again.";
    } finally {
      setSaving(button, false);
    }
    error.hidden = false;
  };
}

setupAccount();

function setupTheme() {
  if (!document.querySelector(".theme-switch")) return;
  function updateThemeAction() {
    const label = document.documentElement.classList.contains("light")
      ? "Switch to dark mode"
      : "Switch to light mode";
    const control = document.querySelector(".theme-switch");
    control.setAttribute("aria-label", label);
    control.title = label;
    for (const item of document.querySelectorAll("[data-theme-label]"))
      item.textContent = label;
  }

  window.toggleTheme = () => {
    const light = document.documentElement.classList.toggle("light");
    updateThemeAction();
    try {
      localStorage.setItem("theme", light ? "light" : "dark");
    } catch {
      // Theme changes still work on this page.
    }
  };
  document.addEventListener("DOMContentLoaded", () => {
    for (const button of document.querySelectorAll("[data-theme-action]"))
      button.onclick = window.toggleTheme;
    updateThemeAction();
  });
}
setupTheme();

function setSaving(button, pending) {
  button.disabled = pending;
  button.setAttribute("aria-busy", String(pending));
  const status = button.form.querySelector("[data-saving]");
  if (status) status.textContent = pending ? "Saving…" : "";
}

function guardNativeSave() {
  document.addEventListener("submit", (event) => {
    // Include submitters linked by form=, excluding those owned by another form.
    const buttons = Array.from(event.target.elements).filter((control) =>
      control.matches("button[data-save-once]"),
    );
    if (event.defaultPrevented || !buttons.length) return;
    if (event.submitter && !event.submitter.matches("button[data-save-once]")) return;
    if (buttons.some((button) => button.disabled))
      return event.preventDefault();
    // Named choices must reach the native payload before being disabled.
    const lock = () => buttons.forEach((button) => setSaving(button, true));
    if (event.submitter?.name)
      event.target.addEventListener("formdata", lock, { once: true });
    else lock();
  });
  window.addEventListener("pageshow", () => {
    for (const button of document.querySelectorAll(
      "button[data-save-once][aria-busy=true]",
    ))
      setSaving(button, false);
  });
}
guardNativeSave();

function observeDraftActions() {
  document.addEventListener("DOMContentLoaded", () => {
    const bar = document.querySelector(".draft-actions");
    if (!bar) return;
    new ResizeObserver(() => {
      document.body.style.setProperty("--draft-height", bar.offsetHeight + "px");
    }).observe(bar);
  });
}
observeDraftActions();

function resetInputDialogs() {
  document.addEventListener("beforetoggle", (event) => {
    if (event.newState === "closed" && event.target.matches("dialog.input-dialog"))
      event.target.querySelector("form[method=post]").reset();
  }, true);
}
resetInputDialogs();

function setupCollectionLinks() {
  document.addEventListener("DOMContentLoaded", () => {
    const edit = document.querySelector('.collection-heading a[href="#edit-exercise"]');
    edit?.addEventListener("click", () => {
      document.getElementById("edit-exercise").open = true;
    });

    const back = document.querySelector("#report-back");
    if (!back || !document.referrer || history.length <= 1) return;
    const origin = new URL(document.referrer);
    if (origin.origin !== location.origin || origin.pathname === location.pathname) return;
    const label = {
      progress: "Progress",
      sessions: "Sessions",
      programs: "Library",
      workouts: "Library",
      "": "Dashboard",
    }[origin.pathname.split("/")[1]];
    if (!label) return;
    back.querySelector("span").textContent = "Back to " + label;
    back.href = origin.href;
    back.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      history.back();
    });
  });
}
setupCollectionLinks();

function trainingStart(form, pending) {
  if (pending) form.setAttribute("aria-busy", "true");
  else form.removeAttribute("aria-busy");
  const button = form.querySelector("[data-training-start]");
  if (!button) return;
  setSaving(button, pending);
  // Disabling the submitter drops native dialog focus restoration.
  if (!pending) {
    const sheet = document.querySelector("main > .session-sheet[open]");
    sheet?.addEventListener("close", () => button.focus(), { once: true });
  }
}

function updatePrescription(entry) {
  const summary = entry.querySelector("[data-prescription]");
  const { sets, side } = summary.dataset;
  const parts = [];
  if (sets) {
    const load = entry.querySelector('[name$=".load_kg"]').value;
    const seconds = entry.querySelector('[name$=".seconds"]');
    const effort = seconds
      ? seconds.value + "s"
      : entry.querySelector('[name$=".reps"]').value + " reps";
    parts.push(sets + " × " + effort);
    if (load) parts.push(load + " kg");
    if (side === "separate") parts.push("Each side");
    if (side === "left") parts.push("Left only");
    if (side === "right") parts.push("Right only");
  } else {
    for (const field of entry.querySelectorAll("input")) {
      if (!field.value) continue;
      const unit = field.dataset.unit;
      if (field.type === "text") {
        const minutes = field.value.match(/^(?:(\d+):)?(\d+):00$/);
        if (minutes) {
          parts.push(
            Number(minutes[1] || 0) * 60 + Number(minutes[2]) + " min",
          );
        } else {
          parts.push(
            /^\d+$/.test(field.value) ? field.value + "s" : field.value,
          );
        }
      } else if (unit) {
        parts.push(field.value + (unit === "%" ? "" : " ") + unit);
      } else {
        parts.push(
          field.labels[0].textContent.trim() +
            " " +
            field.value +
            " (unit unknown)",
        );
      }
    }
  }
  summary.textContent = parts.join(" · ") || "Enter duration or distance";
}

function setupTargets(form) {
  const reviewButton = form.querySelector("[data-review]");
  if (!reviewButton) return;
  function updateReview() {
    const changed = new Set();
    for (const field of form.querySelectorAll("details input")) {
      const current = field.dataset.current;
      const sameNumber =
        field.type === "number" &&
        current !== "" &&
        field.valueAsNumber === Number(current);
      if (field.value !== current && !sameNumber)
        changed.add(field.closest("details"));
    }
    reviewButton.disabled = !changed.size;
    reviewButton.textContent = changed.size
      ? "Review " +
        changed.size +
        (changed.size === 1 ? " change" : " changes")
      : "Review changes";
  }
  form.addEventListener("input", (event) => {
    const entry = event.target.closest(".targets-entry");
    entry.querySelector('[role="alert"]')?.remove();
    if (!form.querySelector('.targets-entry [role="alert"]'))
      form.querySelector(':scope > [role="alert"]')?.remove();
    updatePrescription(entry);
    updateReview();
  });
  form.addEventListener(
    "invalid",
    (event) => {
      event.target.closest(".targets-entry").open = true;
    },
    true,
  );
  updateReview();
  form.querySelectorAll("[data-nudge]").forEach((button) => {
    button.addEventListener("click", () => {
      const input = button
        .closest("details")
        .querySelector('input[name$=".load_kg"]');
      if (!input.validity.badInput) {
        input.value = Math.max(
          0,
          Number(
            (
              Number(input.value) +
              Number(button.dataset.nudge) / 1000
            ).toFixed(10),
          ),
        );
        input.dispatchEvent(new Event("input", { bubbles: true }));
      }
    });
  });
}

function showTargetsSaved() {
  const toast = document.querySelector(".preference-toast");
  if (!toast) return;
  const message = "Next targets updated";
  toast.textContent = message;
  setTimeout(() => {
    if (toast.textContent === message) toast.textContent = "";
  }, 3500);
}


function restoreTargets() {
  document.addEventListener("DOMContentLoaded", () => {
    const standalone = document.querySelector(".next-targets form");
    if (standalone) setupTargets(standalone);
    if (history.state?.targetsSaved) {
      const { targetsSaved, ...state } = history.state;
      history.replaceState(state, "");
      showTargetsSaved();
    }
  });
}
restoreTargets();

function openSheet(dismiss) {
  dismiss ??= (dialog) => dialog.close();
  const dialog = document
    .querySelector("#session-sheet")
    .content.firstElementChild.cloneNode(true);
  document.querySelector("main").append(dialog);
  dialog.showModal();
  dialog.querySelector("button").onclick = () => dismiss(dialog);
  dialog.oncancel = (event) => {
    event.preventDefault();
    dismiss(dialog);
  };
  dialog.onclick = (event) => {
    if (event.target === dialog) dismiss(dialog);
  };
  dialog.addEventListener("close", () => dialog.remove());
  return dialog;
}

function displaySheet(dialog, content) {
  dialog.lastElementChild.replaceWith(content);
  const title = content.querySelector("h1");
  title.id = "sheet-title";
  title.tabIndex = -1;
  dialog.setAttribute("aria-labelledby", title.id);
  title.focus();
  dialog.scrollTop = 0;
}

function sheetError(dialog, message) {
  const error = document.createElement("p");
  error.className = "panel";
  error.dataset.sheetError = "";
  error.setAttribute("role", "alert");
  error.textContent = message;
  dialog.lastElementChild.replaceWith(error);
  dialog.querySelector("button").focus();
}

function setupTargetReview() {
  document.addEventListener("click", (event) => {
    const link = event.target.closest('a[href$="/targets"]');
    if (
      !link ||
      link.origin !== location.origin ||
      event.defaultPrevented ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey ||
      event.metaKey ||
      event.button
    )
      return;
    event.preventDefault();
    const dialog = openSheet(() => history.back());
    dialog.classList.add("choice-sheet", "targets-sheet");
    history.pushState({ ...history.state, targets: true }, "");
    let saved = false;
    window.addEventListener(
      "popstate",
      () => {
        dialog.close();
        if (!saved) return;
        if (document.querySelector(".session-report"))
          return showTargetsSaved();
        history.replaceState({ ...history.state, targetsSaved: true }, "");
        location.reload();
      },
      { once: true },
    );
    async function review(options) {
      try {
        const response = await fetch(link.href, options);
        if (!dialog.open) return;
        if (
          response.redirected &&
          response.ok &&
          response.url === link.href.replace(/\/targets$/, "")
        ) {
          saved = true;
          history.back();
          return;
        }
        const page = new DOMParser().parseFromString(
          await response.text(),
          "text/html",
        );
        const form = page.querySelector(".next-targets form");
        if (!form) {
          sheetError(
            dialog,
            page.querySelector("main p.text-muted")?.textContent ||
              "Targets are unavailable. Reload the page and try again.",
          );
          return;
        }
        setupTargets(form);
        form
          .querySelector("[data-cancel]")
          ?.addEventListener("click", (event) => {
            event.preventDefault();
            history.back();
          });
        form.onsubmit = (event) => {
          event.preventDefault();
          const body = new FormData(form, event.submitter);
          form
            .querySelectorAll("button")
            .forEach((button) => setSaving(button, true));
          review({ method: "POST", body });
        };
        form.dataset.reviewPanel = "sheet";
        displaySheet(dialog, form.parentElement);
        const entries = [...form.querySelectorAll(".targets-entry")];
        const selected =
          !options &&
          entries.find(
            (entry) => entry.dataset.exercise === link.dataset.targetExercise,
          );
        if (selected) {
          for (const entry of entries) entry.open = entry === selected;
          selected.querySelector("summary").focus({ preventScroll: true });
        }
        const invalid = form.querySelector('.targets-entry [role="alert"]');
        const expanded = form.querySelector(".targets-entry[open]");
        if (invalid) invalid.closest("details").querySelector("input").focus();
        else if (expanded && expanded !== entries[0])
          expanded.scrollIntoView({ block: "nearest" });
      } catch {
        sheetError(
          dialog,
          "Could not verify targets. Reopen review to check your saved values.",
        );
      }
    }
    review();
  });
}
setupTargetReview();

function guardAvailability() {
  // Check known sessions before opening a confirmation or submitting a pause.
  // The server also checks under lock when availability actually changes.
  document.addEventListener(
    "click",
    (event) => {
      const trigger = event.target.closest(
        "[data-guard-workout], [data-guard-program]",
      );
      if (!trigger) return;
      for (const dialog of document.querySelectorAll(
        "dialog[data-active-workout]",
      )) {
        if (
          dialog.dataset.activeWorkout !== trigger.dataset.guardWorkout &&
          dialog.dataset.activeProgram !== trigger.dataset.guardProgram
        )
          continue;
        event.preventDefault();
        event.stopPropagation();
        trigger.focus({ preventScroll: true });
        dialog.showModal();
        return;
      }
    },
    true,
  );
}
guardAvailability();

function elapsedClock() {
  let clocks = [];
  function tick() {
    const now = Date.now();
    for (const { clock, start } of clocks) {
      const seconds = Math.max(0, Math.floor((now - start) / 1000));
      clock.textContent = [
        ...(seconds >= 3600 ? [Math.floor(seconds / 3600)] : []),
        Math.floor(seconds / 60) % 60,
        seconds % 60,
      ]
        .map((value) => String(value).padStart(2, "0"))
        .join(":");
    }
  }

  function discoverClocks() {
    const running = clocks.length > 0;
    clocks = Array.from(
      document.querySelectorAll("time[data-started]"),
      (clock) => ({
        clock,
        start: Date.parse(clock.dataset.started),
      }),
    );
    if (!clocks.length) return;
    tick();
    if (running) return;
    setInterval(tick, 1000);
    window.addEventListener("pageshow", tick);
  }

  // Size the shell before Library tabs render, then include clocks in main.
  discoverClocks();
  document.addEventListener("DOMContentLoaded", discoverClocks);
}
elapsedClock();

function listenForStarts() {
  document.addEventListener("submit", async (event) => {
    const form = event.target;
    const url = new URL(
      form.getAttribute("action") || location.href,
      document.baseURI,
    );
    if (
      event.defaultPrevented ||
      form.method !== "post" ||
      url.origin !== location.origin ||
      !/\/(workouts\/[^/]+\/(start|visit)|visits\/[^/]+\/start)$/.test(
        url.pathname,
      )
    )
      return;
    event.preventDefault();
    if (form.getAttribute("aria-busy") === "true") return;
    trainingStart(form, true);
    try {
      const response = await fetch(url, {
        method: "POST",
        body: new FormData(form, event.submitter),
        headers: { Accept: "application/json" },
      });
      if (response.redirected) {
        location.assign(response.url);
        return;
      }
      if (response.headers.get("content-type")?.includes("application/json")) {
        const result = await response.json();
        if (response.ok && result.url) {
          location.assign(result.url);
          return;
        }
        sheetError(
          openSheet(),
          result.detail || "Unable to start this Workout.",
        );
        return;
      }
      const page = new DOMParser().parseFromString(
        await response.text(),
        "text/html",
      );
      const conflict = page.querySelector("[data-start-conflict]");
      if (conflict) {
        conflict.dataset.startConflict = "sheet";
        displaySheet(openSheet(), conflict);
      } else
        sheetError(
          openSheet(),
          page.querySelector("main p.text-muted")?.textContent ||
            "Unable to start this Workout.",
        );
    } catch {
      sheetError(
        openSheet(),
        "Could not verify the start. Check Sessions before trying again.",
      );
    } finally {
      trainingStart(form, false);
    }
  });
}
listenForStarts();

function setupReport() {
  document.addEventListener("DOMContentLoaded", () => {
    const report = document.querySelector(".session-report");
    if (!report) return;
    report.querySelector("[data-show-results]")?.addEventListener("click", () => {
      for (const result of report.querySelectorAll(".report-exercise details"))
        result.open = true;
    });
    report.querySelector(".delete-link").addEventListener("click", () => {
      report.querySelector("#delete-session").showModal();
    });
  });
}
setupReport();

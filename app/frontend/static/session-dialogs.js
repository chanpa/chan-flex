function setupTargets(form) {
  const reviewButton = form.querySelector("[data-review]");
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
      ? "Review changes · " + changed.size
      : "Review changes";
  }
  if (reviewButton) {
    reviewButton.form.addEventListener("input", updateReview);
    updateReview();
  }
  form.querySelectorAll("[data-nudge]").forEach((button) => {
    button.addEventListener("click", () => {
      const input = button
        .closest("details")
        .querySelector('input[name$=".load_kg"]');
      if (!input.validity.badInput) {
        input.value = Math.max(
          0,
          Number(
            (Number(input.value) + Number(button.dataset.nudge) / 1000).toFixed(
              10,
            ),
          ),
        );
        updateReview();
      }
    });
  });
}

const standalone = document.querySelector("form.next-targets");
if (standalone) setupTargets(standalone);

function openSheet() {
  const dialog = document.createElement("dialog");
  dialog.className = "session-sheet";
  dialog.innerHTML =
    '<button type="button" class="sheet-close" aria-label="Close">×</button><div role="status">Loading…</div>';
  document.querySelector("main").append(dialog);
  dialog.showModal();
  dialog.querySelector("button").onclick = () => dialog.close();
  dialog.onclick = (event) => {
    if (event.target === dialog) dialog.close();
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
  error.setAttribute("role", "alert");
  error.textContent = message;
  dialog.lastElementChild.replaceWith(error);
  dialog.querySelector("button").focus();
}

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
  const dialog = openSheet();
  history.pushState({ ...history.state, targets: true }, "");
  let saved = false;
  window.addEventListener(
    "popstate",
    () => {
      dialog.close();
      if (saved && !document.querySelector(".session-report"))
        location.reload();
    },
    { once: true },
  );
  dialog.addEventListener("close", () => {
    if (history.state?.targets) history.back();
  });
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
        dialog.close();
        return;
      }
      const page = new DOMParser().parseFromString(
        await response.text(),
        "text/html",
      );
      const form = page.querySelector("form.next-targets");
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
          dialog.close();
        });
      form.onsubmit = (event) => {
        event.preventDefault();
        const body = new FormData(form, event.submitter);
        form
          .querySelectorAll("button")
          .forEach((button) => (button.disabled = true));
        review({ method: "POST", body });
      };
      displaySheet(dialog, form);
    } catch {
      sheetError(
        dialog,
        "Could not verify targets. Reopen review to check your saved values.",
      );
    }
  }
  review();
});

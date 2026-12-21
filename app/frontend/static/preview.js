// Enhance ordinary detail links. Reloads and modified clicks keep the full page.
{
  const dialog = document.querySelector("#preview");
  const stack = [];
  let request;

  document.addEventListener("click", async (event) => {
    const link = event.target.closest(
      ".catalog-tile > a, .library-actions a[href^='/discover/'], a[data-preview-link], [data-workout-position] a[href*='/exercises/']",
    );
    if (
      !link ||
      event.defaultPrevented ||
      event.button ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey
    )
      return;
    event.preventDefault();
    const origin = location.href;
    request?.abort();
    request = new AbortController();
    const { signal } = request;
    try {
      const response = await fetch(link.href, { signal });
      const doc = new DOMParser().parseFromString(
        await response.text(),
        "text/html",
      );
      const content = doc.querySelector("[data-preview]");
      if (!response.ok || !content) throw new Error();
      if (signal.aborted || location.href !== origin) return;
      const parent = dialog.firstElementChild;
      stack.push({
        trigger: link,
        parent,
        scroll: parent?.querySelector(".preview-body").scrollTop,
      });
      history.pushState({ preview: stack.length }, "", link.href);
      dialog.replaceChildren(content);
      dialog.setAttribute(
        "aria-labelledby",
        content.querySelector(".preview-head [id]").id,
      );
      dialog.showModal();
      dialog.querySelector("[data-close]").focus();
    } catch {
      if (!signal.aborted) location.assign(link.href);
    }
  });
  // Saved removals use the server redirect back to the updated collection.
  dialog.addEventListener("submit", async (event) => {
    const form = event.target;
    const bookmark = stack
      .at(-1)
      .trigger.parentElement.querySelector(".catalog-save");
    if (
      !form.matches("[data-bookmark]") ||
      stack.at(-1).trigger.closest(".library-actions")
    )
      return;
    event.preventDefault();
    event.submitter.disabled = true;
    try {
      const response = await fetch(form.action, { method: "POST" });
      const doc = new DOMParser().parseFromString(
        await response.text(),
        "text/html",
      );
      const next = doc.querySelector("[data-bookmark]");
      if (!response.ok || !next) throw new Error();
      const button = next.querySelector("button");
      bookmark?.setAttribute(
        "aria-pressed",
        button.getAttribute("aria-pressed"),
      );
      if (form.isConnected) {
        form.replaceWith(next);
        button.focus({ preventScroll: true });
      }
    } catch {
      event.submitter.disabled = false;
      alert("Could not update this bookmark. Reload and try again.");
    }
  });
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    history.back();
  });
  dialog.addEventListener("click", (event) => {
    if (event.target.closest("[data-close]")) {
      event.preventDefault();
      history.back();
    }
  });
  addEventListener("popstate", (event) => {
    request?.abort();
    const depth = event.state?.preview || 0;
    if (depth > stack.length) return location.reload();
    if (depth === stack.length) return;
    const { trigger, parent, scroll } = stack[depth];
    stack.length = depth;
    if (parent) {
      dialog.replaceChildren(parent);
      dialog.setAttribute(
        "aria-labelledby",
        parent.querySelector(".preview-head [id]").id,
      );
      parent.querySelector(".preview-body").scrollTop = scroll;
    } else {
      dialog.close();
      dialog.replaceChildren();
    }
    trigger.focus({ preventScroll: true });
  });
}

// Enhance ordinary detail links. Reloads and modified clicks keep the full page.
{
  const dialog = document.querySelector("#preview");
  const collection = location.href;
  let request;
  let trigger;
  document.addEventListener("click", async (event) => {
    const link = event.target.closest(".catalog-tile > a, .library-actions a");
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
      if (signal.aborted || location.href !== collection) return;
      trigger = link;
      history.pushState({ preview: true }, "", link.href);
      dialog.replaceChildren(content);
      dialog.showModal();
      dialog.querySelector("[data-close]").focus();
    } catch {
      if (!signal.aborted) location.assign(link.href);
    }
  });
  // Saved removals use the server redirect back to the updated collection.
  dialog.addEventListener("submit", async (event) => {
    const form = event.target;
    const bookmark = trigger.parentElement.querySelector(".catalog-save");
    if (!bookmark || !form.matches("[data-bookmark]")) return;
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
      bookmark.setAttribute(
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
    if (event.state?.preview) return location.reload();
    if (dialog.open) {
      dialog.close();
      dialog.replaceChildren();
      trigger.focus({ preventScroll: true });
    }
  });
}

function previewNavigation() {
  const dialog = document.querySelector("#preview");
  const stack = [];
  let depth = 0;
  let request;
  bindBookmarks(dialog, stack, () => depth);
  document.addEventListener("click", (event) => {
    const link = event.target.closest("[data-preview-focus]");
    if (link) {
      event.preventDefault();
      document.getElementById(link.hash.slice(1)).focus();
    }
    const archive = event.target.closest("[data-preview-archive]");
    if (archive)
      archive.closest(".preview-actions").querySelector("dialog").showModal();
  });

  function showPreview(entry, focus) {
    dialog.replaceChildren(entry.content);
    dialog.setAttribute(
      "aria-labelledby",
      entry.content.querySelector(".preview-head [id]").id,
    );
    if (!dialog.open) dialog.showModal();
    entry.content.querySelector(".preview-body").scrollTop = entry.scroll;
    (focus || dialog.querySelector("[data-close]")).focus({
      preventScroll: true,
    });
  }

  function rememberScroll() {
    if (depth)
      stack[depth - 1].scroll = dialog.querySelector(".preview-body").scrollTop;
  }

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
      if (
        !response.ok ||
        !content?.querySelector(".preview-head [id]") ||
        !content.querySelector(".preview-body") ||
        !content.querySelector("[data-close]")
      )
        throw new Error();
      if (signal.aborted || location.href !== origin) return;
      // The full page puts Library navigation above the preview. Keep its
      // breadcrumb and return link inside the dialog's scrollable area.
      const navigation = doc.querySelector("[data-preview-nav]");
      if (navigation) {
        navigation.querySelector(".progress-heading").remove();
        navigation.className = "top-container flex-wrap gap-3";
        content.querySelector(".preview-body").prepend(navigation);
      }
      rememberScroll();
      // Only a new navigation replaces the browser's Forward entries.
      stack.length = depth;
      const entry = { trigger: link, content, scroll: 0 };
      stack.push(entry);
      depth++;
      history.pushState(
        { preview: depth, template: history.state?.template },
        "",
        link.href,
      );
      showPreview(entry);
    } catch {
      if (signal.aborted) return;
      if (link.closest("#template-preview")) {
        alert("This Exercise is unavailable. Your draft is unchanged.");
      } else location.assign(link.href);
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
    // A multi-step jump can reopen both dialogs in one history traversal.
    restoreTemplate();
    const next = event.state?.preview || 0;
    if (next === depth) return;
    if (next > stack.length) return location.reload();
    rememberScroll();
    const focus = next < depth ? stack[next].trigger : null;
    depth = next;
    if (depth) {
      showPreview(stack[depth - 1], focus);
    } else {
      dialog.close();
      dialog.replaceChildren();
      focus.focus({ preventScroll: true });
    }
  });
}
previewNavigation();

function bindBookmarks(dialog, stack, currentDepth) {
  // Back detaches the preview but keeps its form available for Forward.
  async function updateBookmark(link, action, submitter) {
    const card = link.parentElement.querySelector(".catalog-save");
    // Native disabled blurs the button before we know where focus belongs.
    const controls = [card, submitter].filter(Boolean);
    if (controls.some((control) => control.ariaDisabled === "true")) return;
    for (const control of controls) control.ariaDisabled = "true";
    try {
      const response = await fetch(action, { method: "POST" });
      if (!response.ok || new URL(response.url).pathname !== link.pathname)
        throw new Error();
      const doc = new DOMParser().parseFromString(
        await response.text(),
        "text/html",
      );
      const next = doc.querySelector("[data-bookmark]");
      const entry = stack.find((item) => item.trigger === link);
      const current = entry?.content.querySelector("[data-bookmark]");
      const previewFocused = current?.contains(document.activeElement);
      // Authors can remove legacy bookmarks but cannot save them again.
      if (doc.querySelector("[data-preview][data-bookmark-disabled]")) {
        if (document.activeElement === card) link.focus();
        if (previewFocused) dialog.querySelector("[data-close]").focus();
        card?.remove();
        current?.remove();
        return;
      }
      if (!next) throw new Error();
      const button = next.querySelector("button");
      card?.setAttribute("aria-pressed", button.getAttribute("aria-pressed"));
      current?.replaceWith(next);
      if (previewFocused) button.focus({ preventScroll: true });
    } catch {
      alert("Could not update this bookmark. Reload and try again.");
    } finally {
      for (const control of controls) control.removeAttribute("aria-disabled");
    }
  }

  document.addEventListener("click", (event) => {
    const button = event.target.closest(".catalog-save");
    if (button) {
      const link = button.previousElementSibling;
      const saved = button.getAttribute("aria-pressed") === "true";
      const action =
        link.pathname + (saved ? "/unsave" : "/save") + link.search;
      updateBookmark(link, action);
    }
  });

  // Saved removals use the server redirect back to the updated collection.
  dialog.addEventListener("submit", (event) => {
    const form = event.target;
    const link = stack[currentDepth() - 1].trigger;
    if (!form.matches("[data-bookmark]") || link.closest(".library-grid"))
      return;
    event.preventDefault();
    updateBookmark(link, form.action, event.submitter);
  });
}

function restoreTemplate() {
  const id = history.state?.template;
  const content = document.getElementById("template-preview");
  if (!id || !content || content.hasChildNodes()) return;
  const key = CSS.escape(id);
  const picker = content.closest("dialog");
  const trigger = picker.querySelector(
    `[data-template="${key}"], [data-program="${key}"]`,
  );
  if (!trigger) return;
  if (!picker.open || document.getElementById("template-list").hidden)
    document.getElementById("templates").click();
  trigger.click();
}
function templatePicker(path, apply) {
  let savedTemplate;
  addEventListener("DOMContentLoaded", restoreTemplate);

  async function openDraftTemplate(trigger, id, onReady) {
    const picker = trigger.closest("dialog");
    const results = picker.querySelector("#template-list");
    const content = picker.querySelector("#template-preview");
    const scroll = picker.scrollTop;
    const controller = new AbortController();
    const { signal } = controller;

    const restoring = history.state?.template === id;
    if (!restoring) history.pushState({ template: id }, "");
    addEventListener(
      "popstate",
      (event) => {
        if (event.state?.template || event.state?.preview) return;
        controller.abort();
        if (content.firstElementChild) {
          savedTemplate = {
            id,
            nodes: [...content.childNodes],
            scroll:
              content.querySelector("[data-template-scroll]")?.scrollTop || 0,
          };
        }
        content.replaceChildren();
        controls.hidden = true;
        results.hidden = false;

        if (picker.open) {
          picker.scrollTop = scroll;
          trigger.focus({ preventScroll: true });
        }
      },
      { signal },
    );
    picker.addEventListener("close", () => history.back(), { signal });

    results.hidden = true;

    const controls = picker.querySelector("#template-controls");
    controls.hidden = false;
    controls.querySelector("button").focus();
    if (restoring && savedTemplate?.id === id) {
      content.replaceChildren(...savedTemplate.nodes);
      content.querySelector("[data-template-scroll]").scrollTop =
        savedTemplate.scroll;
      return;
    }
    savedTemplate = null;
    picker.scrollTop = 0;
    content.textContent = "Loading…";
    try {
      const response = await fetch(path + encodeURIComponent(id), { signal });
      if (!response.ok || response.redirected) throw Error();
      const page = new DOMParser().parseFromString(
        await response.text(),
        "text/html",
      );
      if (signal.aborted) return;
      content.replaceChildren(...page.body.childNodes);
      onReady();
    } catch {
      if (!signal.aborted)
        content.textContent = "Template unavailable. Choose another.";
    }
  }

  const picker = document.querySelector(".template-picker");

  const results = picker.querySelector("[data-template-results]");

  const undo = document.getElementById("template-undo");
  const preview = document.getElementById("template-preview");
  document.querySelector(".draft-hero").after(undo);
  let filters;
  function refresh() {
    let count = 0;
    const query = filters.search.value.trim().toLowerCase();
    const library = filters.source() === "Library";
    for (const row of results.querySelectorAll("button")) {
      const key = row.dataset.program || row.dataset.template;
      row.hidden =
        key.startsWith("library-") !== library ||
        !row.textContent.toLowerCase().replace(/\s+/g, " ").includes(query);
      if (!row.hidden) count++;
    }
    results.querySelector("p").hidden = count > 0;
    results.scrollTop = 0;
  }
  document.getElementById("templates").onclick = () => {
    filters = pickerSearch(picker, "Discover", refresh);
    refresh();
    picker.showModal();
  };
  results.onclick = (event) => {
    const trigger = event.target.closest("button");
    if (!trigger) return;
    const id = trigger.dataset.program || trigger.dataset.template;
    if (trigger.hidden) {
      filters = pickerSearch(
        picker,
        id.startsWith("library-") ? "Library" : "Discover",
        refresh,
      );
      refresh();
    }
    openDraftTemplate(trigger, id, () => {
      preview.querySelector("[data-back]").onclick = () => history.back();
      preview.querySelector("[data-replace]").onclick = () => {
        picker.close();
        const restore = apply(
          id,
          preview.querySelector("[data-revision]").dataset,
        );
        undo.hidden = false;
        undo.querySelector("button").onclick = () => {
          undo.hidden = true;
          restore();
        };
      };
    });
  };
}

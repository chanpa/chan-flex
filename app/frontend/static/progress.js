function progressNavigation() {
  // Save just the filter URL. HTMX's page snapshots would persist private
  // training history in localStorage and replay an already-open account menu.
  let filters = location.search;
  let scopeFocused = false;
  document.addEventListener("htmx:beforeSwap", ({ detail }) => {
    if (detail.target.id !== "progress-view" || !detail.shouldSwap) return;
    scopeFocused = document.activeElement.matches("select[data-scope]");
    const url = new URL(detail.xhr.responseURL);
    if (url.href !== location.href) history.pushState(null, "", url);
    filters = url.search;
  });

  // Keep a single listener across filter swaps. Going Back from a session
  // restores its place in the filtered list, then Back closes the dialog.
  function syncProgressHistory() {
    // Browser Back across filters needs fresh results. Dialogs and chart
    // points only change state or the hash, so they keep their focus here.
    if (filters !== location.search) {
      location.reload();
      return;
    }
    const dialog = document.getElementById("session-history");
    if (!dialog) return;
    if (history.state?.progressHistory) {
      if (!dialog.open) dialog.showModal();
      const selected = history.state.progressSession;
      if (selected) {
        Array.from(dialog.querySelectorAll("a"))
          .find((link) => link.pathname === selected)
          ?.focus();
      }
    } else if (dialog.open) dialog.close();
  }
  addEventListener("popstate", syncProgressHistory);
  addEventListener("pageshow", syncProgressHistory);

  document.addEventListener("htmx:afterSwap", ({ detail }) => {
    if (detail.elt.id !== "progress-view") return;
    setupProgress(detail.elt, syncProgressHistory);
    // HTMX restores selects by ID unless clearing the last scope hides them.
    if (scopeFocused && document.activeElement === document.body)
      detail.elt.querySelector(".scope-toggle")?.focus();
  });
  setupProgress(document.getElementById("progress-view"), syncProgressHistory);
}
progressNavigation();

function setupProgress(view, syncProgressHistory) {
  const panel = view.querySelector("#focused-sessions");
  if (panel) {
    const links = Array.from(panel.querySelectorAll("a"));
    panel.onclick = (event) => {
      const button = event.target.closest("[data-destination]");
      if (button) {
        const hash =
          button.hasAttribute("data-step") &&
          location.hash === "#frequency-table"
            ? location.hash
            : "";
        location.assign(button.dataset.destination + hash);
        return;
      }
      const index = links.indexOf(event.target.closest("a"));
      if (index >= 0)
        history.replaceState({ ...history.state, finishIndex: index }, "");
    };
    (links[history.state?.finishIndex] || panel).focus();
  }
  for (const opener of view.querySelectorAll("[data-progress-dialog]"))
    opener.onclick = () =>
      view.querySelector("#" + opener.dataset.progressDialog).showModal();
  for (const close of view.querySelectorAll("[data-dismiss-progress]"))
    close.onclick = () => close.closest("dialog").close();
  const scope = view.querySelector(".scope-toggle");
  if (scope)
    scope.onclick = () =>
      scope.setAttribute(
        "aria-expanded",
        scope.getAttribute("aria-expanded") !== "true",
      );
  bindProgressFilters(view);
  progressPlots(view);
  if (view.querySelector("#attempt-details")) bindAttempts(view);
  const keep = view.querySelector(".hold-review > button");
  if (keep)
    keep.onclick = () => {
      keep.closest("section").hidden = true;
      const status = view.querySelector("#load-status");
      status.textContent = "Your current targets are unchanged.";
      status.focus();
    };
  const sessionHistory = view.querySelector("#session-history");
  if (sessionHistory) {
    const opener = view.querySelector('[aria-controls="session-history"]');
    opener.onclick = () => {
      history.pushState({ progressHistory: true }, "", "#session-history");
      syncProgressHistory();
    };
    sessionHistory.onclose = () => {
      const restore = () =>
        document.querySelector('[aria-controls="session-history"]')?.focus();
      if (history.state?.progressHistory) {
        addEventListener("popstate", restore, { once: true });
        history.back();
      } else restore();
    };
    sessionHistory.onclick = (event) => {
      const link = event.target.closest("a");
      if (link) {
        history.replaceState(
          { ...history.state, progressSession: link.pathname },
          "",
        );
      }
    };
  }
}

function bindProgressFilters(view) {
  const form = view.querySelector("form[hx-get]");
  const ranges = document.querySelector('[data-switch="range"]');
  ranges.hidden = !form;
  if (form) {
    for (const key of ["start", "end"])
      form.elements[key].disabled = form.elements.range.value !== "custom";
    for (const button of ranges.children)
      button.setAttribute(
        "aria-pressed",
        button.value === form.elements.range.value,
      );
    for (const field of form.querySelectorAll("select")) {
      if (field.closest("label").offsetWidth === 1) field.tabIndex = -1;
    }
    const fields = form.elements;
    // Hidden fields have no separate defaultValue for form.reset().
    const subject = fields.exercise_id?.value;
    const query = fields.q?.value;
    if (fields.program_id)
      fields.program_id.onchange = () => {
        if (fields.run_id) fields.run_id.value = "";
        if (fields.workout_id) fields.workout_id.value = "";
      };
    if (fields.run_id) {
      form.onformdata = ({ formData }) => {
        if (formData.get("run_id") === "") formData.delete("run_id");
      };
      form.addEventListener("htmx:configRequest", ({ detail }) => {
        if (!detail.parameters.run_id) delete detail.parameters.run_id;
      });
    }
    form.onchange = (event) => {
      if (!window.htmx && event.target.type !== "search") form.requestSubmit();
    };
    const error = view.querySelector("#progress-error");
    form.addEventListener("htmx:afterRequest", ({ detail }) => {
      if (!form.isConnected) return;
      setSaving(apply, false);
      if (detail.failed) restoreFilters();
    });
    form.addEventListener("htmx:sendError", restoreFilters);
    form.addEventListener("htmx:timeout", restoreFilters);
    function restoreFilters() {
      if (!form.isConnected) return;
      form.reset();
      if (fields.exercise_id) fields.exercise_id.value = subject;
      if (fields.q) fields.q.value = query;
      for (const key of ["start", "end"])
        form.elements[key].disabled = form.elements.range.value !== "custom";
      if (form.elements.metric) form.elements.metric.disabled = false;
      error.textContent = "Could not update Progress. Please try again.";
      error.hidden = false;
      error.scrollIntoView({ block: "nearest" });
    }
    // Keep the trend visible when a metric is changed from a card
    // below the chart on phones or above it on shorter desktops.
    form.elements.metric?.addEventListener("change", () => {
      view.querySelector("[data-trend-panel]")?.scrollIntoView({
        block: "nearest",
      });
    });
    function choose(name, value) {
      const field = form.elements[name];
      // Only skip a measure that the current chart already displays.
      if (
        name === "metric" &&
        field.value === value &&
        field.selectedOptions[0]?.defaultSelected
      )
        return;
      if (name === "exercise_id") {
        for (const key of ["q", "program_id", "workout_id"])
          form.elements[key].value = "";
        if (form.elements.metric) form.elements.metric.disabled = true;
      }
      if (name === "range") {
        for (const key of ["start", "end"])
          form.elements[key].disabled = value !== "custom";
      }
      field.value = value;
      field.dispatchEvent(new Event("change", { bubbles: true }));
    }
    const custom = view.querySelector("#custom-range");
    const dates = custom.querySelector("form");
    const apply = dates.querySelector("[data-save-once]");
    form.addEventListener("htmx:beforeRequest", () => {
      error.hidden = true;
      if (fields.range.value === "custom") setSaving(apply, true);
    });
    dates.elements.start.oninput = () => {
      dates.elements.end.min = dates.elements.start.value;
    };
    dates.onsubmit = (event) => {
      event.preventDefault();
      for (const key of ["start", "end"])
        form.elements[key].value = dates.elements[key].value;
      custom.close();
      choose("range", "custom");
    };
    for (const group of [ranges, ...view.querySelectorAll("[data-switch]")]) {
      const current = group.querySelector("[aria-pressed=true]");
      if (current && group.scrollWidth > group.clientWidth) {
        const bar = group.getBoundingClientRect();
        const item = current.getBoundingClientRect();
        if (item.left < bar.left || item.right > bar.right)
          group.scrollLeft +=
            item.left - bar.left - (bar.width - item.width) / 2;
      }
      group.onclick = (event) => {
        const button = event.target.closest("button");
        if (!button) return;
        if (button.value === "custom") {
          dates.reset();
          dates.elements.start.oninput();
          custom.showModal();
        } else choose(group.dataset.switch, button.value);
      };
    }
    for (const card of view.querySelectorAll("[data-measure]")) {
      card.onclick = () => {
        card.closest("dialog")?.close();
        choose("metric", card.dataset.measure);
      };
    }
    for (const card of view.querySelectorAll("[data-jump]")) {
      card.onclick = () => {
        const target = document.getElementById(card.dataset.jump);
        if (target.closest("[data-history-details]")) location.hash = target.id;
        else {
          target.scrollIntoView({ block: "start" });
          target.focus({ preventScroll: true });
        }
      };
    }
    const picker = view.querySelector("#progress-picker");
    if (picker) {
      const searchBox = picker.querySelector("input");
      searchBox.onchange = (event) => event.stopPropagation();
      searchBox.onkeydown = (event) => {
        if (event.key === "Enter") {
          event.preventDefault();
          picker.querySelector("[data-field]:not([hidden])")?.click();
        }
        if (event.key === "Escape") {
          event.preventDefault();
          picker.close();
        }
      };
      searchBox.oninput = (event) => {
        const search = event.target.value.toLowerCase().trim();
        for (const option of picker.querySelectorAll("[data-field]"))
          option.hidden = !option.textContent.toLowerCase().includes(search);
      };
      picker.onclick = (event) => {
        const option = event.target.closest("[data-field]");
        if (!option) return;
        picker.close();
        choose(option.dataset.field, option.value);
      };
    }
  }
}

function progressPlots(view) {
  const tip = view.querySelector(".progress-tip");
  // A responsive SVG scales the data. Keep text and markers at their
  // physical size and reserve room for the last date on narrow screens.
  function sizeLabels(plot, box) {
    if (!box.width || !box.height) return;
    // Each measurement starts at the original SVG scale, including
    // after a font swap or a return to a previous window size.
    for (const text of plot.querySelectorAll(".chart-axis"))
      text.removeAttribute("transform");
    const bounds = plot.viewBox.baseVal;
    const width = bounds.width + bounds.x;
    const ticks = Array.from(
      plot.querySelectorAll(".chart-axis[text-anchor=end]"),
    );
    const gutter =
      Math.max(0, ...ticks.map((tick) => tick.getComputedTextLength())) + 4;
    // Add only the left margin needed by the widest y-axis value.
    const left = ticks.length ? +ticks[0].getAttribute("x") : 0;
    const extra = Math.max(
      0,
      (gutter * width - left * box.width) / Math.max(1, box.width - gutter),
    );
    bounds.x = -extra;
    bounds.width = width + extra;
    const scaleY = bounds.height / box.height;
    const scaleX = bounds.width / box.width;
    plot.style.setProperty("--sx", scaleX);
    plot.style.setProperty("--sy", scaleY);
    // WebKit can scale SVG text around the plot instead of the
    // glyphs with CSS fill-box. Keep each label on its grid line.
    function scaleLabel(label, shift = 0) {
      const x = +label.getAttribute("x");
      const box = label.getBBox();
      const y = box.y + box.height / 2;
      label.setAttribute(
        "transform",
        `translate(${x + shift} ${y}) scale(${scaleX} ${scaleY}) translate(${-x} ${-y})`,
      );
    }
    for (const label of plot.querySelectorAll(".chart-axis:not(.chart-date)"))
      scaleLabel(label);
    const labels = Array.from(plot.querySelectorAll(".chart-date")).sort(
      (a, b) => +b.getAttribute("x") - a.getAttribute("x"),
    );
    let edge = box.width;
    for (const label of labels) {
      const half = label.getComputedTextLength() / 2;
      const position = +label.getAttribute("x") + extra;
      const x = Math.max(
        half + 2,
        Math.min(position / scaleX, box.width - half - 2),
      );
      scaleLabel(label, x * scaleX - position);
      label.style.visibility = x + half > edge ? "hidden" : "visible";
      if (x + half <= edge) edge = x - half - 18;
    }
  }
  const resize = new ResizeObserver((entries) => {
    for (const { target: plot, contentRect } of entries) {
      if (plot.isConnected) sizeLabels(plot, contentRect);
      else resize.unobserve(plot);
    }
  });
  for (const plot of view.querySelectorAll("svg[role=group]")) {
    const links = Array.from(plot.querySelectorAll("a"));
    if (!links.length) continue;
    const calendar = plot.classList.contains("activity-calendar");
    if (!calendar) {
      resize.observe(plot);
      // Loading Barlow changes text widths without resizing the SVG.
      // Measure again even when this view arrived through a filter.
      document.fonts.ready.then(() => {
        if (plot.isConnected) sizeLabels(plot, plot.getBoundingClientRect());
      });
    }
    const selected =
      plot.querySelector("a[data-selected],a[aria-current=true]") ||
      links.at(-1);
    const frame = plot.parentElement;
    frame.scrollLeft =
      selected.getBoundingClientRect().left -
      plot.getBoundingClientRect().left -
      frame.clientWidth / 2;
    for (const link of links) link.tabIndex = link === selected ? 0 : -1;
    plot.onkeydown = (event) => {
      const step = calendar
        ? {
            ArrowLeft: -7,
            ArrowRight: 7,
            ArrowUp: -1,
            ArrowDown: 1,
          }
        : { ArrowLeft: -1, ArrowRight: 1 };
      const delta = step[event.key];
      if (!delta) return;
      event.preventDefault();
      const index = links.indexOf(event.target.closest("a"));
      const next = index + delta;
      if (next >= 0 && next < links.length) {
        links[index].tabIndex = -1;
        links[next].tabIndex = 0;
        links[next].focus();
      }
    };
    const show = (event) => {
      const link = event.target.closest("a");
      if (!link || event.pointerType === "touch") return;
      // Keep the entire column outline visible when using the keyboard.
      const shape =
        !calendar && link.matches(":focus-visible")
          ? link
          : link.querySelector(".frequency-bar,.activity-day,circle") || link;
      const rect = shape.getBoundingClientRect();
      const bounds = view.getBoundingClientRect();
      tip.textContent = link.querySelector("title").textContent;
      tip.hidden = false;
      tip.style.top = rect.top - bounds.top - tip.offsetHeight - 9 + "px";
      tip.style.left =
        Math.max(
          8,
          Math.min(
            innerWidth - tip.offsetWidth - 8,
            rect.left + (rect.width - tip.offsetWidth) / 2,
          ),
        ) -
        bounds.left +
        "px";
    };
    const hide = () => {
      tip.hidden = true;
    };
    plot.onpointerover = show;
    plot.addEventListener("focusin", show);
    plot.onpointerout = plot.onclick = hide;
    frame.onscroll = () => {
      const link = plot.querySelector("a:focus-visible");
      if (link) show({ target: link });
      else hide();
    };
    plot.addEventListener("focusout", hide);
  }
}

function bindAttempts(view) {
  const panel = view.querySelector("#attempt-details");
  // The table is newest first. Include gaps when stepping, even if
  // there's no marker for this measure on the chart.
  const rows = Array.from(view.querySelectorAll("tr[data-attempt]")).reverse();
  const links = Array.from(view.querySelectorAll("[data-trend-panel] svg a"));
  const sessions = new Map(
    Array.from(view.querySelectorAll("#session-history a"), (link) => [
      link.pathname,
      link,
    ]),
  );
  const [close, previous, next] = panel.querySelectorAll("button");
  const trend = view.querySelector("[data-trend-panel]");
  const results = panel.querySelector(".attempt-results");
  close.onclick = () => {
    location.hash = trend.id;
  };

  function revealAttempt() {
    panel.focus({ preventScroll: true });
    panel.scrollIntoView();
  }
  // Clicking an already-selected point or history link doesn't fire
  // hashchange. Bring its panel back into view without another entry.
  view.addEventListener("click", (event) => {
    if (
      panel.hidden ||
      event.ctrlKey ||
      event.metaKey ||
      event.shiftKey ||
      event.altKey
    )
      return;
    if (event.target.closest("a")?.getAttribute("href") === location.hash) {
      event.preventDefault();
      revealAttempt();
    }
  });

  function selectAttempt(event) {
    // Closing the Sessions dialog returns focus to its opener.
    if (event?.oldURL.endsWith("#session-history") && !panel.hidden) return;
    const index = rows.findIndex((row) => row.id === location.hash.slice(1));
    const selection = rows[index];
    const session = sessions.get(selection?.querySelector("a").pathname);
    const marker = links.find(
      (link) => link.getAttribute("href") === location.hash,
    );
    for (const link of links) {
      if (link === marker) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
      if (marker) link.tabIndex = link === marker ? 0 : -1;
    }
    panel.hidden = !session;
    if (!session) {
      results.replaceChildren();
      return;
    }

    previous.disabled = !rows[index - 1];
    next.disabled = !rows[index + 1];
    previous.onclick = () => {
      location.hash = rows[index - 1].id;
    };
    next.onclick = () => {
      location.hash = rows[index + 1].id;
    };
    panel.querySelector("h2").textContent = selection.dataset.attempt;
    panel.querySelector(".period-stepper span").textContent =
      selection.dataset.result;

    // Reuse the filtered table and session history so notes, records
    // and totals are always the same in both views.
    const details = Array.from(
      selection.querySelectorAll("[data-detail]"),
    ).reverse();
    // Strength records are in the summary column before the sets.
    results.replaceChildren(
      ...details.map((detail) => detail.cloneNode(true)),
      session.cloneNode(true),
    );
    marker?.scrollIntoView({ block: "nearest", inline: "center" });
    revealAttempt();
  }
  addEventListener("hashchange", selectAttempt);
  view.addEventListener("htmx:beforeCleanupElement", () =>
    removeEventListener("hashchange", selectAttempt),
  );
  selectAttempt();
}

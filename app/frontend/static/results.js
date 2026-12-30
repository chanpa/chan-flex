function centerCollectionTabs() {
  for (const tabs of document.querySelectorAll("[data-collection-tabs]")) {
    const active = tabs.querySelector('[aria-current="page"]');
    if (active && tabs.scrollWidth > tabs.clientWidth)
      tabs.scrollLeft =
        active.offsetLeft -
        tabs.offsetLeft -
        (tabs.clientWidth - active.offsetWidth) / 2;
  }
}
centerCollectionTabs();

function collectionLayout() {
  const catalog = document.querySelector("#catalog");
  const modes = document.querySelector("[data-layout-key]");
  if (!modes) return;
  const key = modes.dataset.layoutKey || "view:" + location.pathname;
  const [gridView, listView] = modes.querySelectorAll("button");
  function setView(list) {
    (catalog || modes.parentElement).classList.toggle(
      catalog ? "catalog-list" : "compact",
      list,
    );
    gridView.setAttribute("aria-pressed", !list);
    listView.setAttribute("aria-pressed", list);
  }
  for (const button of [gridView, listView]) {
    button.onclick = () => {
      setView(button === listView);
      try {
        localStorage.setItem(key, button === listView ? "list" : "grid");
      } catch {}
    };
  }
  try {
    setView(localStorage.getItem(key) === "list");
  } catch {}
}
collectionLayout();

function collectionPaging() {
  const catalog = document.querySelector("#catalog");
  const grids = document.querySelectorAll(
    "#catalog, .library-grid, [data-unavailable]",
  );
  if (!grids.length) return;
  const pagination = document.querySelector("[data-pagination]");
  const pageSize = 12;
  const count = Number(
    document.querySelector(".library-results strong, .catalog-results strong")
      .textContent,
  );
  const query = new URLSearchParams(location.search);
  const explicitPage =
    pagination && (query.has("limit") || query.has("offset"));

  // Forms use + for spaces, while breadcrumb links use %20.
  const address = location.pathname + "?" + query;
  let shown = count;
  let restore;
  if (!explicitPage && count > pageSize) {
    const more = document.createElement("button");
    more.className = "btn-ghost collection-more";
    const grid = grids[grids.length - 1];
    grid.after(more);
    if (pagination) pagination.hidden = true;
    const cards = [
      ...document.querySelectorAll(
        "#catalog > article, .library-grid > *, [data-unavailable] > li",
      ),
    ];
    shown = 0;
    function reveal() {
      shown = Math.min(shown + pageSize, cards.length);
      cards.forEach((card, index) => (card.hidden = index >= shown));
      more.textContent = `Show more · ${count - shown} remaining`;
      more.hidden = shown >= count;
    }

    async function appendPage() {
      const url = new URL(location.href);
      url.searchParams.set("offset", cards.length);
      url.searchParams.set("limit", pageSize);
      const response = await fetch(url);
      if (!response.ok) throw new Error();
      const doc = new DOMParser().parseFromString(
        await response.text(),
        "text/html",
      );
      const batch = doc.querySelectorAll(
        catalog ? "#catalog > article" : ".library-grid > a",
      );
      if (!batch.length) throw new Error();
      for (const card of batch) {
        const link = catalog ? card.querySelector("a") : card;
        link.search = location.search;
        cards.push(card);
        grid.append(card);
      }
    }

    reveal();
    restore = async (target) => {
      while (shown < Math.min(target, count)) {
        if (shown === cards.length) await appendPage();
        reveal();
      }
    };
    more.onclick = async () => {
      more.disabled = true;
      const start = shown;
      try {
        if (shown === cards.length) await appendPage();
        reveal();
        const card = cards[start];
        const target = card.matches("a")
          ? card
          : card.querySelector("a, button");
        target?.focus({ preventScroll: true });
      } catch {
        more.textContent = "Could not load results · Try again";
      } finally {
        more.disabled = false;
      }
    };
  }

  for (const grid of grids) {
    grid.addEventListener("click", (event) => {
      const result = event.target.closest("a");
      if (!result) return;
      try {
        sessionStorage.setItem(
          "results-return",
          JSON.stringify({
            address,
            shown,
            result: result.pathname,
            triggerId: result.id,
            top: scrollY,
          }),
        );
      } catch {}
    });
  }
  addEventListener("pageshow", async () => {
    try {
      const state = JSON.parse(sessionStorage.getItem("results-return"));
      sessionStorage.removeItem("results-return");
      if (state?.address !== address) return;
      await restore?.(state.shown);
      // A published tile and its separate management link can share a URL.
      const result = [
        ...document.querySelectorAll(".library-grid a, #catalog a"),
      ].find((a) => a.pathname === state.result && a.id === state.triggerId);
      if (result) {
        // The last row can move when the display fonts finish loading.
        await document.fonts.ready;
        scrollTo(0, state.top);
        result.focus({ preventScroll: true });
      }
    } catch {}
  });
}
collectionPaging();

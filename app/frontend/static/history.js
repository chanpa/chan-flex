function filterHistory() {
  const search = document.querySelector(".history-search");
  const filters = document.querySelectorAll(".history-status button");
  const months = document.querySelectorAll(".history-month");
  const account = search.dataset.account;
  const saved =
    history.state?.sessions?.account === account
      ? history.state.sessions
      : null;
  const more = document.querySelector("#more-sessions");
  const pageSize = 16;
  let limit = saved?.limit || pageSize;
  let filter = Array.from(filters).some(
    (button) => button.textContent.trim() === saved?.filter,
  )
    ? saved.filter
    : "All";
  search.value = saved?.query || "";
  function refreshSessions() {
    const query = search.value.trim().toLowerCase();
    filters.forEach((button) =>
      button.setAttribute("aria-pressed", button.textContent.trim() === filter),
    );
    let total = 0;
    months.forEach((month) => {
      let count = 0;
      month.querySelectorAll("a").forEach((row) => {
        const matches =
          (filter === "All" || row.dataset.tags.includes(filter)) &&
          row.dataset.search.toLowerCase().includes(query);
        row.hidden = !matches || total >= limit;
        if (matches) {
          total++;
          count++;
        }
      });
      month.hidden = !count || total - count >= limit;
      month.querySelector("small").textContent =
        count + (count === 1 ? " session" : " sessions");
    });
    if (!more) return;
    more.hidden = limit >= total;
    more.querySelector("[data-left]").textContent = Math.max(0, total - limit);
    if (months.length) document.querySelector("#no-matches").hidden = total > 0;
  }
  document.querySelector("#clear-history")?.addEventListener("click", () => {
    limit = pageSize;
    filter = "All";
    search.value = "";
    refreshSessions();
    search.focus();
  });
  filters.forEach(
    (button) =>
      (button.onclick = () => {
        limit = pageSize;
        filter = button.textContent.trim();
        refreshSessions();
      }),
  );
  search.addEventListener("input", () => {
    limit = pageSize;
    refreshSessions();
  });
  if (more)
    more.onclick = () => {
      const previous = limit;
      limit += pageSize;
      refreshSessions();
      document
        .querySelectorAll(".history-attempt:not([hidden])")
        [previous]?.focus();
    };
  refreshSessions();
  document.querySelectorAll(".history-attempt").forEach((row) => {
    row.addEventListener("click", () =>
      history.replaceState(
        {
          ...history.state,
          sessions: {
            account,
            limit,
            filter,
            query: search.value,
            href: row.pathname,
          },
        },
        "",
      ),
    );
    if (saved?.href === row.pathname) row.focus({ preventScroll: true });
  });
}
filterHistory();

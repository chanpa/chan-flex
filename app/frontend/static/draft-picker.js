function draftPicker(kind, load, append, single = false) {
  const picker = document.getElementById("order-picker");
  const search = picker.querySelector("input");
  const results = picker.querySelector("#draft-results");
  const apply = picker.querySelector("#append-selection");
  const selected = new Map();
  let request;
  function paint() {
    const keys = [...selected.keys()];
    for (const row of results.querySelectorAll("[data-key]")) {
      const index = keys.indexOf(row.dataset.key);
      row.setAttribute("aria-pressed", index >= 0);
      row
        .querySelector("i")
        .replaceChildren(
          index >= 0
            ? String(index + 1)
            : picker.querySelector("#picker-plus").content.cloneNode(true),
        );
    }
    const count = keys.length;
    apply.disabled = !count;
    apply.textContent = count
      ? "Add " + count + " " + kind + (count === 1 ? "" : "s")
      : "Select " + kind + "s";
  }
  function finish(extra) {
    picker.close();
    append([...selected.values(), ...extra]);
  }
  function row({ key, item, name, detail, image }) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.key = key;
    button.className = "order-result";
    const text = document.createElement("span");
    const title = document.createElement("b");
    title.textContent = name;
    const sub = document.createElement("small");
    sub.textContent = detail;
    text.append(title, sub);
    image.classList.add("order-art");
    const badge = document.createElement("i");
    badge.setAttribute("aria-hidden", "true");
    button.append(image, text, badge);
    button.onclick = () => {
      if (single) return finish([item]);
      if (!selected.delete(key)) selected.set(key, item);
      paint();
    };
    return button;
  }
  function tabs(selector, initial) {
    const buttons = picker.querySelectorAll(selector);
    function select(value) {
      for (const button of buttons)
        button.setAttribute(
          "aria-pressed",
          button.textContent.trim() === value,
        );
    }
    for (const button of buttons)
      button.onclick = () => {
        select(button.textContent.trim());
        refresh();
      };
    select(initial);
    return () =>
      picker
        .querySelector(selector + '[aria-pressed="true"]')
        ?.textContent.trim();
  }
  const source = tabs(
    ".order-sources button",
    kind === "exercise" ? "Discover" : "Library",
  );
  const scope = tabs(".order-scopes button", "All");
  async function refresh(offset = 0) {
    request?.abort();
    request = new AbortController();
    const { signal } = request;
    if (!offset) {
      results.replaceChildren();
      results.scrollTop = 0;
    }
    const status = document.createElement("button");
    status.type = "button";
    status.disabled = true;
    status.textContent = "Searching…";
    let next = offset;
    status.onclick = () => {
      status.remove();
      refresh(next);
    };
    results.append(status);
    try {
      const { items, total } = await load(
        source(),
        scope(),
        search.value.trim(),
        offset,
        signal,
      );
      if (signal.aborted) return;
      status.before(...items.map(row));
      if (!total)
        status.textContent = "No matches. Try another name or filter.";
      else if (offset + items.length < total) {
        next += items.length;
        status.disabled = false;
        status.textContent = "Show more";
      } else status.remove();
      paint();
    } catch {
      if (signal.aborted) return;
      status.disabled = false;
      status.textContent = "Could not load " + kind + "s. Retry";
    }
  }
  search.value = "";
  search.oninput = () => refresh();
  apply.hidden = single;
  apply.onclick = () => finish([]);
  picker.onclose = () => request?.abort();
  paint();
  picker.showModal();
  refresh();
  return finish;
}

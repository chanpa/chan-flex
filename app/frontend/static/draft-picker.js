function pickerSearch(picker, initial, refresh) {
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
  const source = tabs("[data-sources] button", initial);
  const scope = tabs("[data-scopes] button", "All");
  const search = picker.querySelector("input");
  for (const cancel of picker.querySelectorAll("[data-picker-cancel]"))
    cancel.onclick = () => picker.close();
  search.value = "";
  search.oninput = () => refresh();
  return { source, scope, search };
}

function draftPicker(kind, load, append, single = false) {
  const picker = document.getElementById("order-picker");
  const { source, scope, search } = pickerSearch(
    picker,
    kind === "exercise" ? "Discover" : "Library",
    refresh,
  );
  const results = picker.querySelector("#draft-results");
  const apply = picker.querySelector("#append-selection");
  const selected = new Map();
  let request;
  function paint() {
    const keys = [...selected.keys()];
    for (const row of results.querySelectorAll("[data-key]")) {
      const index = keys.indexOf(row.dataset.key);
      if (!single) row.setAttribute("aria-pressed", index >= 0);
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
    if (!picker.open) return;
    picker.close();
    append([...selected.values(), ...extra]);
  }
  function row({ key, item, name, detail, image }) {
    const button = picker
      .querySelector("#picker-result")
      .content.firstElementChild.cloneNode(true);
    button.dataset.key = key;
    button.querySelector("[data-name]").textContent = name;
    button.querySelector("small").textContent = detail;
    image.classList.add("order-art");
    button.firstElementChild.replaceWith(image);
    button.onclick = () => {
      if (single) return finish([item]);
      if (!selected.delete(key)) selected.set(key, item);
      paint();
    };
    return button;
  }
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
  apply.hidden = single;
  apply.onclick = () => finish([]);
  picker.onclose = () => request?.abort();
  paint();
  picker.showModal();
  refresh();
  return finish;
}

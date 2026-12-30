function openPrivateExercise(onSelect, query = "") {
  const dialog = document.getElementById("private-editor");
  let frame;
  // A form navigation adds to the enclosing builder's Back history.
  // Render each server response as the first document of a fresh frame.
  function render(html) {
    frame = document.createElement("iframe");
    frame.title = "New private Exercise";
    if (html) {
      frame.srcdoc = html;
    } else {
      frame.src = "/exercises/new?picker=1";
      frame.addEventListener("load", () => {
        const name = frame.contentDocument?.getElementById("name");
        if (!name || name.value) return;
        name.value = query.slice(0, name.maxLength);
        name.dispatchEvent(new Event("input", { bubbles: true }));
        name.focus();
      });
    }
    frame.submitExercise = submit;
    frame.cancelExercise = () => dialog.close();
    dialog.replaceChildren(frame);
  }
  async function submit(form) {
    const save = form.querySelector("button[type=submit]");
    if (save.disabled) return;
    const retry = form.querySelector("[data-save-error]");
    retry.hidden = true;
    setSaving(save, true);
    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        redirect: "error",
      });
      if (![200, 409, 422].includes(response.status)) throw Error();
      const documentText = await response.text();
      if (!frame.isConnected || !dialog.open) return;
      if (response.status !== 200) return render(documentText);
      const result = new DOMParser().parseFromString(documentText, "text/html");
      const selection = JSON.parse(
        result.querySelector("[data-selection]").dataset.selection,
      );
      dialog.close();
      onSelect(selection);
    } catch {
      setSaving(save, false);
      retry.hidden = false;
      retry.tabIndex = -1;
      retry.focus();
    }
  }
  dialog.addEventListener(
    "close",
    () => {
      frame.remove();
    },
    { once: true },
  );
  render();
  dialog.showModal();
}

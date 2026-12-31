function setupRunDialogs() {
  for (const button of document.querySelectorAll("[data-run-dialog]")) {
    const dialog = document.getElementById(button.dataset.runDialog);
    button.disabled = false;
    button.addEventListener("click", () => dialog.showModal());
  }
  for (const dialog of document.querySelectorAll(".run-dialog")) {
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
  }
}
setupRunDialogs();

const restPreview = document.querySelector("#rest-preview");
function renderRecovery() {
  const field = document.querySelector("#rest input");
  restPreview.replaceChildren();
  if (!field.validity.valid) return;
  const count = Number(field.value);
  const start = Date.parse(restPreview.dataset.start);
  const label = (index, options) =>
    new Date(start + 86400000 * index).toLocaleDateString("en-GB", {
      timeZone: "UTC",
      ...options,
    });
  const strip = document.createElement("div");
  const icons = document.querySelector("#rest-icons").content.children;
  for (let i = 0; i < Math.min(7, count + 3); i++) {
    const day = document.createElement("span");
    day.textContent = label(i, { weekday: "short" });
    const state = i === 0 ? 0 : i <= count ? 1 : 2;
    const meaning = ["Session", "Rest", "Train"][state];
    day.dataset.state = meaning;
    const labelText = document.createElement("b");
    labelText.className = "sr-only";
    labelText.textContent = meaning;
    day.append(icons[state].cloneNode(true), labelText);
    strip.append(day);
  }
  const date = (i) =>
    label(i, {
      day: "numeric",
      month: "short",
      ...(count > 300 ? { year: "numeric" } : {}),
    });
  restPreview.append(
    strip,
    count
      ? restPreview.dataset.label +
          " · " +
          date(0) +
          " → Return " +
          date(count + 1)
      : "No delay between sessions.",
  );
}
if (restPreview) document.querySelector("#rest input").oninput = renderRecovery;

const setup = document.querySelector("#equipment select");
function showEquipmentCoverage() {
  for (const option of document.querySelectorAll(
    "#setup-coverage [data-setup]",
  ))
    option.hidden = option.dataset.setup !== setup.value;
}
document.querySelector("#equipment select").onchange = showEquipmentCoverage;

function setupProgramPreferences() {
  for (const button of document.querySelectorAll("[data-preference]")) {
    button.disabled = false;
    button.onclick = () => {
      const sheet = document.getElementById(button.dataset.preference);
      sheet.querySelector("form[method=post]").reset();
      if (sheet.id === "equipment") showEquipmentCoverage();
      if (sheet.id === "rest") renderRecovery();
      sheet.showModal();
      if (button.dataset.day)
        sheet.querySelector("select[name=" + button.dataset.day + "]").focus();
    };
  }
  if (location.hash === "#weekly-schedule")
    document.querySelector("[data-preference^=schedule]")?.click();
}
setupProgramPreferences();

function expandArchivedWorkouts() {
  const archive = document.querySelector("#expand-archive");
  archive?.addEventListener("click", async (event) => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    const list = document.querySelector("#archived-list");
    list.hidden = !list.hidden;
    archive.setAttribute("aria-expanded", String(!list.hidden));
    if (list.hidden || list.hasChildNodes()) return;
    list.textContent = "Loading…";
    try {
      const response = await fetch(archive.href);
      const page = new DOMParser().parseFromString(
        await response.text(),
        "text/html",
      );
      const workouts = page.querySelector("#program-workouts");
      if (!response.ok || !workouts) throw Error();
      list.replaceChildren(...workouts.childNodes);
    } catch {
      location.assign(archive.href);
    }
  });
}
expandArchivedWorkouts();

function bindExerciseGuide() {
  // Choosing an alternative replaces the inside of its card, including its dialogs.
  const exercises = document.getElementById("exercise-list");
  exercises.addEventListener("click", (event) => {
    const trigger = event.target.closest('button[aria-haspopup="dialog"]');
    if (trigger) {
      const dialog = document.getElementById(
        trigger.getAttribute("aria-controls"),
      );
      dialog.showModal();
      dialog.querySelector(".exercise-dialog-body").scrollTop = 0;
    }
    event.target.closest("[data-exercise-close]")?.closest("dialog").close();
    const bookmark = event.target.closest("[data-guide-bookmark]");
    if (bookmark) updateGuideBookmark(bookmark);
  });
}
bindExerciseGuide();

async function updateGuideBookmark(button) {
  const exercises = document.getElementById("exercise-list");
  if (button.ariaDisabled === "true") return;
  const path = button.dataset.guideBookmark;
  const save = button.ariaPressed !== "true";
  const status = (control) =>
    control.closest("dialog").querySelector(".guide-status");
  const matches = () =>
    exercises.querySelectorAll(`[data-guide-bookmark="${CSS.escape(path)}"]`);
  // Keep keyboard focus while guarding repeated positions against double saves.
  for (const control of matches()) {
    control.ariaDisabled = "true";
    status(control).textContent = "";
  }
  try {
    const response = await fetch(path + (save ? "/save" : "/unsave"), {
      method: "POST",
    });
    if (response.status === 404 || response.status === 409) {
      status(button).textContent =
        "This exercise is no longer available to bookmark.";
      return;
    }
    if (!response.ok || new URL(response.url).pathname !== path)
      throw new Error();
    for (const control of matches()) {
      control.ariaPressed = String(save);
      control.ariaLabel = save ? "Remove from Saved" : "Save Exercise";
    }
  } catch {
    status(button).textContent = "Could not update this bookmark. Try again.";
  } finally {
    for (const control of matches()) control.removeAttribute("aria-disabled");
  }
}

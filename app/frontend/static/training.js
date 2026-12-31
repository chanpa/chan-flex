function enhanceCreate() {
  for (const menu of document.querySelectorAll(".create-menu")) {
    const trigger = menu.querySelector("summary");
    const dialog = menu
      .querySelector("template")
      .content.querySelector("dialog");
    if (dialog.showModal) {
      const links = menu.querySelector(".menu-panel");
      dialog.firstElementChild.append(...links.children);
      links.remove();
      trigger.setAttribute("aria-haspopup", "dialog");
      function openCreate() {
        menu.open = true;
        document.body.append(dialog);
        dialog.showModal();
      }
      trigger.addEventListener("click", (event) => {
        event.preventDefault();
        openCreate();
      });
      dialog.addEventListener("click", (event) => {
        if (event.target === dialog) dialog.close();
      });
      dialog.addEventListener("close", () => {
        if (dialog.open) return;
        dialog.remove();
        menu.open = false;
      });
      if (menu.open) openCreate();
    }
  }
}
enhanceCreate();

function selectTrainingDay() {
  const weekDays = document.querySelectorAll(".week-days > button");
  if (!weekDays.length) return;
  function showSelectedDay() {
    for (const day of weekDays) {
      const dialog = day.nextElementSibling;
      if (day.dataset.day === history.state?.weekDay) {
        for (const item of weekDays) {
          item.setAttribute("aria-pressed", String(item === day));
        }
        if (!dialog.open) dialog.showModal();
      } else if (dialog.open) {
        dialog.close();
      }
    }
  }
  for (const day of weekDays) {
    day.addEventListener("click", () => {
      history.pushState(
        { weekDay: day.dataset.day },
        "",
        "#week-" + day.dataset.day,
      );
      showSelectedDay();
    });
    // Restore focus after the browser finishes navigating to the original fragment.
    day.nextElementSibling.addEventListener("close", () => day.focus());
    day.nextElementSibling.addEventListener("click", (event) => {
      if (event.target === event.currentTarget) history.back();
    });
    for (const action of ["cancel", "submit"]) {
      day.nextElementSibling.addEventListener(action, (event) => {
        event.preventDefault();
        history.back();
      });
    }
  }
  addEventListener("popstate", showSelectedDay);
  showSelectedDay();
}
selectTrainingDay();

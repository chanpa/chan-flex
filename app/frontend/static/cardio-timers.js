const finishForm = document.getElementById("finish-form");
const finishDialog = document.getElementById("finish-timer-dialog");
const finishStatus = document.getElementById("finish-status");
const dialogStatus = finishDialog.querySelector('[role="status"]');
const timerCards = new Map();
const actions = {
  ready: ["start"],
  running: ["pause", "stop"],
  paused: ["resume", "stop"],
  stopped: ["start"],
};
let timers = {};
let sampledAt = Date.now();
let pending = false;
let reviewedTimer;

function formatDuration(ms) {
  const total = Math.floor(ms / 1000);
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor(total / 60) % 60;
  const seconds = String(total % 60).padStart(2, "0");
  return hours
    ? `${hours}:${String(minutes).padStart(2, "0")}:${seconds}`
    : `${minutes}:${seconds}`;
}

function visibleRunningTimer() {
  return Object.entries(timers).find(
    ([id, timer]) => timerCards.has(id) && timer.state === "running",
  );
}

let audio;
function enableAudio() {
  try {
    audio ??= new AudioContext();
    if (audio.state === "suspended") void audio.resume().catch(() => {});
  } catch {
    // Audio may be unavailable even when vibration works.
  }
}

function cue(targetReached) {
  try {
    navigator.vibrate?.(targetReached ? [120, 80, 120] : 120);
  } catch {
    // Some mobile browsers restrict haptics.
  }
  if (!audio || audio.state !== "running") return;
  const tone = audio.createOscillator();
  const gain = audio.createGain();
  tone.frequency.value = targetReached ? 880 : 550;
  gain.gain.value = 0.12;
  gain.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.35);
  tone.connect(gain).connect(audio.destination);
  tone.start();
  tone.stop(audio.currentTime + 0.35);
}

function holdClock(elapsed, state, target) {
  if (state === "stopped")
    return "Stopped · " + formatDuration(Math.max(0, elapsed));
  const prefix = state === "paused" ? "Paused · " : "";
  if (elapsed < 0)
    return (
      prefix +
      "Preparing · " +
      formatDuration(Math.ceil(-elapsed / 1000) * 1000)
    );
  if (elapsed >= target)
    return prefix + "Overtime · +" + formatDuration(elapsed - target);
  return (
    prefix +
    "Hold · " +
    formatDuration(target - Math.floor(elapsed / 1000) * 1000)
  );
}

function updateClocks() {
  for (const rest of document.querySelectorAll(
    "[data-rest][data-saved]:not([data-saved=''])",
  )) {
    const remaining =
      Date.parse(rest.dataset.saved) +
      Number(rest.dataset.rest) * 1000 -
      Date.now();
    rest.hidden = !(remaining > 0);
    if (!rest.hidden)
      rest.textContent =
        "Rest · " + formatDuration(Math.ceil(remaining / 1000) * 1000);
  }
  const sinceSample = Math.max(0, Date.now() - sampledAt);
  for (const [id, entry] of timerCards) {
    const { controls } = entry;
    const timer = timers[id];
    const elapsed =
      (timer?.elapsed_ms ?? 0) + (timer?.state === "running" ? sinceSample : 0);
    const state = timer?.state ?? "ready";
    const target = Number(controls.dataset.target) * 1000;
    if (target && state === "running") {
      if (entry.previous < target && elapsed >= target) cue(true);
      else if (entry.previous < 0 && elapsed >= 0) cue(false);
    }
    entry.previous = timer ? elapsed : undefined;
    controls.querySelector("[data-timer-clock]").textContent = target
      ? holdClock(elapsed, state, target)
      : `${state[0].toUpperCase()}${state.slice(1)} · ${formatDuration(elapsed)}`;
  }
}

function showTimers(snapshot, requestedCards = timerCards, stoppedId) {
  // Switching away and back reuses the occurrence ID with fresh controls.
  for (const id of Object.keys(snapshot)) {
    if (!timerCards.has(id) || timerCards.get(id) !== requestedCards.get(id))
      delete snapshot[id];
  }
  for (const [id, { card, controls }] of timerCards) {
    const timer = snapshot[id];
    if (timer) controls.dataset.timerRevision = timer.revision;
    else delete controls.dataset.timerRevision;
    const row = controls.closest("[data-set-url]");
    const duration = row
      ? row.querySelector("[name=duration_seconds]")
      : card.querySelector("[data-cardio-url]").elements.duration;
    if (row) {
      const active = timer?.state === "running" || timer?.state === "paused";
      row.querySelector("[data-set-action]").disabled = active;
      controls.querySelector("[data-preparation]").disabled = active;
    }
    if (
      timer?.state === "stopped" &&
      timer.revision !== timers[id]?.revision
    ) {
      if (row) {
        const seconds = Math.max(0, Math.floor(timer.elapsed_ms / 1000));
        if (id !== stoppedId && duration.dataset.edited && duration.value) {
          duration.dataset.reviewSeconds = seconds;
        } else {
          duration.value = seconds;
          delete duration.dataset.edited;
          delete duration.dataset.reviewSeconds;
        }
      } else if (id === stoppedId || !duration.value) {
        duration.value = formatDuration(timer.elapsed_ms);
      }
    }
    const buttons = Array.from(
      controls.querySelectorAll("[data-timer-action]"),
    );
    const focused = document.activeElement;
    for (const button of buttons) {
      button.hidden = !actions[timer?.state ?? "ready"].includes(
        button.dataset.timerAction,
      );
    }
    controls.hidden = false;
    if (buttons.includes(focused) && focused.hidden) {
      if (timer?.state === "stopped") duration.focus();
      else buttons.find((button) => !button.hidden).focus();
    }
  }
  timers = snapshot;
  sampledAt = Date.now();
  updateClocks();
}

async function changeTimer(id, form, button, status) {
  if (pending) return;
  const prep = form.querySelector("[data-preparation]");
  if (prep && button.dataset.timerAction === "start" && !prep.reportValidity())
    return;
  if (prep) enableAudio();
  pending = true;
  const requestedCards = new Map(timerCards);
  button.setAttribute("aria-disabled", "true");
  status.textContent = "";
  try {
    const response = await fetch(
      `${form.dataset.cardioUrl ?? form.dataset.setUrl}/timer`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: button.dataset.timerAction,
          preparation: prep?.valueAsNumber,
          selection_id: timerCards.get(id).card.dataset.selectionId,
          revision: timers[id]?.revision ?? 0,
        }),
      },
    );
    const payload = await response.json();
    if (payload.timers) {
      if (prep && response.ok && button.dataset.timerAction === "start")
        requestedCards.get(id).previous = -1;
      const stoppedId =
        response.ok && button.dataset.timerAction === "stop" ? id : null;
      showTimers(payload.timers, requestedCards, stoppedId);
    }
    if (!response.ok) {
      status.textContent =
        payload.detail || "Could not change the timer. Try again.";
    }
  } catch {
    status.textContent = "Could not change the timer. Try again.";
  } finally {
    pending = false;
    button.removeAttribute("aria-disabled");
  }
}

function initializeTimer(event) {
  const form = event.target;
  const card = form.closest("[data-exercise-card]");
  const controls =
    form.querySelector("[data-hold-timer]") ??
    card.querySelector("[data-cardio-timer]");
  if (!controls) return;
  const id = controls.dataset.holdTimer ?? card.dataset.exerciseId;
  if (controls.dataset.holdTimer) {
    const duration = form.querySelector("[name=duration_seconds]");
    duration.addEventListener("input", () => {
      duration.dataset.edited = "true";
      delete duration.dataset.reviewSeconds;
    });
  }
  timerCards.set(id, { card, controls });
  controls.hidden = false;
  updateClocks();
  const status = (controls.dataset.holdTimer ? form : controls).querySelector(
    '[role="status"]',
  );
  for (const button of controls.querySelectorAll("[data-timer-action]")) {
    button.addEventListener("click", () =>
      changeTimer(id, form, button, status),
    );
  }
  form.addEventListener(
    controls.dataset.holdTimer ? "hold-completed" : "cardio-completed",
    (event) => {
      const rest = form.querySelector("[data-rest]");
      if (rest && event.detail) rest.dataset.saved = event.detail + "Z";
      controls.hidden = true;
      timerCards.delete(id);
      delete timers[id];
    },
  );
}
document.addEventListener("cardio-ready", initializeTimer);
document.addEventListener("hold-ready", initializeTimer);

function askAboutTimer(running, message = "") {
  const [id] = running;
  const { card, controls } = timerCards.get(id);
  const label = controls.dataset.label;
  finishDialog.querySelector("[data-review-instruction]").textContent = label
    ? "Keep training to stop and review"
    : "Record the elapsed duration for";
  finishDialog.querySelector('[data-finish-timer="record"]').hidden =
    Boolean(label);
  reviewedTimer = running;
  finishDialog.querySelector("[data-timed-exercise]").textContent =
    card.querySelector(".card-header a, .card-header .display").textContent +
    (label ? " · " + label : "");
  dialogStatus.textContent = message;
  if (!finishDialog.open) finishDialog.showModal();
}

function offerSessionRefresh() {
  finishDialog.close();
  finishStatus.textContent =
    "A different exercise is being timed. Refresh to review it before finishing. Refreshing discards unsaved entries. ";
  const refresh = document.createElement("button");
  refresh.type = "button";
  refresh.className = "btn-ghost";
  refresh.textContent = "Refresh session";
  refresh.addEventListener("click", () => window.location.reload());
  finishStatus.append(refresh);
  refresh.focus();
}

async function finishWorkout(choice) {
  if (pending) return;
  pending = true;
  const requestedCards = new Map(timerCards);
  const body = new FormData(finishForm);
  if (choice) {
    const [id, timer] = reviewedTimer;
    if (timer.selection_id) body.set("selection_id", timer.selection_id);
    body.set("timer_choice", choice);
    body.set("timer_occurrence", id);
    body.set("timer_revision", timer.revision);
  }
  finishStatus.textContent = "";
  dialogStatus.textContent = "";
  try {
    const response = await fetch(finishForm.action, {
      method: "POST",
      headers: { Accept: "application/json" },
      body,
    });
    const payload = await response.json();
    if (response.ok) {
      window.location.assign(payload.url);
      return;
    }
    if (!payload.timers) throw new Error("Finish rejected");
    const hasRunningTimer = Object.values(payload.timers).some(
      (timer) => timer.state === "running",
    );
    showTimers(payload.timers, requestedCards);
    const current = visibleRunningTimer();
    if (current) askAboutTimer(current, payload.detail);
    else if (hasRunningTimer) offerSessionRefresh();
    else {
      finishDialog.close();
      finishStatus.textContent = payload.detail;
    }
  } catch {
    const status = finishDialog.open ? dialogStatus : finishStatus;
    status.textContent = "Could not finish the workout. Try again.";
  } finally {
    pending = false;
  }
}

finishForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (pending) return;
  const running = visibleRunningTimer();
  if (running) askAboutTimer(running);
  else if (window.confirm(finishForm.dataset.review)) void finishWorkout();
});
for (const button of finishDialog.querySelectorAll("[data-finish-timer]")) {
  button.addEventListener("click", () =>
    finishWorkout(button.dataset.finishTimer),
  );
}

document.addEventListener("DOMContentLoaded", () => {
  showTimers(JSON.parse(finishDialog.dataset.cardioTimers));
});
setInterval(updateClocks, 250);

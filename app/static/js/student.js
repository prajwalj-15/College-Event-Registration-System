/**
 * CampusPulse Student Dashboard Interactions
 * Handles cancellation confirmation modal and viewing submitted registration answers.
 */

document.addEventListener("DOMContentLoaded", () => {
  initCancelModal();
  initAnswersModal();
});

function initCancelModal() {
  const modal = document.getElementById("cancelModal");
  const eventNameEl = document.getElementById("cancelEventTitle");
  const cancelForm = document.getElementById("cancelForm");
  const closeBtns = document.querySelectorAll("[data-close-cancel]");

  if (!modal || !cancelForm) return;

  document.querySelectorAll(".js-cancel-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const actionUrl = btn.dataset.action;
      const title = btn.dataset.title || "this event";
      if (eventNameEl) {
        eventNameEl.textContent = title;
      }
      cancelForm.setAttribute("action", actionUrl);
      modal.classList.add("open");
    });
  });

  closeBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      modal.classList.remove("open");
    });
  });

  modal.addEventListener("click", (e) => {
    if (e.target === modal) {
      modal.classList.remove("open");
    }
  });
}

function initAnswersModal() {
  const modal = document.getElementById("answersModal");
  const titleEl = document.getElementById("answersEventTitle");
  const listEl = document.getElementById("answersList");
  const closeBtns = document.querySelectorAll("[data-close-answers]");

  if (!modal || !listEl) return;

  document.querySelectorAll(".js-view-answers").forEach((btn) => {
    btn.addEventListener("click", () => {
      let answers = [];
      try {
        answers = JSON.parse(btn.dataset.answers || "[]");
      } catch (_err) {
        answers = [];
      }
      if (titleEl) titleEl.textContent = btn.dataset.title || "";
      if (window.renderAnswerItems) {
        window.renderAnswerItems(listEl, answers);
      }
      modal.classList.add("open");
    });
  });

  closeBtns.forEach((btn) => {
    btn.addEventListener("click", () => modal.classList.remove("open"));
  });

  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.classList.remove("open");
  });
}

/**
 * CampusPulse Student Dashboard Interactions
 * Handles registration confirmation prompts and cancellation modal workflow.
 */

document.addEventListener("DOMContentLoaded", () => {
  initCancelModal();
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

/**
 * CampusConnect Student Portal Interactions
 * Handles QR event pass modal, participation certificate printing,
 * cancellation confirmation modal, and viewing submitted registration answers.
 */

document.addEventListener("DOMContentLoaded", () => {
  initCancelModal();
  initAnswersModal();
  initQrPassModal();
  initCertificatePrint();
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

function initQrPassModal() {
  const modal = document.getElementById("qrPassModal");
  const codeEl = document.getElementById("qrPassCode");
  const titleEl = document.getElementById("qrEventTitle");
  const metaEl = document.getElementById("qrEventMeta");
  const imgEl = document.getElementById("qrPassImage");
  const downloadBtn = document.getElementById("qrDownloadBtn");
  const certLink = document.getElementById("qrCertificateLink");
  const closeBtns = document.querySelectorAll("[data-close-qr]");

  if (!modal || !imgEl) return;

  document.querySelectorAll(".js-view-qr").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (codeEl) codeEl.textContent = btn.dataset.passCode || "";
      if (titleEl) titleEl.textContent = btn.dataset.title || "";
      if (metaEl) metaEl.textContent = btn.dataset.meta || "";
      imgEl.setAttribute("src", btn.dataset.qrUrl || "");
      if (downloadBtn) downloadBtn.setAttribute("href", btn.dataset.downloadUrl || "#");
      if (certLink) certLink.setAttribute("href", btn.dataset.certificateUrl || "#");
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

function initCertificatePrint() {
  const printBtn = document.getElementById("printCertificateBtn");
  if (!printBtn) return;

  printBtn.addEventListener("click", () => {
    window.print();
  });
}

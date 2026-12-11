/**
 * CampusPulse Shared Frontend Logic
 * Handles responsive navbar, alert dismissal, category/search event filtering,
 * and client-side form validation.
 */

document.addEventListener("DOMContentLoaded", () => {
  initNavbarToggle();
  initAlertDismiss();
  initEventFiltering();
  initClientValidation();
  initQuickLoginModal();
});

function initNavbarToggle() {
  const toggleBtn = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (!toggleBtn || !navLinks) return;

  toggleBtn.addEventListener("click", () => {
    const isOpen = navLinks.classList.toggle("open");
    toggleBtn.setAttribute("aria-expanded", String(isOpen));
  });
}

function initAlertDismiss() {
  document.querySelectorAll(".alert-close").forEach((btn) => {
    btn.addEventListener("click", () => {
      const alert = btn.closest(".alert");
      if (alert) {
        alert.remove();
      }
    });
  });
}

function initEventFiltering() {
  const grid = document.getElementById("eventsGrid");
  if (!grid) return;

  const cards = Array.from(grid.querySelectorAll(".event-card"));
  const pills = Array.from(document.querySelectorAll(".pill-btn[data-category]"));
  const searchInput = document.getElementById("eventSearch");
  const emptyFilterState = document.getElementById("emptyFilterState");

  let activeCategory = "all";

  function applyFilters() {
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    let visibleCount = 0;

    cards.forEach((card) => {
      const category = (card.dataset.category || "").toLowerCase();
      const searchText = (card.dataset.search || "").toLowerCase();

      const matchesCategory =
        activeCategory === "all" || category === activeCategory.toLowerCase();
      const matchesQuery = !query || searchText.includes(query);

      if (matchesCategory && matchesQuery) {
        card.style.display = "flex";
        visibleCount += 1;
      } else {
        card.style.display = "none";
      }
    });

    if (emptyFilterState) {
      emptyFilterState.style.display = visibleCount === 0 ? "block" : "none";
    }
  }

  pills.forEach((pill) => {
    pill.addEventListener("click", () => {
      pills.forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      activeCategory = pill.dataset.category || "all";
      applyFilters();
    });
  });

  if (searchInput) {
    searchInput.addEventListener("input", applyFilters);
  }
}

function initClientValidation() {
  const registerForm = document.getElementById("studentRegisterForm");
  if (!registerForm) return;

  registerForm.addEventListener("submit", (e) => {
    const password = registerForm.querySelector('input[name="password"]');
    const confirmPassword = registerForm.querySelector('input[name="confirm_password"]');
    if (password && confirmPassword && password.value !== confirmPassword.value) {
      e.preventDefault();
      alert("Passwords do not match. Please verify and try again.");
      confirmPassword.focus();
    }
  });
}

function initQuickLoginModal() {
  const modal = document.getElementById("quickLoginModal");
  if (!modal) return;

  const eventIdInput = document.getElementById("quickLoginEventId");
  const titleEl = document.getElementById("quickLoginEventTitle");
  const metaEl = document.getElementById("quickLoginEventMeta");
  const registerLink = document.getElementById("quickLoginRegisterLink");
  const emailInput = document.getElementById("quickEmail");
  const passwordInput = document.getElementById("quickPassword");
  const demoBtn = document.getElementById("fillDemoStudentBtn");
  const closeBtns = document.querySelectorAll("[data-close-quick-login]");

  document.querySelectorAll(".js-login-register").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      if (eventIdInput) eventIdInput.value = btn.dataset.eventId || "";
      if (titleEl) titleEl.textContent = btn.dataset.eventTitle || "Selected Event";
      if (metaEl) metaEl.textContent = btn.dataset.eventMeta || "";
      if (registerLink && btn.dataset.registerUrl) {
        registerLink.setAttribute("href", btn.dataset.registerUrl);
      }
      modal.classList.add("open");
      if (emailInput) emailInput.focus();
    });
  });

  if (demoBtn && emailInput && passwordInput) {
    demoBtn.addEventListener("click", () => {
      emailInput.value = "aarav.sharma@college.edu";
      passwordInput.value = "Student@123";
    });
  }

  closeBtns.forEach((btn) => {
    btn.addEventListener("click", () => modal.classList.remove("open"));
  });

  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.classList.remove("open");
  });
}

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
  initEventQuestionsModal();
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

function initEventQuestionsModal() {
  const modal = document.getElementById("eventQuestionsModal");
  const form = document.getElementById("eventQuestionsForm");
  const fieldsWrap = document.getElementById("regModalFields");
  const titleEl = document.getElementById("regModalEventTitle");
  const metaEl = document.getElementById("regModalEventMeta");
  const eligibilityWrap = document.getElementById("regModalEligibilityWrap");
  const eligibilityList = document.getElementById("regModalEligibilityList");
  const closeBtns = document.querySelectorAll("[data-close-reg-modal]");

  if (!modal || !form || !fieldsWrap) return;

  document.querySelectorAll(".js-open-reg-modal").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      let questions = [];
      let eligibility = [];
      try {
        questions = JSON.parse(btn.dataset.questions || "[]");
        eligibility = JSON.parse(btn.dataset.eligibility || "[]");
      } catch (_err) {
        window.location.href = btn.getAttribute("href");
        return;
      }

      form.setAttribute("action", btn.dataset.action || "");
      if (titleEl) titleEl.textContent = btn.dataset.eventTitle || "Event Registration";
      if (metaEl) metaEl.textContent = btn.dataset.eventMeta || "";

      if (eligibilityWrap && eligibilityList) {
        eligibilityList.innerHTML = "";
        if (eligibility.length) {
          eligibility.forEach((rule) => {
            const li = document.createElement("li");
            li.textContent = rule;
            eligibilityList.appendChild(li);
          });
          eligibilityWrap.style.display = "block";
        } else {
          eligibilityWrap.style.display = "none";
        }
      }

      fieldsWrap.innerHTML = "";
      questions.forEach((q, idx) => {
        const group = document.createElement("div");
        group.className = "form-group";

        const label = document.createElement("label");
        label.className = "form-label";
        const fieldId = `modal_q_${q.key}`;
        label.setAttribute("for", fieldId);
        label.textContent = `${idx + 1}. ${q.label}${q.required ? " *" : ""}`;
        group.appendChild(label);

        if (q.type === "select") {
          const select = document.createElement("select");
          select.id = fieldId;
          select.name = `q_${q.key}`;
          select.className = "form-control";
          if (q.required) select.required = true;

          const placeholderOpt = document.createElement("option");
          placeholderOpt.value = "";
          placeholderOpt.textContent = "Select an option...";
          select.appendChild(placeholderOpt);

          (q.options || []).forEach((optText) => {
            const opt = document.createElement("option");
            opt.value = optText;
            opt.textContent = optText;
            select.appendChild(opt);
          });
          group.appendChild(select);
        } else {
          const input = document.createElement("input");
          input.type = "text";
          input.id = fieldId;
          input.name = `q_${q.key}`;
          input.className = "form-control";
          input.maxLength = 300;
          input.placeholder = q.placeholder || "Enter your answer";
          if (q.required) input.required = true;
          group.appendChild(input);
        }

        fieldsWrap.appendChild(group);
      });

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

window.renderAnswerItems = function renderAnswerItems(container, answers) {
  if (!container) return;
  container.innerHTML = "";
  if (!answers || !answers.length) {
    const empty = document.createElement("p");
    empty.style.color = "var(--text-muted)";
    empty.textContent = "No questionnaire answers recorded.";
    container.appendChild(empty);
    return;
  }

  answers.forEach((item) => {
    const box = document.createElement("div");
    box.style.padding = "0.7rem 0.85rem";
    box.style.background = "var(--bg)";
    box.style.border = "1px solid var(--border)";
    box.style.borderRadius = "var(--radius-sm)";

    const qEl = document.createElement("div");
    qEl.style.fontSize = "0.82rem";
    qEl.style.fontWeight = "600";
    qEl.style.color = "var(--text-secondary)";
    qEl.textContent = item.question;

    const aEl = document.createElement("div");
    aEl.style.fontSize = "0.94rem";
    aEl.style.fontWeight = "600";
    aEl.style.marginTop = "0.2rem";
    aEl.textContent = item.answer;

    box.appendChild(qEl);
    box.appendChild(aEl);
    container.appendChild(box);
  });
};

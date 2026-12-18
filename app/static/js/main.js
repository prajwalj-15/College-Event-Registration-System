/**
 * CampusConnect Shared Frontend Logic
 * Handles responsive sidebar drawer, alert dismissal, category/search/date filtering,
 * interactive event calendar, notifications filtering, and registration modals.
 */

document.addEventListener("DOMContentLoaded", () => {
  initSidebarToggle();
  initAlertDismiss();
  initEventFiltering();
  initEventCalendar();
  initNotificationsFilter();
  initClientValidation();
  initQuickLoginModal();
  initEventQuestionsModal();
});

function initSidebarToggle() {
  const toggleBtn = document.getElementById("navToggle");
  const sidebar = document.getElementById("appSidebar");
  const backdrop = document.getElementById("sidebarBackdrop");
  if (!toggleBtn || !sidebar) return;

  function setOpen(open) {
    sidebar.classList.toggle("open", open);
    if (backdrop) backdrop.classList.toggle("open", open);
    toggleBtn.setAttribute("aria-expanded", String(open));
  }

  toggleBtn.addEventListener("click", () => {
    setOpen(!sidebar.classList.contains("open"));
  });

  if (backdrop) {
    backdrop.addEventListener("click", () => setOpen(false));
  }

  sidebar.querySelectorAll(".sidebar-link").forEach((link) => {
    link.addEventListener("click", () => {
      if (window.innerWidth <= 1024) setOpen(false);
    });
  });
}

function initAlertDismiss() {
  document.querySelectorAll(".alert-close").forEach((btn) => {
    btn.addEventListener("click", () => {
      const alert = btn.closest(".alert");
      if (alert) alert.remove();
    });
  });
}

let activeDateFilter = null;
let applyEventFiltersFn = null;

function initEventFiltering() {
  const grid = document.getElementById("eventsGrid");
  if (!grid) return;

  const cards = Array.from(grid.querySelectorAll(".event-card"));
  const pills = Array.from(document.querySelectorAll(".pill-btn[data-category]"));
  const searchInput = document.getElementById("eventSearch");
  const emptyFilterState = document.getElementById("emptyFilterState");
  const clearDateBtn = document.getElementById("clearCalendarFilterBtn");
  const dateBanner = document.getElementById("calendarFilterBanner");

  const activePill = pills.find((p) => p.classList.contains("active"));
  let activeCategory = activePill ? (activePill.dataset.category || "all") : "all";

  function applyFilters() {
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    let visibleCount = 0;

    cards.forEach((card) => {
      const category = (card.dataset.category || "").toLowerCase();
      const searchText = (card.dataset.search || "").toLowerCase();
      const dateIso = card.dataset.dateIso || "";

      const matchesCategory =
        activeCategory === "all" || category === activeCategory.toLowerCase();
      const matchesQuery = !query || searchText.includes(query);
      const matchesDate = !activeDateFilter || dateIso === activeDateFilter;

      if (matchesCategory && matchesQuery && matchesDate) {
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

  applyEventFiltersFn = applyFilters;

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

  if (clearDateBtn) {
    clearDateBtn.addEventListener("click", () => {
      activeDateFilter = null;
      if (dateBanner) dateBanner.style.display = "none";
      document.querySelectorAll(".calendar-day.selected").forEach((el) => {
        el.classList.remove("selected");
      });
      applyFilters();
    });
  }

  applyFilters();
}

function initEventCalendar() {
  const dataScript = document.getElementById("calendarEventsData");
  const daysGrid = document.getElementById("calendarDaysGrid");
  const monthLabel = document.getElementById("calendarMonthLabel");
  const prevBtn = document.getElementById("calPrevBtn");
  const nextBtn = document.getElementById("calNextBtn");
  const selectedWrap = document.getElementById("calendarSelectedEvents");
  const dateBanner = document.getElementById("calendarFilterBanner");
  const dateBannerText = document.getElementById("calendarFilterDateText");

  if (!dataScript || !daysGrid || !monthLabel) return;

  let events = [];
  try {
    events = JSON.parse(dataScript.textContent || "[]");
  } catch (_err) {
    events = [];
  }

  const eventsByDate = {};
  events.forEach((ev) => {
    if (!eventsByDate[ev.date_iso]) eventsByDate[ev.date_iso] = [];
    eventsByDate[ev.date_iso].push(ev);
  });

  let viewDate = new Date();
  if (events.length > 0 && events[0].date_iso) {
    const parts = events[0].date_iso.split("-").map(Number);
    if (parts.length === 3) {
      viewDate = new Date(parts[0], parts[1] - 1, 1);
    }
  } else {
    viewDate = new Date(viewDate.getFullYear(), viewDate.getMonth(), 1);
  }

  let selectedIso = events.length > 0 ? events[0].date_iso : null;

  function renderSelectedEvents(dateIso) {
    if (!selectedWrap) return;
    selectedWrap.innerHTML = "";
    const list = dateIso ? (eventsByDate[dateIso] || []) : [];

    if (!dateIso || !list.length) {
      const hint = document.createElement("span");
      hint.style.fontSize = "0.78rem";
      hint.style.color = "var(--text-muted)";
      hint.textContent = dateIso
        ? `No events scheduled on ${dateIso}.`
        : "Select a highlighted date to preview events.";
      selectedWrap.appendChild(hint);
      return;
    }

    list.forEach((ev) => {
      const box = document.createElement("div");
      box.className = "calendar-mini-item";

      const title = document.createElement("strong");
      title.textContent = ev.title;

      const meta = document.createElement("span");
      meta.textContent = `${ev.category} • ${ev.venue} (${ev.seats_left} seats left)`;

      box.appendChild(title);
      box.appendChild(meta);
      selectedWrap.appendChild(box);
    });
  }

  function renderCalendar() {
    const year = viewDate.getFullYear();
    const month = viewDate.getMonth();
    const monthNames = [
      "January", "February", "March", "April", "May", "June",
      "July", "August", "September", "October", "November", "December"
    ];
    monthLabel.textContent = `${monthNames[month]} ${year}`;
    daysGrid.innerHTML = "";

    const firstDay = new Date(year, month, 1).getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const today = new Date();
    const todayIso = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;

    for (let i = 0; i < firstDay; i += 1) {
      const spacer = document.createElement("span");
      spacer.className = "calendar-day muted";
      daysGrid.appendChild(spacer);
    }

    for (let day = 1; day <= daysInMonth; day += 1) {
      const iso = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "calendar-day";
      btn.textContent = String(day);

      if (eventsByDate[iso]) btn.classList.add("has-event");
      if (iso === todayIso) btn.classList.add("today");
      if (iso === selectedIso) btn.classList.add("selected");

      btn.addEventListener("click", () => {
        selectedIso = iso;
        renderCalendar();
        renderSelectedEvents(iso);

        if (dateBanner && dateBannerText && applyEventFiltersFn) {
          if (eventsByDate[iso]) {
            activeDateFilter = iso;
            dateBannerText.textContent = iso;
            dateBanner.style.display = "flex";
          } else {
            activeDateFilter = null;
            dateBanner.style.display = "none";
          }
          applyEventFiltersFn();
        }
      });

      daysGrid.appendChild(btn);
    }

    renderSelectedEvents(selectedIso);
  }

  if (prevBtn) {
    prevBtn.addEventListener("click", () => {
      viewDate = new Date(viewDate.getFullYear(), viewDate.getMonth() - 1, 1);
      renderCalendar();
    });
  }

  if (nextBtn) {
    nextBtn.addEventListener("click", () => {
      viewDate = new Date(viewDate.getFullYear(), viewDate.getMonth() + 1, 1);
      renderCalendar();
    });
  }

  renderCalendar();
}

function initNotificationsFilter() {
  const filterBtns = Array.from(document.querySelectorAll(".js-notif-filter"));
  const cards = Array.from(document.querySelectorAll(".js-notif-card"));
  const emptyState = document.getElementById("notifEmptyState");
  if (!filterBtns.length || !cards.length) return;

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      filterBtns.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const targetType = btn.dataset.notifType || "all";
      let visible = 0;

      cards.forEach((card) => {
        const show = targetType === "all" || card.dataset.notifType === targetType;
        card.style.display = show ? "flex" : "none";
        if (show) visible += 1;
      });

      if (emptyState) {
        emptyState.style.display = visible === 0 ? "block" : "none";
      }
    });
  });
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
    box.style.padding = "0.75rem 0.9rem";
    box.style.background = "rgba(255, 255, 255, 0.04)";
    box.style.border = "1px solid var(--border-subtle)";
    box.style.borderRadius = "var(--radius-sm)";

    const qEl = document.createElement("div");
    qEl.style.fontSize = "0.8rem";
    qEl.style.fontWeight = "600";
    qEl.style.color = "#a5b4fc";
    qEl.textContent = item.question;

    const aEl = document.createElement("div");
    aEl.style.fontSize = "0.94rem";
    aEl.style.fontWeight = "600";
    aEl.style.color = "#ffffff";
    aEl.style.marginTop = "0.22rem";
    aEl.textContent = item.answer;

    box.appendChild(qEl);
    box.appendChild(aEl);
    container.appendChild(box);
  });
};

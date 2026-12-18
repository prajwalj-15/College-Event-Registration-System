/**
 * CampusConnect Admin Dashboard Interactions
 * Handles Create/Edit/Delete Event modals and student roster filtering.
 */

document.addEventListener("DOMContentLoaded", () => {
  initEventModal();
  initDeleteEventModal();
  initRosterFilter();
  initStudentSummaryFilter();
  initNotifyEventShortcuts();
  initAdminAnswersModal();
});

function initEventModal() {
  const modal = document.getElementById("eventModal");
  const form = document.getElementById("eventForm");
  const modalTitle = document.getElementById("eventModalTitle");
  const submitBtn = document.getElementById("eventModalSubmit");
  const openCreateBtn = document.getElementById("openCreateEventBtn");
  const closeBtns = document.querySelectorAll("[data-close-event-modal]");

  if (!modal || !form) return;

  const fields = {
    title: form.querySelector('[name="title"]'),
    category: form.querySelector('[name="category"]'),
    event_date: form.querySelector('[name="event_date"]'),
    venue: form.querySelector('[name="venue"]'),
    capacity: form.querySelector('[name="capacity"]'),
    image_url: form.querySelector('[name="image_url"]'),
    description: form.querySelector('[name="description"]'),
  };

  if (openCreateBtn) {
    openCreateBtn.addEventListener("click", () => {
      form.reset();
      form.setAttribute("action", openCreateBtn.dataset.createUrl);
      if (modalTitle) modalTitle.textContent = "Create New College Event";
      if (submitBtn) submitBtn.textContent = "Create Event";
      modal.classList.add("open");
    });
  }

  document.querySelectorAll(".js-edit-event").forEach((btn) => {
    btn.addEventListener("click", () => {
      form.setAttribute("action", btn.dataset.updateUrl);
      if (modalTitle) modalTitle.textContent = "Edit Event Details";
      if (submitBtn) submitBtn.textContent = "Save Changes";

      if (fields.title) fields.title.value = btn.dataset.title || "";
      if (fields.category) fields.category.value = btn.dataset.category || "Technology";
      if (fields.event_date) fields.event_date.value = btn.dataset.eventDate || "";
      if (fields.venue) fields.venue.value = btn.dataset.venue || "";
      if (fields.capacity) fields.capacity.value = btn.dataset.capacity || "50";
      if (fields.image_url) fields.image_url.value = btn.dataset.imageUrl || "";
      if (fields.description) fields.description.value = btn.dataset.description || "";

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

function initDeleteEventModal() {
  const modal = document.getElementById("deleteEventModal");
  const nameEl = document.getElementById("deleteEventName");
  const form = document.getElementById("deleteEventForm");
  const closeBtns = document.querySelectorAll("[data-close-delete-modal]");

  if (!modal || !form) return;

  document.querySelectorAll(".js-delete-event").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (nameEl) nameEl.textContent = btn.dataset.title || "this event";
      form.setAttribute("action", btn.dataset.deleteUrl || "");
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

function initRosterFilter() {
  const eventFilter = document.getElementById("rosterEventFilter");
  const searchFilter = document.getElementById("rosterSearchInput");
  const rows = Array.from(document.querySelectorAll("#rosterTableBody tr[data-event-id]"));
  const emptyRow = document.getElementById("rosterEmptyFilter");

  if (!rows.length) return;

  function filterRows() {
    const selectedEvent = eventFilter ? eventFilter.value : "all";
    const query = (searchFilter ? searchFilter.value : "").trim().toLowerCase();
    let visible = 0;

    rows.forEach((row) => {
      const matchesEvent = selectedEvent === "all" || row.dataset.eventId === selectedEvent;
      const matchesSearch = !query || (row.dataset.search || "").toLowerCase().includes(query);

      if (matchesEvent && matchesSearch) {
        row.style.display = "";
        visible += 1;
      } else {
        row.style.display = "none";
      }
    });

    if (emptyRow) {
      emptyRow.style.display = visible === 0 ? "" : "none";
    }
  }

  if (eventFilter) eventFilter.addEventListener("change", filterRows);
  if (searchFilter) searchFilter.addEventListener("input", filterRows);
}

function initStudentSummaryFilter() {
  const searchInput = document.getElementById("studentSummarySearch");
  const rows = Array.from(document.querySelectorAll("#studentSummaryBody tr[data-search]"));
  const emptyRow = document.getElementById("studentSummaryEmpty");

  if (!searchInput || !rows.length) return;

  searchInput.addEventListener("input", () => {
    const query = searchInput.value.trim().toLowerCase();
    let visible = 0;

    rows.forEach((row) => {
      const matches = !query || (row.dataset.search || "").toLowerCase().includes(query);
      row.style.display = matches ? "" : "none";
      if (matches) visible += 1;
    });

    if (emptyRow) {
      emptyRow.style.display = visible === 0 ? "" : "none";
    }
  });
}

function initNotifyEventShortcuts() {
  const select = document.getElementById("msgEventSelect");
  const subjectInput = document.getElementById("msgSubject");
  const section = document.getElementById("event-messages");

  if (!select) return;

  document.querySelectorAll(".js-notify-event").forEach((btn) => {
    btn.addEventListener("click", () => {
      const eventId = btn.dataset.eventId || "";
      if (eventId) {
        select.value = eventId;
      }
      if (section) {
        section.scrollIntoView({ behavior: "smooth", block: "start" });
      }
      if (subjectInput) {
        subjectInput.focus();
      }
    });
  });
}

function initAdminAnswersModal() {
  const modal = document.getElementById("adminAnswersModal");
  const studentEl = document.getElementById("adminAnswersStudent");
  const eventEl = document.getElementById("adminAnswersEvent");
  const listEl = document.getElementById("adminAnswersList");
  const closeBtns = document.querySelectorAll("[data-close-admin-answers]");

  if (!modal || !listEl) return;

  document.querySelectorAll(".js-admin-view-answers").forEach((btn) => {
    btn.addEventListener("click", () => {
      let answers = [];
      try {
        answers = JSON.parse(btn.dataset.answers || "[]");
      } catch (_err) {
        answers = [];
      }
      if (studentEl) studentEl.textContent = btn.dataset.student || "";
      if (eventEl) eventEl.textContent = btn.dataset.event || "";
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

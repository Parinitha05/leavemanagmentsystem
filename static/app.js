document.addEventListener("DOMContentLoaded", () => {
  const flashes = document.querySelectorAll(".flash");
  if (flashes.length > 0) {
    window.setTimeout(() => {
      flashes.forEach((flash) => {
        flash.style.transition = "opacity 400ms ease, transform 400ms ease";
        flash.style.opacity = "0";
        flash.style.transform = "translateY(-8px)";
      });
    }, 3200);
  }

  const revealItems = document.querySelectorAll(".reveal-on-scroll");
  if (revealItems.length > 0) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.18 }
    );

    revealItems.forEach((item) => observer.observe(item));
  }

  const toggleBtn = document.getElementById("theme-toggle");
  const themeStorageKey = "leave-theme";
  const themeLogos = {
    dark: `
      <span class="theme-logo" aria-hidden="true">
        <svg viewBox="0 0 24 24" focusable="false">
          <path class="theme-fill" d="M12 3.75A8.25 8.25 0 1 0 20.25 12 6.75 6.75 0 0 1 12 3.75Z"></path>
        </svg>
      </span>
    `,
    light: `
      <span class="theme-logo" aria-hidden="true">
        <svg viewBox="0 0 24 24" focusable="false">
          <circle cx="12" cy="12" r="4.5"></circle>
          <path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M19.4 4.6l-2.1 2.1M6.7 17.3l-2.1 2.1"></path>
        </svg>
      </span>
    `,
  };

  const applyTheme = (theme) => {
    const isDark = theme === "dark";
    document.body.classList.toggle("dark-mode", isDark);
    document.body.dataset.theme = theme;
    if (toggleBtn) {
      toggleBtn.innerHTML = isDark ? themeLogos.light : themeLogos.dark;
      toggleBtn.setAttribute("aria-label", `Switch to ${isDark ? "light" : "dark"} theme`);
    }
  };

  const savedTheme = localStorage.getItem(themeStorageKey);
  const preferredTheme = savedTheme || "light";
  applyTheme(preferredTheme);

  toggleBtn?.addEventListener("click", () => {
    const nextTheme = document.body.classList.contains("dark-mode") ? "light" : "dark";
    localStorage.setItem(themeStorageKey, nextTheme);
    applyTheme(nextTheme);
  });

  const editModal = document.querySelector("#employee-edit-modal");
  const editBackdrop = document.querySelector("#employee-edit-backdrop");
  const editForm = document.querySelector("#employee-edit-form");
  const editIdInput = document.querySelector("#employee-edit-id");
  const editNameInput = document.querySelector("#employee-edit-name");
  const editTotalLeaveInput = document.querySelector("#employee-edit-total-leave");
  const editCloseButtons = document.querySelectorAll("#employee-edit-close, #employee-edit-cancel");
  const editTriggers = document.querySelectorAll(".employee-edit-trigger");

  const closeEditModal = () => {
    if (!editModal || !editBackdrop) {
      return;
    }
    document.body.classList.remove("modal-open");
    editModal.hidden = true;
    editBackdrop.hidden = true;
    editModal.setAttribute("aria-hidden", "true");
  };

  const openEditModal = (trigger) => {
    if (!editModal || !editBackdrop || !editForm || !editIdInput || !editNameInput || !editTotalLeaveInput) {
      return;
    }

    const employeeId = trigger.dataset.employeeId || "";
    const employeeName = trigger.dataset.employeeName || "";
    const employeeTotalLeave = trigger.dataset.employeeTotalLeave || "";

    editForm.action = `/employees/${employeeId}/edit`;
    editIdInput.value = employeeId;
    editNameInput.value = employeeName;
    editTotalLeaveInput.value = employeeTotalLeave;
    document.body.classList.add("modal-open");
    editModal.hidden = false;
    editBackdrop.hidden = false;
    editModal.setAttribute("aria-hidden", "false");
    editNameInput.focus();
  };

  editTriggers.forEach((trigger) => {
    trigger.addEventListener("click", () => openEditModal(trigger));
  });

  editCloseButtons.forEach((button) => {
    button.addEventListener("click", closeEditModal);
  });

  editBackdrop?.addEventListener("click", closeEditModal);
  const leaveModal = document.querySelector("#leave-request-modal");
  const leaveBackdrop = document.querySelector("#leave-request-backdrop");
  const leaveOpenButton = document.querySelector("#leave-request-open");
  const leaveCloseButtons = document.querySelectorAll("#leave-request-close, #leave-request-cancel");

  const closeLeaveModal = () => {
    if (!leaveModal || !leaveBackdrop) {
      return;
    }
    document.body.classList.remove("modal-open");
    leaveModal.hidden = true;
    leaveBackdrop.hidden = true;
    leaveModal.setAttribute("aria-hidden", "true");
  };

  const openLeaveModal = () => {
    if (!leaveModal || !leaveBackdrop) {
      return;
    }
    document.body.classList.add("modal-open");
    leaveModal.hidden = false;
    leaveBackdrop.hidden = false;
    leaveModal.setAttribute("aria-hidden", "false");
    document.querySelector("#leave-request-form select")?.focus();
  };

  leaveOpenButton?.addEventListener("click", openLeaveModal);
  leaveCloseButtons.forEach((button) => {
    button.addEventListener("click", closeLeaveModal);
  });
  leaveBackdrop?.addEventListener("click", closeLeaveModal);

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeEditModal();
      closeLeaveModal();
    }
  });

  const leaveForm = document.querySelector("#leave-request-form");
  if (!leaveForm) {
    return;
  }

  const employeeSelect = document.querySelector("#employee_id");
  const startDateInput = document.querySelector("#start_date");
  const endDateInput = document.querySelector("#end_date");
  const availableDaysText = document.querySelector("#available-days-text");
  const validationMessage = document.querySelector("#request-validation-message");
  const submitButton = document.querySelector("#leave-submit-button");

  const getAvailableDays = () => {
    const availableDays = employeeSelect?.dataset?.availableDays;
    if (!availableDays) {
      return null;
    }
    return Number(availableDays);
  };

  const getRequestedDays = () => {
    const start = startDateInput?.value;
    const end = endDateInput?.value;
    if (!start || !end) {
      return null;
    }

    const startDate = new Date(start);
    const endDate = new Date(end);
    const diffMs = endDate.getTime() - startDate.getTime();
    const days = Math.floor(diffMs / (1000 * 60 * 60 * 24)) + 1;
    return Number.isNaN(days) ? null : days;
  };

  const updateRequestValidation = () => {
    const availableDays = getAvailableDays();
    const requestedDays = getRequestedDays();

    if (availableDays === null || !availableDaysText || !validationMessage || !submitButton) {
      return;
    }

    availableDaysText.textContent = `You can request up to ${availableDays} day(s). Pending requests are already counted.`;

    if (requestedDays === null) {
      validationMessage.hidden = true;
      submitButton.disabled = false;
      return;
    }

    if (requestedDays <= 0) {
      validationMessage.textContent = "End date must be on or after start date.";
      validationMessage.hidden = false;
      submitButton.disabled = true;
      return;
    }

    if (requestedDays > availableDays) {
      validationMessage.textContent = `This request is for ${requestedDays} day(s), but only ${availableDays} day(s) are available.`;
      validationMessage.hidden = false;
      submitButton.disabled = true;
      return;
    }

    validationMessage.hidden = true;
    submitButton.disabled = false;
  };

  startDateInput?.addEventListener("input", updateRequestValidation);
  endDateInput?.addEventListener("input", updateRequestValidation);
  updateRequestValidation();
});

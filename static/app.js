const wireForm = () => {
  const form = document.querySelector("#procurement-form");
  const submit = document.querySelector("#submit-button");

  if (!form || !submit) return;

  form.addEventListener("submit", () => {
    submit.disabled = true;
    submit.textContent = "Running agents...";
  });
};

const timelineItems = () => Array.from(document.querySelectorAll(".timeline-item"));

const applyTimelineFilters = () => {
  const search = document.querySelector("#timeline-search");
  const activeFilter = document.querySelector(".filter-chip.active")?.dataset.filter || "all";
  const query = search?.value.trim().toLowerCase() || "";

  timelineItems().forEach((item) => {
    const textMatch = query.length === 0 || item.textContent.toLowerCase().includes(query);
    const filterMatch =
      activeFilter === "all" ||
      item.dataset.agent.includes(activeFilter) ||
      item.dataset.type.includes(activeFilter);

    item.hidden = !(textMatch && filterMatch);
  });
};

const wireTimelineSearch = () => {
  const search = document.querySelector("#timeline-search");
  if (!search) return;

  search.addEventListener("input", applyTimelineFilters);
};

const wireTimelineFilters = () => {
  document.querySelectorAll(".filter-chip").forEach((button) => {
    button.addEventListener("click", () => {
      document.querySelectorAll(".filter-chip").forEach((chip) => chip.classList.remove("active"));
      button.classList.add("active");
      applyTimelineFilters();
    });
  });
};

const wirePayloadControls = () => {
  const setOpen = (open) => {
    document.querySelectorAll(".payload-details").forEach((details) => {
      details.open = open;
    });
  };

  document.querySelector("#expand-payloads")?.addEventListener("click", () => setOpen(true));
  document.querySelector("#collapse-payloads")?.addEventListener("click", () => setOpen(false));
};

const wireTimelineSelection = () => {
  document.querySelectorAll(".timeline-card").forEach((card) => {
    card.addEventListener("click", (event) => {
      if (event.target.closest("details") || event.target.closest("summary")) return;
      document.querySelectorAll(".timeline-card").forEach((item) => item.classList.remove("active"));
      card.classList.add("active");
    });
  });
};

document.addEventListener("DOMContentLoaded", () => {
  wireForm();
  wireTimelineSearch();
  wireTimelineFilters();
  wirePayloadControls();
  wireTimelineSelection();
});

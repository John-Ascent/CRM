// Ascent CRM - Client-side logic

document.addEventListener("DOMContentLoaded", function () {
  // Dynamic building dropdown based on selected client
  const clientSelect = document.getElementById("client_id");
  const buildingSelect = document.getElementById("building_id");

  if (clientSelect && buildingSelect) {
    clientSelect.addEventListener("change", function () {
      const clientId = this.value;
      buildingSelect.innerHTML = '<option value="">-- Select Building --</option>';

      if (!clientId) return;

      fetch(`/api/clients/${clientId}/buildings`)
        .then((res) => res.json())
        .then((buildings) => {
          buildings.forEach((b) => {
            const opt = document.createElement("option");
            opt.value = b.id;
            opt.textContent = b.name;
            buildingSelect.appendChild(opt);
          });
        });
    });
  }

  // Confirm delete actions
  document.querySelectorAll("form.delete-form").forEach((form) => {
    form.addEventListener("submit", function (e) {
      if (!confirm("Are you sure you want to delete this? This cannot be undone.")) {
        e.preventDefault();
      }
    });
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("reservationForm");
  if (!form) return;

  const moduleSelect = document.getElementById("module");
  const typeSelect = document.getElementById("fileType");
  const authorInput = document.getElementById("author");
  const nextNumberInput = document.getElementById("nextNumber");
  const previewInput = document.getElementById("filenamePreview");
  const reserveBtn = document.getElementById("reserveBtn");
  const alertArea = document.getElementById("alertArea");

  const showAlert = (message, variant = "danger") => {
    alertArea.innerHTML = `
      <div class="alert alert-${variant} alert-dismissible fade show" role="alert">
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
      </div>
    `;
  };

  const clearAlert = () => {
    alertArea.innerHTML = "";
  };

  const canReserve = () => {
    return !!moduleSelect.value && !!typeSelect.value && !!authorInput.value.trim() && !!nextNumberInput.value;
  };

  const refreshReserveButton = () => {
    reserveBtn.disabled = !canReserve();
  };

  const resetPreview = () => {
    nextNumberInput.value = "";
    previewInput.value = "";
    refreshReserveButton();
  };

  const fetchNextNumber = async () => {
    clearAlert();
    if (!moduleSelect.value || !typeSelect.value) {
      resetPreview();
      return;
    }

    try {
      reserveBtn.disabled = true;
      const params = new URLSearchParams({
        module: moduleSelect.value,
        type: typeSelect.value,
      });
      const response = await fetch(`/api/next-number?${params.toString()}`);
      const data = await response.json();

      if (!response.ok) {
        resetPreview();
        showAlert(data.error || "Unable to calculate next number.");
        return;
      }

      nextNumberInput.value = data.next_number;
      previewInput.value = data.filename_preview;
      refreshReserveButton();
    } catch (error) {
      resetPreview();
      showAlert("Unexpected network error while calculating next number.");
    }
  };

  moduleSelect.addEventListener("change", fetchNextNumber);
  typeSelect.addEventListener("change", fetchNextNumber);
  authorInput.addEventListener("input", refreshReserveButton);

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearAlert();

    if (!canReserve()) {
      showAlert("Please select module/type and fill your name.");
      return;
    }

    try {
      reserveBtn.disabled = true;
      const payload = {
        module: moduleSelect.value,
        type: typeSelect.value,
        author: authorInput.value.trim(),
      };

      const response = await fetch("/api/reserve", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();
      if (!response.ok) {
        showAlert(data.error || "Could not reserve filename.");
        await fetchNextNumber();
        return;
      }

      showAlert(`Reserved: <strong>${data.reservation.name}</strong>`, "success");
      previewInput.value = data.reservation.name;
      nextNumberInput.value = data.reservation.number;
      await fetchNextNumber();
    } catch (error) {
      showAlert("Unexpected network error while reserving filename.");
    } finally {
      refreshReserveButton();
    }
  });
});

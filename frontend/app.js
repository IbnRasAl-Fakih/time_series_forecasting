const dropZone = document.getElementById("drop-zone");
const fileInput = document.getElementById("file-input");
const uploadStatus = document.getElementById("upload-status");
const timeColSelect = document.getElementById("time-col");
const valueColSelect = document.getElementById("value-col");
const testSizeInput = document.getElementById("test-size");
const modelSelect = document.getElementById("model");
const runButton = document.getElementById("run-forecast");
const loader = document.getElementById("loader");

const nextValue = document.getElementById("next-value");
const maeValue = document.getElementById("mae");
const rmseValue = document.getElementById("rmse");
const mapeValue = document.getElementById("mape");

let uploadedFileId = null;

const formatNumber = (value) => {
  if (value === null || value === undefined || Number.isNaN(value)) return "-";
  return Number(value).toFixed(4);
};

const setStatus = (text, isError = false) => {
  uploadStatus.textContent = text;
  uploadStatus.style.color = isError ? "#c1121f" : "#6d6a75";
};

const populateSelect = (select, options) => {
  select.innerHTML = "";
  options.forEach((opt) => {
    const option = document.createElement("option");
    option.value = opt;
    option.textContent = opt;
    select.appendChild(option);
  });
};

const handleUpload = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  setStatus("Uploading...");
  try {
    const response = await fetch("/upload", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "Upload failed");
    }

    const data = await response.json();
    uploadedFileId = data.file_id;
    populateSelect(timeColSelect, data.columns);
    populateSelect(valueColSelect, data.columns);
    setStatus("File uploaded. Configure and run forecast.");
  } catch (error) {
    setStatus(error.message, true);
  }
};

const runForecast = async () => {
  if (!uploadedFileId) {
    setStatus("Upload a file first.", true);
    return;
  }

  loader.classList.remove("hidden");
  try {
    const payload = {
      file_id: uploadedFileId,
      time_col: timeColSelect.value,
      value_col: valueColSelect.value,
      test_size: Number(testSizeInput.value),
      model: modelSelect.value,
    };

    const response = await fetch("/forecast", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "Forecast failed");
    }

    const data = await response.json();
    const fig = JSON.parse(data.plot_json);
    Plotly.react("chart", fig.data, fig.layout, { responsive: true });

    nextValue.textContent = formatNumber(data.next_prediction);
    maeValue.textContent = formatNumber(data.metrics.MAE);
    rmseValue.textContent = formatNumber(data.metrics.RMSE);
    mapeValue.textContent = formatNumber(data.metrics.MAPE);
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    loader.classList.add("hidden");
  }
};

dropZone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropZone.classList.add("dragover");
});

const dropZoneLeave = () => dropZone.classList.remove("dragover");
dropZone.addEventListener("dragleave", dropZoneLeave);
dropZone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropZone.classList.remove("dragover");
  const file = event.dataTransfer.files[0];
  if (file) handleUpload(file);
});

fileInput.addEventListener("change", (event) => {
  const file = event.target.files[0];
  if (file) handleUpload(file);
});

runButton.addEventListener("click", runForecast);

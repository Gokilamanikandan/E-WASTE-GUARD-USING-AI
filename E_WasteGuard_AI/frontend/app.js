/**
 * E-WasteGuard AI frontend logic.
 * Talks to the FastAPI backend at the same origin (see backend/main.py).
 */
const API_BASE = ""; // same-origin; change if hosting frontend separately

const els = {
  modelBadge: document.getElementById("modelBadge"),
  statTotalScans: document.getElementById("statTotalScans"),
  statComponents: document.getElementById("statComponents"),
  statHazardous: document.getElementById("statHazardous"),
  statReusable: document.getElementById("statReusable"),
  statRecyclable: document.getElementById("statRecyclable"),
  dropzone: document.getElementById("dropzone"),
  fileInput: document.getElementById("fileInput"),
  previewWrap: document.getElementById("previewWrap"),
  previewImg: document.getElementById("previewImg"),
  analyzeBtn: document.getElementById("analyzeBtn"),
  statusMsg: document.getElementById("statusMsg"),
  resultsPanel: document.getElementById("resultsPanel"),
  disclaimer: document.getElementById("disclaimer"),
  resultsList: document.getElementById("resultsList"),
  historyBody: document.getElementById("historyBody"),
};

let selectedFile = null;

function showStatus(message, type = "info") {
  els.statusMsg.textContent = message;
  els.statusMsg.className = `status-msg ${type}`;
  els.statusMsg.hidden = false;
}

function hideStatus() {
  els.statusMsg.hidden = true;
}

function pillClass(prefix, value) {
  return `pill ${prefix}-${String(value).replace(/\s+/g, "-")}`;
}

async function fetchHealth() {
  try {
    const res = await fetch(`${API_BASE}/api/health`);
    if (!res.ok) throw new Error("health check failed");
    const data = await res.json();
    if (data.demo_mode) {
      els.modelBadge.textContent = "Demo mode — custom model not installed";
      els.modelBadge.className = "badge badge-demo";
    } else {
      els.modelBadge.textContent = "Custom e-waste model active";
      els.modelBadge.className = "badge badge-custom";
    }
  } catch (err) {
    els.modelBadge.textContent = "Backend unreachable";
    els.modelBadge.className = "badge badge-unknown";
  }
}

async function fetchStats() {
  try {
    const res = await fetch(`${API_BASE}/api/stats`);
    if (!res.ok) return;
    const s = await res.json();
    els.statTotalScans.textContent = s.total_scans;
    els.statComponents.textContent = s.components_detected;
    els.statHazardous.textContent = s.hazardous_components;
    els.statReusable.textContent = s.reusable_components;
    els.statRecyclable.textContent = s.recyclable_components;
  } catch (err) {
    console.error("stats error", err);
  }
}

async function fetchHistory() {
  try {
    const res = await fetch(`${API_BASE}/api/history?limit=25`);
    if (!res.ok) return;
    const rows = await res.json();
    els.historyBody.innerHTML = "";
    for (const r of rows) {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${new Date(r.timestamp).toLocaleString()}</td>
        <td>${r.image_name}</td>
        <td>${r.risk_level}</td>
        <td>${r.recovery_category}</td>
        <td>${r.estimated_value != null ? r.estimated_value.toFixed(0) : "–"}</td>
        <td>${r.model_mode}</td>
      `;
      els.historyBody.appendChild(tr);
    }
  } catch (err) {
    console.error("history error", err);
  }
}

function handleFile(file) {
  if (!file) return;
  selectedFile = file;
  const url = URL.createObjectURL(file);
  els.previewImg.src = url;
  els.previewWrap.hidden = false;
  hideStatus();
  els.resultsPanel.hidden = true;
}

els.dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  els.dropzone.classList.add("dragover");
});
els.dropzone.addEventListener("dragleave", () => els.dropzone.classList.remove("dragover"));
els.dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  els.dropzone.classList.remove("dragover");
  if (e.dataTransfer.files.length) handleFile(e.dataTransfer.files[0]);
});
els.fileInput.addEventListener("change", (e) => handleFile(e.target.files[0]));

els.analyzeBtn.addEventListener("click", async () => {
  if (!selectedFile) return;
  els.analyzeBtn.disabled = true;
  showStatus("Checking image quality and running detection…", "info");

  const formData = new FormData();
  formData.append("file", selectedFile);

  try {
    const res = await fetch(`${API_BASE}/api/scan`, { method: "POST", body: formData });
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      showStatus(errBody.detail || "Server error while analyzing image.", "error");
      return;
    }
    const data = await res.json();

    if (!data.image_quality_ok) {
      showStatus(data.image_quality_message || "Image quality is insufficient.", "warn");
      els.resultsPanel.hidden = true;
      return;
    }

    hideStatus();
    renderResults(data);
    fetchStats();
    fetchHistory();
  } catch (err) {
    console.error(err);
    showStatus("Could not reach the backend. Is the server running?", "error");
  } finally {
    els.analyzeBtn.disabled = false;
  }
});

function renderResults(data) {
  els.resultsPanel.hidden = false;
  let disclaimerHtml = data.disclaimer;
  if (data.demo_mode_notice) {
    disclaimerHtml = `<strong>${data.demo_mode_notice}</strong><br/>${disclaimerHtml}`;
  }
  els.disclaimer.innerHTML = disclaimerHtml;

  els.resultsList.innerHTML = "";
  if (!data.detections.length) {
    els.resultsList.innerHTML = "<p>No components were confidently detected in this image.</p>";
    return;
  }

  for (const d of data.detections) {
    const card = document.createElement("div");
    card.className = "result-card";
    const valueStr = (d.estimated_value_min != null)
      ? `Indicative value: ₹${d.estimated_value_min}–₹${d.estimated_value_max}`
      : "Value not estimated (low confidence)";

    card.innerHTML = `
      <div class="row1">
        <span class="component-name">${d.component.replace(/_/g, " ")}</span>
        <span class="${pillClass('risk', d.risk_level)}">${d.risk_level} risk</span>
        <span class="${pillClass('cat', d.category)}">${d.category}</span>
        <span class="pill" style="background:rgba(255,255,255,0.08)">${(d.confidence * 100).toFixed(1)}% (${d.confidence_band.replace('_',' ')})</span>
      </div>
      <div class="meta">${d.safety_guidance}</div>
      <div class="meta"><strong>Recovery action:</strong> ${d.recovery_action}</div>
      <div class="value">${valueStr}</div>
    `;
    els.resultsList.appendChild(card);
  }
}

// Initial load
fetchHealth();
fetchStats();
fetchHistory();

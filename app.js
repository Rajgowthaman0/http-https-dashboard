/* ═══════════════════════════════════════════
   STATE
   ═══════════════════════════════════════════ */
let packets = [];
const state = { selectedId: null, query: "", filter: "all" };

/* ═══════════════════════════════════════════
   DOM REFERENCES
   ═══════════════════════════════════════════ */
const statusText       = document.getElementById("statusText");
const statusPulse      = document.getElementById("statusPulse");
const datasetStatus    = document.getElementById("datasetStatus");
const interfaceSelect  = document.getElementById("interfaceSelect");
const captureDuration  = document.getElementById("captureDuration");
const startCapture     = document.getElementById("startCapture");
const totalPacketCount = document.getElementById("totalPacketCount");
const httpPacketCount  = document.getElementById("httpPacketCount");
const httpsPacketCount = document.getElementById("httpsPacketCount");
const riskLevel        = document.getElementById("riskLevel");
const riskMetric       = document.getElementById("riskMetric");
const tbody            = document.getElementById("packetTable");
const packetDetails    = document.getElementById("packetDetails");
const exportJSONBtn    = document.getElementById("exportJSON");
const exportCSVBtn     = document.getElementById("exportCSV");
const filterButtons    = document.querySelectorAll(".tab");
const searchInput      = document.getElementById("packetSearch");

/* ═══════════════════════════════════════════
   DATA HELPERS
   ═══════════════════════════════════════════ */
function setDataset(dataset) {
  packets = dataset.packets || [];
  renderAll();
}

function textMatches(packet, query) {
  if (!query) return true;
  const q = query.toLowerCase();
  return (
    packet.host.toLowerCase().includes(q) ||
    packet.method.toLowerCase().includes(q) ||
    packet.path.toLowerCase().includes(q) ||
    packet.info.toLowerCase().includes(q) ||
    packet.payload.toLowerCase().includes(q)
  );
}

function filteredPackets() {
  return packets.filter((p) => {
    const protoOk = state.filter === "all" || p.protocol === state.filter;
    return protoOk && textMatches(p, state.query);
  });
}

/* ═══════════════════════════════════════════
   RENDER: METRICS + CHART
   ═══════════════════════════════════════════ */
function renderMetrics() {
  const http     = packets.filter(p => p.protocol === "HTTP");
  const https    = packets.filter(p => p.protocol === "HTTPS");
  const critical = packets.filter(p => p.risk === "Critical");
  const high     = packets.filter(p => p.risk === "High");

  totalPacketCount.textContent = packets.length;
  httpPacketCount.textContent  = http.length;
  httpsPacketCount.textContent = https.length;

  if (critical.length > 0) {
    riskLevel.textContent = "Critical";
    riskLevel.className = "metric-value risk critical";
  } else if (high.length > 0) {
    riskLevel.textContent = "High";
    riskLevel.className = "metric-value risk high";
  } else {
    riskLevel.textContent = "Low";
    riskLevel.className = "metric-value risk low";
  }

  riskMetric.textContent = `${critical.length} Critical, ${high.length} High`;

  // Chart
  const ctx = document.getElementById("trafficChart");
  if (ctx && window.Chart) {
    if (window._chart instanceof Chart) window._chart.destroy();
    window._chart = new Chart(ctx, {
      type: "doughnut",
      data: {
        labels: ["HTTP", "HTTPS"],
        datasets: [{
          data: [http.length, https.length],
          backgroundColor: ["rgba(239,68,68,0.75)", "rgba(16,185,129,0.75)"],
          borderColor: ["rgba(239,68,68,1)", "rgba(16,185,129,1)"],
          borderWidth: 2,
          hoverOffset: 6,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "72%",
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: "rgba(15,23,42,0.92)",
            titleFont: { family: "'Inter', sans-serif", size: 12 },
            bodyFont:  { family: "'Inter', sans-serif", size: 13 },
          },
        },
        animation: { duration: packets.length > 0 ? 700 : 0 },
      },
    });
  }
}

/* ═══════════════════════════════════════════
   RENDER: TABLE
   ═══════════════════════════════════════════ */
function renderTable() {
  const visible = filteredPackets();
  if (!visible.length) {
    tbody.innerHTML = `<tr><td colspan="9" style="text-align:center;color:var(--text-3);padding:48px 20px;">No packets match this view.</td></tr>`;
    return;
  }

  tbody.innerHTML = visible.map(p => `
    <tr data-id="${p.id}" class="${p.id === state.selectedId ? "selected" : ""}">
      <td>${p.id}</td>
      <td>${p.time}</td>
      <td><span class="badge ${p.protocol.toLowerCase()}">${p.protocol}</span></td>
      <td>${p.source}</td>
      <td>${p.destination}</td>
      <td>${p.host || "—"}</td>
      <td>${p.method || "—"}</td>
      <td>${p.info}</td>
      <td>
        <span class="risk ${p.risk.toLowerCase()}">${p.risk}</span>
        <div class="risk-note">${p.riskReason}</div>
      </td>
    </tr>
  `).join("");
}

function riskClass(p) {
  if (p.risk === "Critical") return "risk critical";
  if (p.risk === "High")     return "risk high";
  return "risk low";
}

/* ═══════════════════════════════════════════
   RENDER: INSPECTOR
   ═══════════════════════════════════════════ */
function renderDetails() {
  if (!state.selectedId) {
    packetDetails.innerHTML = `<div style="text-align:center;color:var(--text-3);padding:48px 16px;">Select a packet from the table to view details.</div>`;
    return;
  }

  const p = packets.find(pk => pk.id === state.selectedId);
  if (!p) return;

  const exposure = p.protocol === "HTTP"
    ? `<div class="field"><div class="field-label">🔴 Visible to sniffer</div><div class="field-value">${p.exposedFields.join(", ")}</div></div>`
    : `<div class="field"><div class="field-label">🟢 Encrypted</div><div class="field-value">${p.encryptedFields.join(", ")}</div></div>`;

  const payLabel = p.protocol === "HTTP" ? "📄 Readable Payload" : "🔐 TLS Record (Encrypted)";
  const payClass = p.protocol === "HTTP" ? "payload-readable" : "payload-encrypted";

  packetDetails.innerHTML = `
    <div class="field">
      <div class="field-label">🌐 Flow</div>
      <div class="field-value">${p.source} → ${p.destination}</div>
    </div>
    <div class="field">
      <div class="field-label">📍 Request</div>
      <div class="field-value">${p.method || "TLS"} ${p.host}${p.path || ""}</div>
    </div>
    ${exposure}
    <div class="field">
      <div class="field-label">${payLabel}</div>
      <pre class="${payClass}">${p.payload}</pre>
    </div>
    <div class="field">
      <div class="field-label">⚠️ Security Note</div>
      <div class="field-value">${p.securityNote}</div>
    </div>
  `;
}

function renderAll() {
  renderMetrics();
  renderTable();
  renderDetails();
}

/* ═══════════════════════════════════════════
   API: LOAD DATA
   ═══════════════════════════════════════════ */
async function loadInitial() {
  try {
    const res = await fetch("/api/latest");
    if (res.ok) setDataset(await res.json());
  } catch (e) { console.error("Load failed:", e); }
}

async function loadInterfaces() {
  try {
    const res = await fetch("/api/interfaces");
    if (!res.ok) return;
    const data = await res.json();
    interfaceSelect.innerHTML =
      `<option value="">Default${data.default ? " (" + data.default + ")" : ""}</option>` +
      data.interfaces.map(i => `<option value="${i.value}">${i.label}</option>`).join("");
  } catch (e) { console.error("Interfaces failed:", e); }
}

/* ═══════════════════════════════════════════
   API: CAPTURE
   ═══════════════════════════════════════════ */
async function beginCapture() {
  const duration = Number(captureDuration.value || 15);
  const iface = interfaceSelect.value;
  const qs = new URLSearchParams({ duration: String(duration) });
  if (iface) qs.set("iface", iface);

  startCapture.disabled = true;
  statusText.textContent = "Starting capture...";
  statusPulse.classList.add("capturing");

  try {
    const res = await fetch(`/api/capture?${qs}`, { method: "POST" });
    const result = await res.json();
    if (!res.ok) {
      alert(result.message);
      startCapture.disabled = false;
      statusPulse.classList.remove("capturing");
      return;
    }
    pollStatus();
  } catch (e) {
    alert("Capture failed to start.");
    startCapture.disabled = false;
    statusPulse.classList.remove("capturing");
  }
}

async function pollStatus() {
  try {
    const res = await fetch("/api/status");
    if (!res.ok) return;
    const s = await res.json();
    statusText.textContent = s.message;
    if (s.dataset) setDataset(s.dataset);

    if (s.running) {
      statusPulse.classList.add("capturing");
      setTimeout(pollStatus, 1000);
    } else {
      statusPulse.classList.remove("capturing");
      startCapture.disabled = false;
    }
  } catch (e) {
    console.error("Poll failed:", e);
    setTimeout(pollStatus, 1000);
  }
}

/* ═══════════════════════════════════════════
   EVENT LISTENERS
   ═══════════════════════════════════════════ */
tbody.addEventListener("click", (e) => {
  const tr = e.target.closest("tr");
  if (!tr || !tr.dataset.id) return;
  state.selectedId = Number(tr.dataset.id);
  renderTable();
  renderDetails();
});

filterButtons.forEach(btn => {
  btn.addEventListener("click", () => {
    filterButtons.forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    state.filter = btn.dataset.filter;
    renderTable();
  });
});

searchInput.addEventListener("input", (e) => {
  state.query = e.target.value;
  renderTable();
});

exportJSONBtn.addEventListener("click", () => {
  const blob = new Blob([JSON.stringify(packets, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "capture.json";
  a.click();
  URL.revokeObjectURL(a.href);
});

exportCSVBtn.addEventListener("click", () => {
  if (!packets.length) return;
  const headers = Object.keys(packets[0]).join(",");
  const rows = packets.map(p =>
    Object.values(p).map(v => `"${String(v).replace(/"/g, '""')}"`).join(",")
  );
  const blob = new Blob([headers + "\n" + rows.join("\n")], { type: "text/csv" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "capture.csv";
  a.click();
  URL.revokeObjectURL(a.href);
});

startCapture.addEventListener("click", beginCapture);

/* ═══════════════════════════════════════════
   THEME TOGGLE
   ═══════════════════════════════════════════ */
const themeToggle = document.getElementById("themeToggle");
const sunIcon  = themeToggle.querySelector(".sun");
const moonIcon = themeToggle.querySelector(".moon");

function setTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem("theme", theme);
  sunIcon.style.display  = theme === "dark" ? "none" : "inline";
  moonIcon.style.display = theme === "dark" ? "inline" : "none";
}

const saved = localStorage.getItem("theme");
if (saved) setTheme(saved);
else if (window.matchMedia("(prefers-color-scheme: dark)").matches) setTheme("dark");

themeToggle.addEventListener("click", () => {
  const cur = document.documentElement.getAttribute("data-theme");
  setTheme(cur === "dark" ? "light" : "dark");
});

/* ═══════════════════════════════════════════
   INIT
   ═══════════════════════════════════════════ */
loadInterfaces();
loadInitial();

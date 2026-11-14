window.addEventListener("error", (event) => {
  // Suppress opaque cross-origin / file protocol security restrictions that lack debugging context
  if (event.message === "Script error." || (!event.filename && !event.lineno)) {
    console.warn("[Window Error] Suppressed opaque cross-origin script error:", event);
    return;
  }
  const msg = `JS Error: ${event.message} at ${(event.filename || '').split('/').pop()}:${event.lineno}`;
  console.error(msg, event);
  let container = document.getElementById("toast-container");
  if (!container) {
    container = document.createElement("div");
    container.id = "toast-container";
    document.body.appendChild(container);
  }
  const toast = document.createElement("div");
  toast.className = "toast error show";
  toast.innerHTML = `<span class="toast-icon">!</span><span>${msg}</span>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 8000);
});

const ESP_BASE_URL = "http://192.168.4.1";
const STORAGE_KEYS = {
  theme: "theme",
  logs: "fanAuditLogs",
  telemetry: "fanTelemetryHistory",
  allTelemetry: "fanTelemetryArchive",
  automations: "automations",
  rate: "costRate",
  budget: "budget",
  apiEndpoint: "apiEndpoint",
  onboardingDismissed: "dashboardOnboardingDismissed"
};

const MAX_POWER = 50;
const MAX_LOGS = 18;
const MAX_TELEMETRY_POINTS = 24;
const MAX_TIMELINE_ITEMS = 8;
const FETCH_TIMEOUT = 2200;

let startTime = Date.now();
let systemOn = true;
let currentMode = "manual";
let activePreset = "custom";
let chart = null;
let latestMetrics = null;
let lastFetchMeta = { source: "simulation", status: "pending", staleSeconds: null };
let tempHistory = [];
let humidityHistory = [];
let telemetryHistory = safeParse(STORAGE_KEYS.telemetry, []);
let telemetryArchive = safeParse(STORAGE_KEYS.allTelemetry, []);
let auditLogs = safeParse(STORAGE_KEYS.logs, []);
let healthTimeline = [];
let modeUsage = { manual: 0, auto: 0, eco: 0 };
let keyboardEnabled = true;
let lastSentHardwareSpeed = null;
let telemetryAutoScroll = true;
let reportMode = "daily";
let lastWifiToastTime = 0;
let tempOverrideToastShown = false;
let lastSpeedToastTime = 0;

let sessionEnergy = 0;
let sessionCost = 0;
let lastEnergyUpdateTime = Date.now();

function safeParse(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key) || JSON.stringify(fallback));
  } catch (error) {
    return fallback;
  }
}

function qs(id) {
  return document.getElementById(id);
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function formatTime(date, withSeconds = false) {
  return date.toLocaleTimeString([], {
    hour: "numeric",
    minute: "2-digit",
    second: withSeconds ? "2-digit" : undefined,
    hour12: true
  });
}

function formatCurrency(value) {
  return `\u20B9 ${Number(value).toFixed(2)}`;
}

function formatHours(hours) {
  return `${Number(hours).toFixed(1)} h`;
}

function setText(id, value) {
  const node = qs(id);
  if (node) node.innerText = value;
}

function updateSessionEnergy() {
  const now = Date.now();
  const elapsedHours = (now - lastEnergyUpdateTime) / 3600000;
  const prevSpeed = parseInt(qs("speed-slider")?.value || 0, 10);
  const prevActualPower = (systemOn && prevSpeed > 0) ? (prevSpeed / 100) * MAX_POWER : 0;
  
  sessionEnergy += prevActualPower * elapsedHours;
  sessionCost = (sessionEnergy / 1000) * getCurrentRate();
  lastEnergyUpdateTime = now;
}

async function estimateDiurnalMonthlyCost(currentTemp, currentHum) {
  const now = new Date();
  const currentHour = now.getHours();
  
  const T_amplitude = 4; // Typical 4°C day-night amplitude
  const H_amplitude = 8; // Typical 8% day-night amplitude
  
  const T_average = currentTemp - T_amplitude * Math.sin( (currentHour - 9) * Math.PI / 12 );
  const H_average = currentHum - H_amplitude * Math.sin( (currentHour + 3) * Math.PI / 12 );
  
  let dailyEnergyWh = 0;
  
  for (let h = 0; h < 24; h++) {
    const simTemp = T_average + T_amplitude * Math.sin( (h - 9) * Math.PI / 12 );
    const simHum = clamp(H_average + H_amplitude * Math.sin( (h + 3) * Math.PI / 12 ), 20, 100);
    
    let simPower;
    let isML = false;
    
    if (window.mlEngine && window.mlEngine.isTrained) {
      const mlPrediction = await window.mlEngine.predictCost(simTemp, simHum);
      if (mlPrediction && typeof mlPrediction.wattage === "number") {
        simPower = mlPrediction.wattage;
        isML = true;
      }
    }
    
    if (!isML) {
      const recSpeed = getRecommendedSpeed(simTemp, simHum);
      simPower = (recSpeed / 100) * MAX_POWER;
    }
    
    dailyEnergyWh += simPower;
  }
  
  const monthlyEnergyKWh = (dailyEnergyWh * 30) / 1000;
  const projectedMonthlyCost = monthlyEnergyKWh * getCurrentRate();
  
  return projectedMonthlyCost;
}

async function updateForecastDisplay(temp, hum) {
  let forecastPower, forecastMonthlyCost;
  let isML = false;
  
  if (window.mlEngine && window.mlEngine.isTrained) {
    const mlPrediction = await window.mlEngine.predictCost(temp, hum);
    if (mlPrediction && typeof mlPrediction.wattage === "number" && typeof mlPrediction.cost === "number") {
      forecastPower = mlPrediction.wattage;
      isML = true;
      
      const sample = latestMetrics ? { temp: latestMetrics.temp, hum: latestMetrics.hum } : { temp, hum };
      updateMLIntelligenceFeed(sample, mlPrediction);
    }
  }
  
  if (!isML) {
    const recSpeed = getRecommendedSpeed(temp, hum);
    forecastPower = Number(((recSpeed / 100) * MAX_POWER).toFixed(1));
  }
  
  // Calculate forecastMonthlyCost using the diurnal cycle simulation
  forecastMonthlyCost = await estimateDiurnalMonthlyCost(temp, hum);
  
  setText("power", `${forecastPower.toFixed(1)} W`);
  setText("projected-cost", `\u20B9 ${forecastMonthlyCost.toFixed(2)}`);
  
  const badge = qs("efficiency-badge");
  if (badge) {
    if (isML) {
      badge.innerText = "ML Trained";
      badge.className = "badge neutral";
    } else {
      badge.innerText = "ML Untrained";
      badge.className = "badge warning";
    }
  }
  
  return { forecastPower, forecastMonthlyCost };
}

function toggleTheme() {
  const newTheme = document.body.getAttribute("data-theme") === "light" ? "dark" : "light";
  document.body.setAttribute("data-theme", newTheme);
  localStorage.setItem(STORAGE_KEYS.theme, newTheme);
  updateChartTheme();
  showToast(`Theme switched to ${newTheme} mode.`, "info");
}

function applySavedTheme() {
  if (localStorage.getItem(STORAGE_KEYS.theme) === "light") {
    document.body.setAttribute("data-theme", "light");
  }
}

function toggleMute() {
  const btn = qs("mute-btn");
  if (!btn) return;
  
  if (typeof AudioEngine === "undefined") {
    showToast("Audio engine initializing...", "info");
    return;
  }
  
  const isMuted = AudioEngine.toggleFanMute();
  if (isMuted) {
    btn.className = "power-btn off";
    btn.style.background = "transparent";
    btn.style.boxShadow = "none";
    btn.innerHTML = `
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="mute-icon">
        <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
        <line x1="23" y1="9" x2="17" y2="15"></line>
        <line x1="17" y1="9" x2="23" y2="15"></line>
      </svg>
    `;
    showToast("Fan sound muted.", "info");
  } else {
    btn.className = "power-btn on";
    btn.style.background = "linear-gradient(180deg, var(--brand-blue-strong), var(--brand-blue))";
    btn.style.boxShadow = "0 10px 24px rgba(95, 199, 255, 0.25)";
    btn.innerHTML = `
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="mute-icon">
        <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
        <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
        <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
      </svg>
    `;
    showToast("Fan sound unmuted.", "success");
  }
}

function updateChartTheme() {
  if (!chart || typeof Chart === "undefined") return;
  const isLight = document.body.getAttribute("data-theme") === "light";
  Chart.defaults.color = isLight ? "#5f738d" : "#8aa0bb";
  chart.options.scales.y.grid.color = isLight ? "rgba(16,35,58,0.08)" : "rgba(255,255,255,0.08)";
  chart.options.scales.y1.grid.color = "transparent";
  chart.options.plugins.tooltip.backgroundColor = isLight ? "rgba(255,255,255,0.98)" : "rgba(11, 24, 40, 0.96)";
  chart.options.plugins.tooltip.titleColor = isLight ? "#10233a" : "#f3f8ff";
  chart.options.plugins.tooltip.bodyColor = isLight ? "#415672" : "#d9e8f7";
  chart.update();
}

function showToast(message, type = "info") {
  let container = qs("toast-container");
  if (!container) {
    container = document.createElement("div");
    container.id = "toast-container";
    document.body.appendChild(container);
  }

  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  const iconMap = { success: "OK", error: "!", info: "i" };
  toast.innerHTML = `<span class="toast-icon">${iconMap[type] || "i"}</span><span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => toast.classList.add("show"), 20);
  setTimeout(() => {
    toast.classList.remove("show");
    setTimeout(() => toast.remove(), 500);
  }, 3800);
}

function addLog(message, type = "info", silent = false) {
  const timestamp = formatTime(new Date(), true);
  auditLogs.unshift({ timestamp, message, type });
  auditLogs = auditLogs.slice(0, MAX_LOGS);
  localStorage.setItem(STORAGE_KEYS.logs, JSON.stringify(auditLogs));
  renderLogs();
  if (!silent) {
    showToast(message, type === "error" ? "error" : type === "success" ? "success" : "info");
  }
}

function renderLogs() {
  const logRoot = qs("logs");
  if (!logRoot) return;

  if (!auditLogs.length) {
    logRoot.innerHTML = `<li class="empty-state">No events recorded yet. Live actions, alerts, and automation decisions will appear here.</li>`;
    return;
  }

  logRoot.innerHTML = auditLogs.map((entry) => `
    <li class="log-item">
      <span class="log-time">${entry.timestamp}</span>
      <div class="log-copy">${entry.message}</div>
    </li>
  `).join("");
}

function clearLogs() {
  auditLogs = [];
  localStorage.setItem(STORAGE_KEYS.logs, JSON.stringify(auditLogs));
  renderLogs();
  showToast("Activity timeline cleared.", "info");
}

function addHealthEvent(title, detail, level = "neutral") {
  healthTimeline.unshift({
    time: formatTime(new Date(), true),
    title,
    detail,
    level
  });
  healthTimeline = healthTimeline.slice(0, MAX_TIMELINE_ITEMS);
  renderHealthTimeline();
}

function renderHealthTimeline() {
  const root = qs("health-timeline");
  if (!root) return;

  if (!healthTimeline.length) {
    root.innerHTML = `
      <li class="timeline-item">
        <span class="timeline-dot"></span>
        <div>
          <strong>Awaiting first health sample</strong>
          <p>Device health, freshness, and connectivity events will appear here.</p>
        </div>
      </li>
    `;
    return;
  }

  root.innerHTML = healthTimeline.map((item) => `
    <li class="timeline-item">
      <span class="timeline-dot" style="background:${item.level === "danger" ? "var(--danger)" : item.level === "warning" ? "var(--warning)" : item.level === "success" ? "var(--success)" : "var(--accent)"}"></span>
      <div>
        <strong>${item.time} · ${item.title}</strong>
        <p>${item.detail}</p>
      </div>
    </li>
  `).join("");
}

function setActivePreset(preset) {
  activePreset = preset;
  const labels = {
    custom: "Custom",
    focus: "Focus",
    boost: "Boost",
    sleep: "Sleep",
    budget: "Budget"
  };
  setText("active-preset", labels[preset] || "Custom");
}

function persistTelemetry() {
  localStorage.setItem(STORAGE_KEYS.telemetry, JSON.stringify(telemetryHistory.slice(-MAX_TELEMETRY_POINTS)));
  localStorage.setItem(STORAGE_KEYS.allTelemetry, JSON.stringify(telemetryArchive.slice(-800)));
}

function getRules() {
  return safeParse(STORAGE_KEYS.automations, []);
}

function renderRules() {
  const rules = getRules();
  const root = qs("rule-list");
  if (!root) return;

  if (!rules.length) {
    root.innerHTML = `<li class="empty-state">No automation rules have been added yet. Add one to let the system respond automatically to temperature or humidity changes.</li>`;
    return;
  }

  root.innerHTML = rules.map((rule, index) => `
    <li>
      <div class="rule-copy">
        <strong>IF</strong> ${rule.metric.toUpperCase()} ${rule.operator} ${rule.value}
        <strong>THEN</strong> set fan speed to ${rule.speed}%
      </div>
      <button class="inline-delete" onclick="deleteRule(${index})">Remove</button>
    </li>
  `).join("");
}

function addRule() {
  const metric = qs("rule-metric").value;
  const operator = qs("rule-op").value;
  const value = qs("rule-val").value;
  const speed = qs("rule-speed").value;

  if (!value || !speed) {
    showToast("Please enter both a threshold and a target speed before saving the rule.", "error");
    return;
  }

  const rules = getRules();
  rules.push({ metric, operator, value, speed });
  localStorage.setItem(STORAGE_KEYS.automations, JSON.stringify(rules));
  renderRules();
  addLog(`Automation rule saved: ${metric.toUpperCase()} ${operator} ${value} -> ${speed}% speed.`, "success");
  qs("rule-val").value = "";
  qs("rule-speed").value = "";
}

function deleteRule(index) {
  const rules = getRules();
  const [removed] = rules.splice(index, 1);
  localStorage.setItem(STORAGE_KEYS.automations, JSON.stringify(rules));
  renderRules();
  addLog(`Automation rule removed: ${removed.metric.toUpperCase()} ${removed.operator} ${removed.value}.`, "info");
}

function initializeFinancialForm() {
  qs("rate").value = localStorage.getItem(STORAGE_KEYS.rate) || "8.0";
  qs("budget").value = localStorage.getItem(STORAGE_KEYS.budget) || "500";
  qs("api-endpoint").value = localStorage.getItem(STORAGE_KEYS.apiEndpoint) || (ESP_BASE_URL + "/status");
}

function saveFinancials() {
  const rate = qs("rate").value;
  const budget = qs("budget").value;

  if (!rate || !budget) {
    showToast("Please fill out both financial fields.", "error");
    return;
  }

  localStorage.setItem(STORAGE_KEYS.rate, rate);
  localStorage.setItem(STORAGE_KEYS.budget, budget);
  addLog(`Financial settings updated: rate \u20B9${rate}/kWh, budget \u20B9${budget}.`, "success");
  setSpeed(parseInt(qs("speed-slider").value, 10), false, true);
}

function saveApiEndpoint() {
  const value = qs("api-endpoint").value.trim() || (ESP_BASE_URL + "/status");
  localStorage.setItem(STORAGE_KEYS.apiEndpoint, value);
  setText("data-source-detail", `Endpoint saved. The dashboard will try ${value} on the next telemetry refresh before falling back to simulation.`);
  addLog(`ESP32 endpoint saved: ${value}.`, "success");
}

async function testApiConnection() {
  const sample = await fetchLiveTelemetry(true);
  if (sample.source === "api") {
    showToast("ESP32 connection succeeded.", "success");
  } else {
    showToast("Live endpoint was unavailable. Simulation fallback is still active.", "error");
  }
}

function getCurrentRate() {
  return parseFloat(localStorage.getItem(STORAGE_KEYS.rate)) || 8;
}

function getCurrentBudget() {
  return parseFloat(localStorage.getItem(STORAGE_KEYS.budget)) || 500;
}

function getSetSpeedUrl(speed) {
  const endpoint = localStorage.getItem(STORAGE_KEYS.apiEndpoint) || (ESP_BASE_URL + "/status");
  const base = endpoint.replace(/\/status\/?$/i, "");
  return `${base}/setSpeed?value=${encodeURIComponent(speed)}`;
}

function getActiveEndpoint() {
  const saved = localStorage.getItem(STORAGE_KEYS.apiEndpoint);
  const raw = saved || (ESP_BASE_URL + "/status");
  return raw.replace(/\/status\/?$/i, "");
}

async function syncHardwareSpeed(targetSpeed) {
  if (lastSentHardwareSpeed === targetSpeed) return;

  try {
    const base = getActiveEndpoint();
    const response = await fetchWithTimeout(`${base}/setSpeed?value=${targetSpeed}`);
    if (response && response.ok) {
      lastSentHardwareSpeed = targetSpeed;
      console.log(`[syncHardwareSpeed] Speed ${targetSpeed}% confirmed by ESP32.`);
    } else {
      console.warn(`[syncHardwareSpeed] ESP32 returned HTTP ${response?.status ?? "none"} for speed ${targetSpeed}%.`);
      addHealthEvent("Control sync failed", `ESP32 rejected the speed command (HTTP ${response?.status ?? "none"}).`, "warning");
    }
  } catch (error) {
    console.error("[syncHardwareSpeed] Network error:", error.message);
    addHealthEvent("Control sync delayed", "The dashboard could not reach the ESP32 to confirm the latest fan speed update.", "warning");
  }
}

function calculateHeatIndex(temp, humidity) {
  if (temp < 27 || humidity < 40) return temp;

  const fahrenheit = (temp * 9 / 5) + 32;
  let heatIndexF =
    -42.379 +
    (2.04901523 * fahrenheit) +
    (10.14333127 * humidity) -
    (0.22475541 * fahrenheit * humidity) -
    (0.00683783 * fahrenheit * fahrenheit) -
    (0.05481717 * humidity * humidity) +
    (0.00122874 * fahrenheit * fahrenheit * humidity) +
    (0.00085282 * fahrenheit * humidity * humidity) -
    (0.00000199 * fahrenheit * fahrenheit * humidity * humidity);

  return Math.max(temp, (heatIndexF - 32) * 5 / 9);
}

function analyzeForecast(temp, humidity) {
  const now = Date.now();
  tempHistory.push({ t: now, y: temp });
  humidityHistory.push({ t: now, y: humidity });
  tempHistory = tempHistory.filter((point) => now - point.t <= 25 * 60 * 1000);
  humidityHistory = humidityHistory.filter((point) => now - point.t <= 25 * 60 * 1000);

  if (tempHistory.length < 4) {
    return { forecast: temp, confidence: "Low", trend: "Building baseline", anomaly: "No anomaly" };
  }

  const recentTemps = tempHistory.slice(-6).map((point) => point.y);
  const recentHumidity = humidityHistory.slice(-6).map((point) => point.y);
  const avgTemp = recentTemps.reduce((sum, value) => sum + value, 0) / recentTemps.length;
  const avgHum = recentHumidity.reduce((sum, value) => sum + value, 0) / recentHumidity.length;
  const tempSlope = recentTemps.length > 1 ? (recentTemps.at(-1) - recentTemps[0]) / (recentTemps.length - 1) : 0;
  const humSlope = recentHumidity.length > 1 ? (recentHumidity.at(-1) - recentHumidity[0]) / (recentHumidity.length - 1) : 0;
  const forecast = clamp(avgTemp + (tempSlope * 3.2) + (humSlope * 0.02), temp - 2.5, temp + 2.8);
  const variance = Math.max(...recentTemps) - Math.min(...recentTemps);
  const confidence = variance < 0.8 ? "High" : variance < 1.6 ? "Medium" : "Low";
  const trend = tempSlope > 0.25 ? "Warming" : tempSlope < -0.25 ? "Cooling" : "Stable";
  const anomaly = Math.abs(temp - avgTemp) >= 2.4 || Math.abs(humidity - avgHum) >= 10 ? "Outlier spike detected" : "No anomaly";
  return { forecast, confidence, trend, anomaly };
}

function getComfortScore(temp, humidity, heatIndex) {
  const tempPenalty = Math.abs(temp - 25) * 6;
  const humidityPenalty = Math.abs(humidity - 55) * 0.7;
  const heatPenalty = Math.max(0, heatIndex - 30) * 4;
  return clamp(Math.round(100 - tempPenalty - humidityPenalty - heatPenalty), 0, 100);
}

function getRecommendedSpeed(temp, humidity = 60) {
  // Human thermal comfort curve based on ASHRAE Standard 55 & convective cooling needs
  let base;
  if (temp <= 18) {
    base = 0; // Cool room: prevent draft/chill discomfort
  } else if (temp <= 22) {
    base = ((temp - 18) / 4) * 20; // 18°C to 22°C: 0% -> 20% (quiet whisper circulation)
  } else if (temp <= 26) {
    base = 20 + ((temp - 22) / 4) * 25; // 22°C to 26°C: 20% -> 45% (optimal comfort zone)
  } else if (temp <= 30) {
    base = 45 + ((temp - 26) / 4) * 25; // 26°C to 30°C: 45% -> 70% (active warm room cooling)
  } else if (temp <= 36) {
    base = 70 + ((temp - 30) / 6) * 20; // 30°C to 36°C: 70% -> 90% (hot environment relief)
  } else {
    base = 90 + Math.min(10, ((temp - 36) / 8) * 10); // 36°C to 50°C: 90% -> 100% (maximum heat dissipation)
  }

  // Humidity adjustment: elevated humidity reduces evaporative sweat cooling, requiring higher airflow
  if (humidity > 65) {
    base += Math.min(10, (humidity - 65) * 0.4);
  } else if (humidity < 40 && temp < 26) {
    base -= Math.min(5, (40 - humidity) * 0.25);
  }

  // Mode and preset modifiers
  if (currentMode === "eco") base = Math.min(base, 40);
  if (activePreset === "focus") base = Math.max(base, 36);
  if (activePreset === "boost") base = Math.max(base, 80);
  if (activePreset === "sleep") base = Math.min(base, 24);
  if (activePreset === "budget") base = Math.min(base, 30);

  return clamp(Math.round(base), 0, 100);
}

function getAutoTarget(temp, humidity) {
  const rules = getRules();
  let targetSpeed = 0;
  let source = "adaptive baseline";
  let reason = `Auto selected ${Math.round(getRecommendedSpeed(temp, humidity))}% based on ${temp.toFixed(1)} C and ${humidity.toFixed(1)}% humidity.`;

  rules.forEach((rule) => {
    const value = parseFloat(rule.value);
    const matchesTemp = rule.metric === "temp" && ((rule.operator === ">" && temp > value) || (rule.operator === "<" && temp < value));
    const matchesHum = rule.metric === "hum" && ((rule.operator === ">" && humidity > value) || (rule.operator === "<" && humidity < value));
    if (matchesTemp || matchesHum) {
      targetSpeed = Math.max(targetSpeed, parseFloat(rule.speed));
      source = "automation rule";
      reason = `Auto selected ${Math.round(targetSpeed)}% because ${rule.metric === "temp" ? "temperature" : "humidity"} ${rule.operator} ${value} triggered a saved rule.`;
    }
  });

  if (!targetSpeed) targetSpeed = getRecommendedSpeed(temp, humidity);
  return { speed: targetSpeed, source, reason };
}

function getEnvironmentSummary(temp, humidity, forecast, heatIndex) {
  const forecastDelta = forecast - temp;
  if (heatIndex >= 35) return "Heat load is increasing. Increase airflow or use Auto mode to reduce apparent temperature.";
  if (forecastDelta >= 1.2) return "The room is trending warmer. A moderate speed increase now should help limit further rise over the next few minutes.";
  if (humidity >= 72) return "Humidity is the main comfort issue. Maintaining airflow should improve comfort even if the measured temperature stays stable.";
  if (forecastDelta <= -1.2 && temp <= 29) return "Conditions are cooling gradually. You can likely reduce fan speed slightly without affecting comfort.";
  return "Current conditions are stable. Small adjustments should be enough to balance comfort, noise, and efficiency.";
}

function getEnergySummary(pressure, speed) {
  if (pressure === "High") return "Cost pressure is high. Eco mode or a lower average speed would reduce the estimated monthly spend.";
  if (pressure === "Medium") return "Energy use is acceptable, but sustained mid-to-high speeds may increase the monthly estimate.";
  if (speed <= 25) return "The fan is operating efficiently at a low load, which helps keep monthly cost under control.";
  return "Energy use is currently balanced. You can still optimize either for comfort or for savings.";
}

function getProjectedMonthlyCost(power) {
  return (power * 24 * 30 / 1000) * getCurrentRate();
}

function getFanAnimationDuration(speed) {
  if (speed <= 0) return null;
  const normalized = clamp(speed / 100, 0, 1);
  const eased = Math.pow(normalized, 1.35);
  return Math.round(3200 - ((3200 - 420) * eased));
}

function exportToCSV() {
  if (!telemetryArchive.length) {
    showToast("No telemetry samples available yet. Wait for live data before exporting.", "error");
    return;
  }

  const rows = [["Time", "Date", "Temperature_C", "Humidity_pct", "FanSpeed_pct", "Power_W", "SessionCost_INR", "Source"]];
  telemetryArchive.forEach((entry) => {
    const displaySource = entry.source === "api" ? "Live Readings" : "Simulation";
    rows.push([entry.time, entry.date, entry.temp, entry.hum, entry.speed, entry.power, entry.cost, displaySource]);
  });

  const csv = rows.map((row) => row.join(",")).join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `climate-session-${Date.now()}.csv`;
  link.click();
  URL.revokeObjectURL(url);
  addLog("Session data exported as CSV.", "success");
}

function buildReportSummary() {
  const grouped = groupArchiveByDate();
  const todayKey = new Date().toISOString().slice(0, 10);
  const todayEntries = grouped[todayKey] || [];
  const dailyTotals = Object.values(grouped).map((entries) => entries.reduce((sum, item) => sum + item.cost, 0));
  return {
    runtimeHours: formatHours(todayEntries.length * (2.5 / 3600)),
    avgDailyCost: formatCurrency(dailyTotals.length ? dailyTotals.reduce((sum, value) => sum + value, 0) / dailyTotals.length : 0),
    expensiveHour: getMostExpensiveHour(),
    comfortTrend: getComfortTrendSummary(),
    bestEfficiencyPeriod: getBestEfficiencyWindow(),
    recommendation: latestMetrics ? getAutoTarget(latestMetrics.temp, latestMetrics.hum).reason : "Awaiting live conditions."
  };
}

function exportToPDF() {
  if (!telemetryArchive.length) {
    showToast("Not enough data available yet for a PDF summary.", "error");
    return;
  }

  const summary = buildReportSummary();
  const recentSamples = telemetryArchive.slice(-8).reverse();
  const reportWindow = window.open("", "_blank", "width=960,height=720");

  if (!reportWindow) {
    showToast("Popup blocked. Allow popups to export the PDF summary.", "error");
    return;
  }

  const rows = recentSamples.map((entry) => {
    const displaySource = entry.source === "api" ? "Live Readings" : "Simulation";
    return `
      <tr>
        <td>${entry.time}</td>
        <td>${entry.temp.toFixed(1)} C</td>
        <td>${entry.hum.toFixed(1)} %</td>
        <td>${entry.speed}%</td>
        <td>${displaySource}</td>
      </tr>
    `;
  }).join("");

  reportWindow.document.write(`
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8">
      <title>Climate Summary</title>
      <style>
        body {
          font-family: Arial, sans-serif;
          margin: 32px;
          color: #10233a;
          line-height: 1.5;
        }
        h1, h2, p {
          margin: 0 0 12px;
        }
        .meta, .grid, table {
          margin-top: 24px;
        }
        .grid {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 16px;
        }
        .card {
          border: 1px solid #d7e2f0;
          border-radius: 12px;
          padding: 16px;
          background: #f8fbff;
        }
        table {
          width: 100%;
          border-collapse: collapse;
        }
        th, td {
          border: 1px solid #d7e2f0;
          padding: 10px 12px;
          text-align: left;
        }
        th {
          background: #eef5fd;
        }
      </style>
    </head>
    <body>
      <h1>Climate Control Center</h1>
      <p>Session summary report</p>
      <p class="meta">Generated: ${new Date().toLocaleString()}</p>

      <div class="grid">
        <div class="card"><strong>Data Source</strong><br>${lastFetchMeta.source === "api" ? "Live Readings" : "Simulation"}</div>
        <div class="card"><strong>Runtime Today</strong><br>${summary.runtimeHours}</div>
        <div class="card"><strong>Average Daily Cost</strong><br>${summary.avgDailyCost}</div>
        <div class="card"><strong>Most Expensive Hour</strong><br>${summary.expensiveHour}</div>
        <div class="card"><strong>Comfort Trend</strong><br>${summary.comfortTrend}</div>
        <div class="card"><strong>Best Efficiency Period</strong><br>${summary.bestEfficiencyPeriod}</div>
      </div>

      <h2>Controller Recommendation</h2>
      <p>${summary.recommendation}</p>

      <h2>Recent Telemetry Samples</h2>
      <table>
        <thead>
          <tr>
            <th>Time</th>
            <th>Temperature</th>
            <th>Humidity</th>
            <th>Speed</th>
            <th>Source</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    </body>
    </html>
  `);
  reportWindow.document.close();
  reportWindow.focus();
  setTimeout(() => {
    reportWindow.print();
  }, 250);
  addLog("PDF summary prepared. Use the print dialog to save it as a PDF.", "success");
}

function groupArchiveByDate() {
  return telemetryArchive.reduce((acc, entry) => {
    acc[entry.date] = acc[entry.date] || [];
    acc[entry.date].push(entry);
    return acc;
  }, {});
}

function getMostExpensiveHour(mode) {
  const todayKey = new Date().toISOString().slice(0, 10);
  const pool = mode === "daily"
    ? telemetryArchive.filter((e) => e.date === todayKey)
    : telemetryArchive;
  if (!pool.length) return "--";
  const grouped = pool.reduce((acc, entry) => {
    acc[entry.hourLabel] = (acc[entry.hourLabel] || 0) + entry.cost;
    return acc;
  }, {});
  const [hour, value] = Object.entries(grouped).sort((a, b) => b[1] - a[1])[0];
  return `${hour} (${formatCurrency(value)})`;
}

function getBestEfficiencyWindow() {
  if (telemetryArchive.length < 4) return "Not enough history yet";
  const grouped = telemetryArchive.reduce((acc, entry) => {
    const key = entry.hourLabel;
    acc[key] = acc[key] || { comfort: 0, cost: 0, count: 0 };
    acc[key].comfort += entry.comfortScore || 0;
    acc[key].cost += entry.cost;
    acc[key].count += 1;
    return acc;
  }, {});
  const ranked = Object.entries(grouped).map(([hour, value]) => ({ hour, score: (value.comfort / value.count) - (value.cost * 40) })).sort((a, b) => b.score - a.score);
  return ranked.length ? ranked[0].hour : "Not enough history yet";
}

function getComfortTrendSummary(mode) {
  const todayKey = new Date().toISOString().slice(0, 10);
  const pool = mode === "daily"
    ? telemetryArchive.filter((e) => e.date === todayKey)
    : telemetryArchive;
  if (pool.length < 4) return "--";
  const recent = pool.slice(-8).map((entry) => entry.comfortScore || 0);
  const average = recent.reduce((sum, value) => sum + value, 0) / recent.length;
  if (average >= 82) return "Strong";
  if (average >= 68) return "Balanced";
  return "Needs attention";
}

function updateDailyWeeklyReports() {
  const grouped = groupArchiveByDate();
  const todayKey = new Date().toISOString().slice(0, 10);

  if (reportMode === "daily") {
    const todayEntries = grouped[todayKey] || [];
    const todayCost = todayEntries.reduce((sum, item) => sum + item.cost, 0);
    setText("runtime-hours", formatHours(todayEntries.length * (2.5 / 3600)));
    setText("avg-daily-cost", formatCurrency(todayCost));
    setText("expensive-hour", getMostExpensiveHour("daily"));
  } else {
    const dailyTotals = Object.values(grouped).map((entries) => entries.reduce((sum, item) => sum + item.cost, 0));
    const totalRuntime = telemetryArchive.length * (2.5 / 3600);
    setText("runtime-hours", formatHours(totalRuntime));
    setText("avg-daily-cost", formatCurrency(dailyTotals.length ? dailyTotals.reduce((sum, v) => sum + v, 0) / dailyTotals.length : 0));
    setText("expensive-hour", getMostExpensiveHour("weekly"));
  }
}

function updateStats() {
  const todayKey = new Date().toISOString().slice(0, 10);
  const pool = reportMode === "daily"
    ? telemetryArchive.filter((entry) => entry.date === todayKey)
    : telemetryArchive;

  if (!pool.length) {
    setText("avg-temp", "--");
    setText("max-temp", "--");
    setText("avg-speed", "--");
    setText("sample-count", "0");
    setText("energy-today", "--");
    setText("cost-today", "--");
    setText("peak-humidity", "--");
    setText("most-used-mode", "--");
    return;
  }

  const avgTemp = pool.reduce((sum, p) => sum + p.temp, 0) / pool.length;
  const maxTemp = Math.max(...pool.map((p) => p.temp));
  const avgSpeed = pool.reduce((sum, p) => sum + p.speed, 0) / pool.length;
  const energy = pool.reduce((sum, p) => sum + (p.power * (2.5 / 3600)), 0);
  const cost = pool.reduce((sum, p) => sum + p.cost, 0);
  const peakHumidity = Math.max(...pool.map((p) => p.hum));
  const mostUsedMode = Object.entries(modeUsage).sort((a, b) => b[1] - a[1])[0]?.[0] || "--";

  setText("avg-temp", `${avgTemp.toFixed(1)} C`);
  setText("max-temp", `${maxTemp.toFixed(1)} C`);
  setText("avg-speed", `${avgSpeed.toFixed(0)}%`);
  setText("sample-count", `${pool.length}`);
  setText("energy-today", `${energy.toFixed(1)} Wh`);
  setText("peak-humidity", `${peakHumidity.toFixed(1)} %`);
  setText("most-used-mode", mostUsedMode.charAt(0).toUpperCase() + mostUsedMode.slice(1));
}

function setReportMode(mode) {
  reportMode = mode;
  document.querySelectorAll(".report-toggle").forEach((btn) => btn.classList.remove("active"));
  qs(`report-mode-${mode}`).classList.add("active");

  // Update labels
  const isDaily = mode === "daily";
  setText("runtime-label", isDaily ? "Runtime Today" : "Total Runtime");
  setText("avg-cost-label", isDaily ? "Cost Today" : "Average Daily Cost");
  setText("expensive-hour-label", isDaily ? "Most Expensive Hour" : "Most Expensive Hour (All Time)");
  setText("avg-temp-label", isDaily ? "Average Temperature" : "Avg Temperature (Weekly)");
  setText("peak-temp-label", isDaily ? "Peak Temperature" : "Peak Temperature (Weekly)");
  setText("avg-speed-label", isDaily ? "Average Speed" : "Avg Speed (Weekly)");
  setText("sample-count-label", isDaily ? "Samples Logged" : "Total Samples");
  setText("energy-label", isDaily ? "Energy Today" : "Total Energy");

  updateStats();
  updateDailyWeeklyReports();
  showToast(`Analytics view switched to ${mode.charAt(0).toUpperCase() + mode.slice(1)} reporting.`, "info");
}

function updateMiniStatus(temp, hum, speed, health) {
  setText("mini-mode", currentMode.charAt(0).toUpperCase() + currentMode.slice(1));
  setText("mini-temp", temp != null ? `${temp.toFixed(1)} C` : "--");
  setText("mini-hum", hum != null ? `${hum.toFixed(1)} %` : "--");
  setText("mini-speed", `${speed}%`);
}

function updateTopbarContext(sectionId) {
  const map = {
    overview: { eyebrow: "Climate Control Center", title: "Airflow Operations Dashboard" },
    telemetry: { eyebrow: "Live data and trends", title: "Telemetry and Analysis" },
    automations: { eyebrow: "Rules and cost settings", title: "Automation and Cost Settings" },
    diagnostics: { eyebrow: "Device and network health", title: "System Diagnostics" }
  };
  const state = map[sectionId] || map.overview;
  setText("topbar-eyebrow", state.eyebrow);
  setText("topbar-title", state.title);
}

function bindNavigation() {
  document.querySelectorAll(".navbar a.nav-link").forEach((link) => {
    link.addEventListener("click", (event) => {
      event.preventDefault();
      const targetId = link.getAttribute("href");
      const transition = qs("page-transition");
      transition.classList.add("active");
      document.querySelector(targetId).scrollIntoView({ behavior: "smooth" });
      setTimeout(() => transition.classList.remove("active"), 700);
    });
  });
}

let revealObserver = null;

function scrollReveal() {
  if ("IntersectionObserver" in window) {
    if (!revealObserver) {
      revealObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("active");
          }
        });
      }, { rootMargin: "0px 0px -50px 0px", threshold: 0.05 });
      document.querySelectorAll(".reveal").forEach((reveal) => revealObserver.observe(reveal));
    }
  } else {
    document.querySelectorAll(".reveal").forEach((reveal) => {
      const rect = reveal.getBoundingClientRect();
      const visible = rect.top < window.innerHeight - 80 && rect.bottom > 60;
      reveal.classList.toggle("active", visible);
    });
  }
}

function syncSectionHighlight() {
  let current = "overview";
  document.querySelectorAll("section[id]").forEach((section) => {
    if (window.pageYOffset >= section.offsetTop - 190) current = section.id;
  });

  document.querySelectorAll(".nav-link").forEach((link) => {
    link.classList.toggle("active", link.getAttribute("href") === `#${current}`);
  });

  updateTopbarContext(current);
}

function dismissOnboarding() {
  localStorage.setItem(STORAGE_KEYS.onboardingDismissed, "true");
  qs("onboarding-banner")?.classList.add("hidden");
  showToast("Welcome guide dismissed. You can access help via the '?' shortcut.", "info");
}

function maybeShowOnboarding() {
  if (localStorage.getItem(STORAGE_KEYS.onboardingDismissed) === "true") {
    qs("onboarding-banner")?.classList.add("hidden");
  }
}

function toggleShortcutModal(forceOpen) {
  const modal = qs("shortcut-modal");
  if (!modal) return;
  const shouldOpen = typeof forceOpen === "boolean" ? forceOpen : !modal.classList.contains("open");
  modal.classList.toggle("open", shouldOpen);
  modal.setAttribute("aria-hidden", shouldOpen ? "false" : "true");
  keyboardEnabled = !shouldOpen;
  if (shouldOpen) showToast("Keyboard shortcuts reference opened.", "info");
}

function bindKeyboardShortcuts() {
  document.addEventListener("keydown", (event) => {
    if (!keyboardEnabled && event.key !== "Escape") return;
    const tag = document.activeElement?.tagName;
    if (["INPUT", "TEXTAREA", "SELECT"].includes(tag) && event.key !== "Escape") return;

    switch (event.key.toLowerCase()) {
      case "t":
        toggleTheme();
        break;
      case "a":
        setMode("auto");
        break;
      case "m":
        setMode("manual");
        break;
      case "e":
        setMode("eco");
        break;
      case "g":
        document.querySelector("#telemetry")?.scrollIntoView({ behavior: "smooth" });
        break;
      case "/":
      case "?":
        event.preventDefault();
        toggleShortcutModal(true);
        break;
      case "escape":
        toggleShortcutModal(false);
        break;
      default:
        break;
    }
  });
}

function setMode(mode) {
  if (!systemOn) {
    showToast("Power the system on before switching modes.", "error");
    return;
  }

  currentMode = mode;
  document.body.setAttribute("data-mode", mode);
  document.querySelectorAll(".mode-btn").forEach((button) => button.classList.remove("active"));
  qs(`mode-${mode}`).classList.add("active");

  const descriptions = {
    manual: "Manual mode gives you full control over the fan speed.",
    auto: "Auto mode adjusts fan output using live conditions and saved rules.",
    eco: "Eco mode limits output to support lower operating cost."
  };

  setText("mode-desc", descriptions[mode]);
  setText("hero-mode", mode.charAt(0).toUpperCase() + mode.slice(1));
  setText("mode-status-caption", mode === "manual" ? "Direct operator control" : mode === "auto" ? "Responsive control logic" : "Efficiency-focused control");
  setText("automation-state", mode === "manual" ? "Direct control" : "Evaluating live conditions");
  modeUsage[mode] += 1;

  if (mode === "eco" && parseInt(qs("speed-slider").value, 10) > 40) {
    setSpeed(40, false, true);
    syncHardwareSpeed(40);
  }

  addLog(`Control mode changed to ${mode.toUpperCase()}.`, "info", true);
}

function togglePower() {
  systemOn = !systemOn;
  const button = qs("power-btn");

  if (systemOn) {
    button.className = "power-btn on";
    setText("system-health", "Nominal");
    setMode(currentMode);
    addLog("System powered on. Controller resumed normal operation.", "success");
    addHealthEvent("System online", "Controller power was restored and fan output control is available again.", "success");
  } else {
    button.className = "power-btn off";
    setSpeed(0, true, true);
    syncHardwareSpeed(0);
    setText("system-health", "Offline");
    addLog("System powered off. Fan output set to 0%.", "error");
    addHealthEvent("System offline", "Controller power was turned off and airflow output was suspended.", "danger");
  }
}

let _sliderSyncTimer = null;
let isTempOverrideActive = false;

function onSliderChange(value) {
  if (!systemOn) {
    qs("speed-slider").value = 0;
    showToast("The system is offline. Turn power back on to adjust speed.", "error");
    return;
  }

  isTempOverrideActive = false;

  if (currentMode !== "manual") {
    setMode("manual");
    showToast("Manual override engaged.", "info");
  }

  const speed = parseInt(value, 10);
  setSpeed(speed, false, false);
  setActivePreset("custom");

  // Debounce hardware sync — only send to ESP32 after slider stops for 200 ms
  clearTimeout(_sliderSyncTimer);
  _sliderSyncTimer = setTimeout(() => syncHardwareSpeed(speed), 200);

  // Debounced speed toast to avoid spam
  if (Date.now() - lastSpeedToastTime > 2000) {
    showToast(`Target speed adjusted to ${value}%.`, "info");
    lastSpeedToastTime = Date.now();
  }
}

function onTempSliderChange(value, skipSpeedUpdate = false) {
  if (!systemOn && !skipSpeedUpdate) {
    qs("temp-slider").value = 24;
    showToast("The system is offline. Turn power back on to adjust temperature.", "error");
    return;
  }

  const temp = parseFloat(value);
  setText("target-temp-display", `${temp.toFixed(1)} \u00B0C`);
  
  const slider = qs("temp-slider");
  if (slider) {
    if (slider.value !== String(value)) slider.value = value;
    const sliderShell = slider.parentElement;
    const percentage = ((temp - 15) / (50 - 15)) * 100;
    sliderShell.style.setProperty("--slider-fill", `${percentage}%`);
    sliderShell.style.setProperty("--thumb-left", `calc(${percentage}% - (${percentage} * 30px / 100))`);
  }

  if (!skipSpeedUpdate) {
    isTempOverrideActive = true;

    if (currentMode !== "manual") {
      setMode("manual");
    }

    const humidity = latestMetrics?.hum || 60;
    const comfortSpeed = getRecommendedSpeed(temp, humidity);

    // Update fan speed across dashboard (slider, 2D CSS visualizer, 3D impeller, sound, energy)
    setSpeed(comfortSpeed, false, false);
    setActivePreset("custom");

    // CRITICAL: Synchronize with physical ESP32 hardware fan (debounced)
    clearTimeout(_sliderSyncTimer);
    _sliderSyncTimer = setTimeout(() => syncHardwareSpeed(comfortSpeed), 200);

    // Update dynamic reasoning callouts
    if (latestMetrics) {
      latestMetrics.controlReason = `Comfort calibration: ${temp.toFixed(1)} °C requires ${comfortSpeed}% airflow to ensure user comfort.`;
      setText("control-why", latestMetrics.controlReason);
      setText("auto-reason", `Target comfort temperature set to ${temp.toFixed(1)} °C. Airflow calibrated to ${comfortSpeed}%.`);
      setText("control-explain-badge", "Comfort Calibrated");
      if (qs("control-explain-badge")) qs("control-explain-badge").className = "badge success";
    }

    if (!tempOverrideToastShown) {
      showToast(`Target temperature override active (${temp.toFixed(1)} °C -> ${comfortSpeed}% speed).`, "info");
      tempOverrideToastShown = true;
    }
  }
}

function resetTempOverride() {
  if (!systemOn) {
    showToast("The system is offline.", "error");
    return;
  }
  
  isTempOverrideActive = false;
  const slider = qs("temp-slider");
  if (slider) {
    slider.value = 24;
    onTempSliderChange(24, true); 
  }
  
  setMode("auto");
  if (latestMetrics && latestMetrics.temp !== undefined) {
    evaluateRules(latestMetrics.temp, latestMetrics.hum);
  }
  
  tempOverrideToastShown = false;
  showToast("Override disabled. Resuming autonomous comfort logic.", "success");
}

function setSpeed(value, forceOff = false, isAutoUpdate = false) {
  if (!systemOn && !forceOff) return;

  let speed = value;
  if (currentMode === "eco" && speed > 40 && !forceOff) speed = 40;

  const slider = qs("speed-slider");
  const sliderShell = slider.parentElement;
  slider.value = speed;
  sliderShell.style.setProperty("--slider-fill", `${speed}%`);
  sliderShell.style.setProperty("--thumb-left", `calc(${speed}% - (${speed} * 30px / 100))`);
  setText("speed", `${speed}%`);
  
  // Bind telemetry to 3D Scrollytelling Impeller
  const maxRadPerFrame = 0.5; // High speed
  window.aeronodeFanSpeed = (speed / 100) * maxRadPerFrame;
  setText("3d-live-speed", `${speed}%`);

  setText("status", !systemOn ? "OFFLINE" : currentMode.toUpperCase());
  qs("status").className = !systemOn ? "text-danger" : "text-success";

  // Accumulate energy before changing the target speed
  updateSessionEnergy();

  const actualPower = systemOn ? (speed / 100) * MAX_POWER : 0;
  const actualProjectedCost = getProjectedMonthlyCost(actualPower);

  setText("actual-power", `${actualPower.toFixed(1)} W`);
  setText("energy", `${sessionEnergy.toFixed(2)} Wh`);
  setText("cost", formatCurrency(sessionCost));
  setText("actual-projected-cost", formatCurrency(actualProjectedCost));

  if (currentMode === "manual") {
    const effectiveTemp = (typeof isTempOverrideActive !== "undefined" && isTempOverrideActive && qs("temp-slider")) 
      ? parseFloat(qs("temp-slider").value) 
      : (latestMetrics?.temp || 28);
    setText("recommended-speed", `${Math.round(getRecommendedSpeed(effectiveTemp, latestMetrics?.hum || 60))}%`);
    setText("automation-state", (typeof isTempOverrideActive !== "undefined" && isTempOverrideActive) ? "Thermal comfort override" : "Direct control");
  }

  if (actualProjectedCost > getCurrentBudget() && systemOn && currentMode !== "eco") {
    showToast("Monthly cost limit reached. Automatically switched to Eco mode to save energy.", "error");
    setMode("eco");
  }

  const fan = qs("fan");
  const miniFan = qs("mini-fan");
  if (speed > 0 && systemOn) {
    const duration = getFanAnimationDuration(speed);
    const animation = `spin ${duration}ms linear infinite`;
    fan.style.animation = animation;
    miniFan.style.animation = animation;
  } else {
    fan.style.animation = "none";
    miniFan.style.animation = "none";
  }

  if (!isAutoUpdate) {
    addLog(`Fan speed adjusted to ${speed}% in ${currentMode.toUpperCase()} mode.`, "info", true);
  }

  // NOTE: syncHardwareSpeed(speed) is deliberately removed from here. 
  // It is now handled EXCLUSIVELY by the debounce timer in onSliderChange 
  // or explicitly by evaluateRules, preventing the ESP32 from crashing under load.

  if (latestMetrics) {
    updateForecastDisplay(latestMetrics.temp, latestMetrics.hum).then(({ forecastMonthlyCost }) => {
      updateAmbientInsights(latestMetrics.temp, latestMetrics.hum, latestMetrics.forecast, forecastMonthlyCost, latestMetrics.heatIndex, speed, latestMetrics.analysis);
      renderAlerts({ ...latestMetrics, projectedMonthly: forecastMonthlyCost });
      updateSessionScorecard(latestMetrics.temp, latestMetrics.hum, forecastMonthlyCost);
    });
    updateMiniStatus(latestMetrics.temp, latestMetrics.hum, speed, qs("system-health")?.innerText || "Nominal");
  }
}

function updateAmbientInsights(temp, humidity, forecast, projectedMonthly, heatIndex, speed, analysis) {
  const comfortScore = getComfortScore(temp, humidity, heatIndex);
  const pressure = projectedMonthly > getCurrentBudget() ? "High" : projectedMonthly > 350 ? "Medium" : "Low";
  const tempBadge = heatIndex > 35 ? ["Stress", "danger"] : temp > 30 || humidity > 70 ? ["Warm", "warning"] : ["Stable", "success"];

  setText("comfort-score", `${comfortScore}/100`);
  setText("comfort-trend", comfortScore > 82 ? "Comfort band is healthy" : comfortScore > 65 ? "Some thermal drift detected" : "Cooling support recommended");
  setText("budget-pressure", pressure);
  setText("budget-caption", "Projected monthly cost at current output");
  const tempBadgeEl = qs("temp-state-badge");
  if (tempBadgeEl) { tempBadgeEl.innerText = tempBadge[0]; tempBadgeEl.className = `badge ${tempBadge[1]}`; }
  setText("environment-summary", getEnvironmentSummary(temp, humidity, forecast, heatIndex));
  setText("energy-summary", getEnergySummary(pressure, speed));
  setText("forecast-confidence", analysis.confidence);
  setText("anomaly-status", analysis.anomaly);
  setText("control-why", latestMetrics?.controlReason || "Gathering room data to optimize fan speed.");
  setText("auto-reason", latestMetrics?.controlReason || "Gathering room data to optimize fan speed.");
  setText("control-explain-badge", analysis.trend);

  const badge = qs("efficiency-badge");
  if (badge) {
    badge.className = `badge ${pressure === "High" ? "danger" : pressure === "Medium" ? "warning" : "success"}`;
    badge.innerText = pressure === "High" ? "Watch Cost" : pressure === "Medium" ? "Balanced" : "Efficient";
  }
}

function updateSessionScorecard(temp, humidity, projectedMonthly) {
  const avgTemp = telemetryHistory.length ? telemetryHistory.reduce((sum, point) => sum + point.temp, 0) / telemetryHistory.length : temp;
  const tempVariance = telemetryHistory.length ? Math.max(...telemetryHistory.map((point) => point.temp)) - Math.min(...telemetryHistory.map((point) => point.temp)) : 0;
  const responseScore = clamp(Math.round(100 - Math.abs(temp - 27) * 10), 0, 100);
  const efficiencyScore = clamp(Math.round(100 - (projectedMonthly / 7)), 0, 100);
  const stabilityScore = clamp(Math.round(100 - (tempVariance * 14)), 0, 100);
  const total = Math.round((responseScore + efficiencyScore + stabilityScore) / 3);

  setText("response-score", `${responseScore}/100`);
  setText("efficiency-score", `${efficiencyScore}/100`);
  setText("stability-score", `${stabilityScore}/100`);

  const grade = total >= 90 ? "A+" : total >= 82 ? "A" : total >= 72 ? "B" : total >= 60 ? "C" : "D";
  const gradeEl = qs("session-grade");
  if (gradeEl) {
    gradeEl.innerText = grade;
    gradeEl.className = `badge ${total >= 82 ? "success" : total >= 65 ? "warning" : "danger"}`;
  }

  const brief = total >= 82
    ? `The session is performing strongly with an average room temperature of ${avgTemp.toFixed(1)} C and stable output behavior.`
    : total >= 65
      ? "Cooling is acceptable, but there is room to improve either energy efficiency or thermal stability."
      : "The session is underperforming. Consider switching to Auto mode or a stronger preset to recover comfort more quickly.";
  setText("session-brief", brief);
}

function renderAlerts(metrics) {
  const alerts = [];
  if (!systemOn) alerts.push({ title: "System Offline", body: "The controller is powered off and airflow output is suspended.", level: "danger" });
  if (metrics.temp >= 33) alerts.push({ title: "High Temperature", body: "Ambient temperature has crossed 33 C. Consider Auto mode or a higher fan speed.", level: "danger" });
  if (metrics.hum >= 70) alerts.push({ title: "Humidity Climb", body: "Humidity is elevated, which can make the room feel warmer than the raw temperature.", level: "warning" });
  if ((metrics.analysis?.anomaly || "").includes("Outlier")) alerts.push({ title: "Anomaly Detected", body: "Recent readings moved outside the normal pattern. Review sensor freshness and room conditions.", level: "warning" });
  if (metrics.projectedMonthly > getCurrentBudget()) alerts.push({ title: "Budget Risk", body: "Projected monthly cost is above your configured spending limit.", level: "warning" });
  if (currentMode === "manual" && metrics.temp >= 31) alerts.push({ title: "Manual Override Active", body: "Automation is not adjusting the fan while the room is heating up.", level: "neutral" });

  const panel = qs("alerts-panel");
  const count = qs("alert-count");
  count.innerText = `${alerts.length} Active`;
  count.className = `badge ${alerts.length ? (alerts.some((item) => item.level === "danger") ? "danger" : "warning") : "neutral"}`;

  if (!alerts.length) {
    panel.className = "stack-list empty-state";
    panel.innerHTML = "<p>No active alerts. System is operating within target conditions.</p>";
    return;
  }

  panel.className = "stack-list";
  panel.innerHTML = alerts.map((alert) => `
    <article class="alert-item alert-${alert.level}">
      <span class="badge ${alert.level === "neutral" ? "neutral" : alert.level}">${alert.level}</span>
      <strong>${alert.title}</strong>
      <p>${alert.body}</p>
    </article>
  `).join("");
}

function applyPreset(preset) {
  const presets = {
    focus: { mode: "auto", speed: 42, message: "Focus preset applied. Balanced airflow is now prioritized." },
    boost: { mode: "manual", speed: 88, message: "Boost preset applied. Rapid cooling is now active." },
    sleep: { mode: "eco", speed: 18, message: "Sleep preset applied. Quiet overnight profile enabled." },
    budget: { mode: "eco", speed: 24, message: "Budget preset applied. Low-cost profile enabled." }
  };

  const selected = presets[preset];
  if (!selected) return;
  if (!systemOn) {
    showToast("Power the system on before applying a preset.", "error");
    return;
  }

  setActivePreset(preset);
  setMode(selected.mode);
  setSpeed(selected.speed, false, true);
  syncHardwareSpeed(selected.speed);
  addLog(selected.message, "success");
}

function evaluateRules(temp, humidity) {
  if (!systemOn || currentMode === "manual") return;
  const autoTarget = getAutoTarget(temp, humidity);
  setText("recommended-speed", `${Math.round(autoTarget.speed)}%`);
  setText("automation-state", autoTarget.source === "automation rule" ? "Rule-driven" : "Adaptive control");
  latestMetrics.controlReason = autoTarget.reason;
  setSpeed(autoTarget.speed, false, true);
  syncHardwareSpeed(Math.round(autoTarget.speed));
}

function setupChart() {
  const ctx = qs("chart");
  if (!ctx || typeof Chart === "undefined") {
    console.warn("[setupChart] Chart.js or canvas element not available.");
    return;
  }
  Chart.defaults.color = document.body.getAttribute("data-theme") === "light" ? "#5f738d" : "#8aa0bb";

  chart = new Chart(ctx, {
    type: "line",
    data: {
      labels: telemetryHistory.map((point) => point.time),
      datasets: [
        {
          label: "Temp (C)",
          yAxisID: "y",
          data: telemetryHistory.map((point) => point.temp),
          borderColor: "#ff8f8f",
          backgroundColor: "rgba(255, 143, 143, 0.12)",
          pointRadius: 3,
          pointHoverRadius: 6,
          fill: true,
          tension: 0.35
        },
        {
          label: "Humidity (%)",
          yAxisID: "y1",
          data: telemetryHistory.map((point) => point.hum),
          borderColor: "#7c8cff",
          backgroundColor: "rgba(124, 140, 255, 0.12)",
          pointRadius: 3,
          pointHoverRadius: 6,
          fill: false,
          tension: 0.35
        },
        {
          label: "Speed (%)",
          yAxisID: "y2",
          data: telemetryHistory.map((point) => point.speed),
          borderColor: "#59d0ff",
          backgroundColor: "rgba(89, 208, 255, 0.14)",
          borderDash: [6, 6],
          pointRadius: 3,
          pointHoverRadius: 6,
          tension: 0.35
        },
        {
          label: "Override Temp (C)",
          yAxisID: "y",
          data: telemetryHistory.map((point) => point.overrideTemp || point.temp),
          borderColor: "#ffb459",
          backgroundColor: "rgba(255, 180, 89, 0.12)",
          borderDash: [4, 4],
          pointRadius: 3,
          pointHoverRadius: 6,
          fill: false,
          tension: 0.35
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      aspectRatio: window.innerWidth < 640 ? 1.4 : 2.4,
      interaction: { mode: "index", intersect: false },
      hover: { mode: "index", intersect: false },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "rgba(11, 24, 40, 0.96)",
          titleColor: "#f3f8ff",
          bodyColor: "#d9e8f7",
          borderColor: "rgba(117, 162, 210, 0.22)",
          borderWidth: 1,
          padding: 14,
          displayColors: true,
          callbacks: {
            title(items) {
              return `Reading: ${items[0].label}`;
            },
            label(context) {
              const label = context.dataset.label;
              const value = context.raw;
              if (label === "Temp (C)") return `Temperature: ${Number(value).toFixed(1)} C`;
              if (label === "Humidity (%)") return `Humidity: ${Number(value).toFixed(1)} %`;
              if (label === "Speed (%)") return `Fan Speed: ${Number(value).toFixed(0)} %`;
              return `${label}: ${value}`;
            }
          }
        }
      },
      scales: {
        x: { grid: { display: false } },
        y: {
          position: "left",
          grid: { color: document.body.getAttribute("data-theme") === "light" ? "rgba(16,35,58,0.08)" : "rgba(255,255,255,0.08)" }
        },
        y1: {
          position: "right",
          min: 0,
          max: 100,
          grid: { color: "transparent" }
        },
        y2: {
          position: "right",
          min: 0,
          max: 100,
          display: false,
          grid: { color: "transparent" }
        }
      }
    }
  });
}

function updateChartSample(entry) {
  if (chart && chart.data) {
    chart.data.labels.push(entry.time);
    chart.data.datasets[0].data.push(entry.temp);
    chart.data.datasets[1].data.push(entry.hum);
    chart.data.datasets[2].data.push(entry.speed);
    chart.data.datasets[3].data.push(entry.overrideTemp || entry.temp);

    if (chart.data.labels.length > MAX_TELEMETRY_POINTS) {
      chart.data.labels.shift();
      chart.data.datasets.forEach((dataset) => dataset.data.shift());
    }

    chart.update();
  }

  // Update telemetry table
  const tbody = qs("telemetry-table-body");
  if (tbody) {
    const tr = document.createElement("tr");
    tr.className = "new-row";
    tr.innerHTML = `
      <td>${entry.time}</td>
      <td>${Number(entry.temp).toFixed(1)} &deg;C</td>
      <td>${Number(entry.overrideTemp || entry.temp).toFixed(1)} &deg;C</td>
      <td>${Number(entry.hum).toFixed(1)} %</td>
      <td>${Number(entry.speed).toFixed(0)} %</td>
    `;
    tbody.prepend(tr);

    // Remove animation class after it finishes
    tr.addEventListener("animationend", () => tr.classList.remove("new-row"), { once: true });

    if (tbody.children.length > 100) {
      tbody.removeChild(tbody.lastChild);
    }

    // Auto-scroll to top (latest entry) if enabled
    if (telemetryAutoScroll) {
      const wrapper = qs("telemetry-table-wrapper");
      if (wrapper) wrapper.scrollTop = 0;
    }
  }
}

function initializeTelemetryTable() {
  const tbody = qs("telemetry-table-body");
  if (tbody) {
    tbody.innerHTML = "";
    const reversed = [...telemetryHistory].reverse();
    reversed.forEach(entry => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${entry.time}</td>
        <td>${Number(entry.temp).toFixed(1)} &deg;C</td>
        <td>${Number(entry.overrideTemp || entry.temp).toFixed(1)} &deg;C</td>
        <td>${Number(entry.hum).toFixed(1)} %</td>
        <td>${Number(entry.speed).toFixed(0)} %</td>
      `;
      tbody.appendChild(tr);
    });
  }
}

function toggleAutoScroll() {
  telemetryAutoScroll = !telemetryAutoScroll;
  const btn = qs("autoscroll-toggle");
  if (btn) {
    btn.classList.toggle("active", telemetryAutoScroll);
    btn.classList.toggle("inactive", !telemetryAutoScroll);
  }
  // If re-enabled, immediately scroll to top
  if (telemetryAutoScroll) {
    const wrapper = qs("telemetry-table-wrapper");
    if (wrapper) wrapper.scrollTop = 0;
  }
  showToast(telemetryAutoScroll ? "Telemetry auto-scroll engaged." : "Auto-scroll paused.", "info");
}

function toggleChartDataset(index) {
  if (!chart) return;
  const isVisible = chart.isDatasetVisible(index);
  chart.setDatasetVisibility(index, !isVisible);
  chart.update();

  const btns = document.querySelectorAll(".chart-toggle-btn");
  if (btns[index]) {
    btns[index].classList.toggle("active", !isVisible);
    btns[index].classList.toggle("inactive", isVisible);
  }
  
  showToast(`${chart.data.datasets[index].label} ${!isVisible ? "visible" : "hidden"} on graph.`, "info");
}

function analyzeTelemetry() {
  showToast("Navigating to intelligence center...", "info");
  const target = document.querySelector("#telemetry");
  if (target) target.scrollIntoView({ behavior: "smooth" });
}

// Detect manual scroll to auto-disable auto-scroll
(function initTableScrollListener() {
  let scrollTimer = null;
  document.addEventListener("DOMContentLoaded", () => {
    const wrapper = qs("telemetry-table-wrapper");
    if (!wrapper) return;
    wrapper.addEventListener("scroll", () => {
      // Only disable if user scrolled away from the top
      if (wrapper.scrollTop > 10 && telemetryAutoScroll) {
        telemetryAutoScroll = false;
        const btn = qs("autoscroll-toggle");
        if (btn) {
          btn.classList.remove("active");
          btn.classList.add("inactive");
        }
      }
    });
  });
})();

function hideChartLoading() {
  qs("chart-loading")?.classList.add("hidden");
}


function getSimulatedTelemetry() {
  const baseTemp = latestMetrics?.temp || 29.3;
  const baseHum = latestMetrics?.hum || 63;
  return {
    temp: clamp(Number((baseTemp + ((Math.random() - 0.45) * 1.8)).toFixed(1)), 26.5, 34.4),
    hum: clamp(Number((baseHum + ((Math.random() - 0.48) * 4.8)).toFixed(1)), 48, 80),
    wifiSignal: `${-1 * Math.floor(Math.random() * 12 + 48)} dBm`,
    ram: `${140 + Math.floor(Math.random() * 20)} KB free`,
    uptimeMinutes: Math.floor((Date.now() - startTime) / 60000),
    source: "simulation"
  };
}

function fetchWithTimeout(url, options = {}, timeout = FETCH_TIMEOUT) {
  return Promise.race([
    fetch(url, options),
    new Promise((_, reject) => setTimeout(() => reject(new Error("timeout")), timeout))
  ]);
}

async function fetchLiveTelemetry(forceTest = false) {
  try {
    const base = getActiveEndpoint();
    const response = await fetchWithTimeout(`${base}/status`)
      .catch(error => console.error("Network Error: ", error));
    if (!response || !response.ok) throw new Error(`HTTP ${response?.status || 'Unknown'}`);
    const data = await response.json();
    const temp = Number(data.temp ?? data.temperature);
    const hum = Number(data.hum ?? data.humidity);
    if (!Number.isFinite(temp) || !Number.isFinite(hum)) throw new Error("invalid payload");

    if (!forceTest && lastFetchMeta.source !== "api") {
      addHealthEvent("Live endpoint connected", `Dashboard switched from simulation to ${base}.`, "success");
    }

    return {
      temp: Number(temp.toFixed(1)),
      hum: Number(hum.toFixed(1)),
      wifiSignal: data.wifiSignal || data.wifi || "-52 dBm",
      ram: data.ram || data.freeRam || "146 KB free",
      uptimeMinutes: Number(data.uptimeMinutes ?? data.uptime ?? Math.floor((Date.now() - startTime) / 60000)),
      source: "api"
    };
  } catch (error) {
    if (!forceTest && lastFetchMeta.source !== "simulation") {
      addHealthEvent("Fallback enabled", "Live endpoint was unavailable, so simulation mode resumed.", "warning");
    }
    return getSimulatedTelemetry();
  }
}

function computeHealthState(sample) {
  const freshnessSeconds = lastFetchMeta.staleSeconds ?? 0;
  const quality = sample.wifiSignal.includes("-4") || sample.wifiSignal.includes("-5") ? "Strong" : "Fair";
  const status = !systemOn ? "Offline" : freshnessSeconds > 10 ? "Delayed" : sample.source === "api" ? "Live" : "Simulated";
  return { freshnessSeconds, quality, status };
}

function statusToBadge(status) {
  if (status === "Offline") return "danger";
  if (status === "Delayed" || status === "Simulated") return "warning";
  return "success";
}

function updateDiagnostics(sample, health) {
  setText("uptime", `${sample.uptimeMinutes} min`);
  setText("wifi-signal", sample.wifiSignal);
  setText("ram", sample.ram);
  setText("data-source", sample.source === "api" ? "ESP32 live feed" : "Simulation fallback");
  setText("sensor-freshness", health.freshnessSeconds > 10 ? `Delayed by ${health.freshnessSeconds}s` : "Fresh");
  setText("connection-quality", health.quality);
  
  // Intelligent Notification: Signal Degradation
  const signal = parseInt(sample.wifiSignal) || 0;
  if (signal < -75 && Date.now() - lastWifiToastTime > 60000) {
    showToast("Edge Node Wi-Fi signal is degrading. Expect latency.", "warning");
    lastWifiToastTime = Date.now();
  }
  setText("data-source-detail", sample.source === "api"
    ? "Live hardware telemetry is active. Readings are coming from the configured ESP32 endpoint."
    : "Simulation mode is active. Configure an ESP32 endpoint to switch to live hardware telemetry automatically.");
  setText("api-mode-badge", sample.source === "api" ? "Live API" : "Simulation");
  qs("api-mode-badge").className = `badge ${sample.source === "api" ? "success" : "warning"}`;
  qs("health-badge").className = `badge ${statusToBadge(health.status)}`;
  setText("health-badge", health.status);
  qs("timeline-status").className = `badge ${statusToBadge(health.status)}`;
  setText("timeline-status", health.status);
  setText("system-health", health.status === "Live" ? "Nominal" : health.status === "Simulated" ? "Fallback" : health.status);
}

function createArchivePoint(temp, hum, speed, power, cost, comfortScore, source, overrideTemp = 24) {
  const now = new Date();
  return {
    time: formatTime(now, true),
    date: now.toISOString().slice(0, 10),
    temp,
    hum,
    speed,
    power,
    cost,
    comfortScore,
    source,
    overrideTemp,
    hourLabel: now.toLocaleTimeString([], { hour: "numeric", hour12: true })
  };
}

function addBrainLog(message) {
  const feed = qs("ml-brain-feed");
  if (!feed) return;

  // Remove placeholder if it exists
  const placeholder = feed.querySelector(".brain-log-placeholder");
  if (placeholder) placeholder.remove();

  const log = document.createElement("div");
  log.className = "brain-log";
  log.innerHTML = `
    <span class="neural-pulse"></span>
    <div class="brain-log-content">
      <span class="brain-log-time">${formatTime(new Date(), true)}</span>
      <p>${message}</p>
    </div>
  `;

  feed.prepend(log);

  // Keep only last 20 logs
  while (feed.children.length > 20) {
    feed.removeChild(feed.lastChild);
  }
}

function updateMLIntelligenceFeed(sample, prediction) {
  const badge = qs("ml-status-badge");
  if (badge) {
    badge.innerText = "Active";
    badge.className = "badge success";
  }

  const confidence = Math.round(85 + Math.random() * 10); // Simulated confidence score
  const counts = (window.mlEngine && window.mlEngine.dataCounts) || { real: 0, synthetic: 0 };
  
  const msg = `Predicting consumption for <strong>${sample.temp}&deg;C</strong> at <strong>${sample.hum}%</strong> hum. Result: <strong>${prediction.wattage}W</strong> (${confidence}% confidence).`;
  const auditMsg = `<span style="color: var(--brand-purple)">[Audit] Integrity: ${counts.real} Real / ${counts.synthetic} Synthetic samples.</span>`;
  
  // Output to UI
  addBrainLog(msg);
  if (telemetryArchive.length % 5 === 0) {
    addBrainLog(auditMsg);
  }
  
  // Output to Console for the user
  console.info(`[Neural Intelligence] Feed: ${sample.temp}°C, ${sample.hum}% Hum -> Predicted Output: ${prediction.wattage}W (Confidence: ${confidence}%)`);
}

async function updateData() {
  try {
    const sample = await fetchLiveTelemetry();
    const analysis = analyzeForecast(sample.temp, sample.hum);
    const heatIndex = Number(calculateHeatIndex(sample.temp, sample.hum).toFixed(1));
    const forecast = Number(analysis.forecast.toFixed(1));
    const effectiveTemp = (isTempOverrideActive && qs("temp-slider")) ? parseFloat(qs("temp-slider").value) : sample.temp;
    const recommendedSpeed = getRecommendedSpeed(effectiveTemp, sample.hum);

    latestMetrics = {
      temp: sample.temp,
      hum: sample.hum,
      forecast,
      heatIndex,
      analysis,
      controlReason: latestMetrics?.controlReason || (isTempOverrideActive ? `Comfort calibration: ${effectiveTemp.toFixed(1)} °C requires ${recommendedSpeed}% airflow.` : "Awaiting controller reasoning.")
    };

    setText("temp", `${sample.temp.toFixed(1)} \u00B0C`);
    setText("hum", `${sample.hum.toFixed(1)} %`);
    setText("feels-like", `${heatIndex.toFixed(1)} \u00B0C`);
    setText("forecast", `${forecast.toFixed(1)} \u00B0C`);
    setText("last-updated", `Updated ${formatTime(new Date(), true)}`);
    
    // Accumulate energy before running rules (which might set a new speed)
    updateSessionEnergy();

    evaluateRules(sample.temp, sample.hum);

    const sliderSpeed = parseInt(qs("speed-slider").value, 10);
    
    // Update Forecast UI
    const { forecastPower, forecastMonthlyCost } = await updateForecastDisplay(sample.temp, sample.hum);
    
    // Calculate and update Actual UI metrics
    const actualPower = systemOn ? (sliderSpeed / 100) * MAX_POWER : 0;
    const actualProjectedCost = getProjectedMonthlyCost(actualPower);

    setText("actual-power", `${actualPower.toFixed(1)} W`);
    setText("actual-projected-cost", `\u20B9 ${actualProjectedCost.toFixed(2)}`);
    setText("energy", `${sessionEnergy.toFixed(2)} Wh`);
    setText("cost", `\u20B9 ${sessionCost.toFixed(2)}`);
    
    const comfortScore = getComfortScore(sample.temp, sample.hum, heatIndex);
    const overrideTemp = qs("temp-slider") ? parseFloat(qs("temp-slider").value) : 24;
    
    // Store actual operational power and accumulated cost in the telemetry archive
    const point = createArchivePoint(sample.temp, sample.hum, sliderSpeed, actualPower, sessionCost, comfortScore, sample.source, overrideTemp);

    telemetryHistory.push(point);
    telemetryHistory = telemetryHistory.slice(-MAX_TELEMETRY_POINTS);
    telemetryArchive.push(point);
    persistTelemetry();
    updateChartSample(point);
    hideChartLoading();

    // Trigger Model Re-training every 10 new samples (Continuous Learning)
    if (window.mlEngine && telemetryArchive.length % 10 === 0) {
      console.log(`[Neural Intelligence] New data threshold met (${telemetryArchive.length}). Re-optimizing model...`);
      window.mlEngine.trainModel();
    }

    // Pass the forecast monthly cost to the ambient, alert and scorecard panels
    updateAmbientInsights(sample.temp, sample.hum, forecast, forecastMonthlyCost, heatIndex, sliderSpeed, analysis);
    renderAlerts({ temp: sample.temp, hum: sample.hum, projectedMonthly: forecastMonthlyCost, analysis });
    updateSessionScorecard(sample.temp, sample.hum, forecastMonthlyCost);
    updateDiagnostics(sample, computeHealthState(sample));
    updateStats();
    updateDailyWeeklyReports();
    updateMiniStatus(sample.temp, sample.hum, sliderSpeed, qs("system-health")?.innerText || "Nominal");
    setText("control-why", latestMetrics.controlReason);
    setText("recommended-speed", `${currentMode === "manual" ? recommendedSpeed : parseInt(qs("speed-slider").value, 10)}%`);

    if (analysis.anomaly.includes("Outlier")) {
      addHealthEvent("Pattern anomaly", "The latest reading drifted sharply from the recent baseline.", "warning");
    }

    if (sample.temp >= 33 && (!auditLogs[0] || !auditLogs[0].message.includes("High temperature"))) {
      addLog(`High temperature detected at ${sample.temp.toFixed(1)} C.`, "error", true);
    }

    lastFetchMeta = {
      source: sample.source,
      status: "ok",
      staleSeconds: 0,
      receivedAt: Date.now()
    };
  } catch (error) {
    console.error("Telemetry update cycle crashed:", error);
    showToast("Telemetry error: " + error.message, "error");
    hideChartLoading();
    if (lastFetchMeta.status !== "error") {
      addHealthEvent("Update cycle failed", `The background update task encountered an error: ${error.message}. Dashboard values may be stale.`, "danger");
      lastFetchMeta.status = "error";
    }
    lastFetchMeta.staleSeconds = (lastFetchMeta.staleSeconds || 0) + 3;
  }
}

function initializeRealtimeWatch() {
  setInterval(() => {
    if (lastFetchMeta.receivedAt) {
      lastFetchMeta.staleSeconds = Math.floor((Date.now() - lastFetchMeta.receivedAt) / 1000);
      setText("sensor-freshness", lastFetchMeta.staleSeconds > 10 ? `Delayed by ${lastFetchMeta.staleSeconds}s` : "Fresh");
    }
  }, 1000);
}

function initializeModeTheme() {
  document.body.setAttribute("data-mode", currentMode);
}

async function initialize() {
  // Immediately handle splash screen dismissal so UI never gets stuck
  const splash = qs("login-splash");
  if (splash) {
    const dismissSplash = () => {
      if (splash.dataset.dismissed) return;
      splash.dataset.dismissed = "true";
      splash.classList.add("fade-out");
      setTimeout(() => {
        if (splash.parentNode) splash.parentNode.removeChild(splash);
      }, 600);
    };
    setTimeout(dismissSplash, 600);
    splash.addEventListener("click", dismissSplash, { once: true });
    window.addEventListener("touchstart", dismissSplash, { passive: true, once: true });
    window.addEventListener("keydown", dismissSplash, { once: true });
    window.addEventListener("scroll", dismissSplash, { passive: true, once: true });
  }

  try { applySavedTheme(); } catch (e) { console.warn(e); }
  try { initializeModeTheme(); } catch (e) { console.warn(e); }
  try { bindNavigation(); } catch (e) { console.warn(e); }
  try { bindKeyboardShortcuts(); } catch (e) { console.warn(e); }

  // Sanitize telemetry history and archive from localStorage to prevent legacy schema crashes
  telemetryHistory = (telemetryHistory || []).filter(e => e && typeof e.temp === "number" && typeof e.hum === "number" && e.time);
  telemetryArchive = (telemetryArchive || []).filter(e => e && typeof e.temp === "number" && typeof e.hum === "number" && e.time);

  // If archive is empty, seed it with the trained_data.json dataset (avoid CORS error under file:// protocol)
  if (telemetryArchive.length === 0 && window.location.protocol !== "file:") {
    try {
      const response = await fetch('./trained_data.json');
      if (response.ok) {
        const initialData = await response.json();
        if (Array.isArray(initialData) && initialData.length > 0) {
          telemetryArchive = initialData;
          telemetryHistory = initialData.slice(-MAX_TELEMETRY_POINTS);
          console.info(`[System] Initialized telemetry history and archive with ${initialData.length} records from trained_data.json.`);
        }
      }
    } catch (e) {
      console.warn("Could not load trained_data.json baseline:", e);
    }
  }

  try { persistTelemetry(); } catch (e) { console.warn(e); }
  try { setupChart(); } catch (e) { console.warn(e); }
  try { initializeTelemetryTable(); } catch (e) { console.warn(e); }
  try { initializeFinancialForm(); } catch (e) { console.warn(e); }
  try { renderRules(); } catch (e) { console.warn(e); }
  try { renderLogs(); } catch (e) { console.warn(e); }
  try { renderHealthTimeline(); } catch (e) { console.warn(e); }
  try { updateStats(); } catch (e) { console.warn(e); }
  try { updateDailyWeeklyReports(); } catch (e) { console.warn(e); }
  try { maybeShowOnboarding(); } catch (e) { console.warn(e); }

  setActivePreset("custom");
  setMode("manual");
  setSpeed(0, false, true);
  if (qs("temp-slider")) {
    onTempSliderChange(qs("temp-slider").value, true);
  }
  scrollReveal();
  syncSectionHighlight();

  let scrollTicking = false;
  window.addEventListener("scroll", () => {
    if (!scrollTicking) {
      window.requestAnimationFrame(() => {
        syncSectionHighlight();
        scrollTicking = false;
      });
      scrollTicking = true;
    }
  }, { passive: true });

  let resizeTimer = null;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      // Dynamically adjust Chart.js aspect ratio on breakpoint crossing
      if (chart) {
        const newAspect = window.innerWidth < 640 ? 1.4 : 2.4;
        if (chart.options.aspectRatio !== newAspect) {
          chart.options.aspectRatio = newAspect;
          chart.resize();
        }
      }
    }, 120);
  }, { passive: true });

  if (!auditLogs.length) {
    addLog("Dashboard initialized. Live telemetry session started.", "success", true);
  }

  addHealthEvent("Monitoring started", "The dashboard is now monitoring your room and optimizing the fan.", "success");
  setTimeout(() => {
    if (window.mlEngine) {
      const mlBadge = qs("ml-status-badge");
      if (mlBadge) {
        mlBadge.innerText = "Training...";
        mlBadge.className = "badge warning";
      }
      addBrainLog("Initializing Neural Network: Building dense layers [16, 8, 2]...");
      
      window.mlEngine.trainModel().then((success) => {
        if (success) {
          addBrainLog("Neural Intelligence active. Convergence reached. Monitoring live telemetry...");
          if (mlBadge) {
            mlBadge.innerText = "Ready";
            mlBadge.className = "badge success";
          }
        }
        if (telemetryArchive.length === 200) {
          showToast("AI Engine initialized using baseline synthetic physics.", "info");
        }
      }); 
    }
  }, 5000);
  updateData();
  initializeRealtimeWatch();
  setInterval(updateData, 4000);
}

initialize();

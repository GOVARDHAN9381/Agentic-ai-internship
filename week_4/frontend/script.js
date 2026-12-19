let currentPlan = null;

const PRESETS = {
  hill3: {
    start_location: "Coimbatore",
    preference: "Hill Stations",
    budget_inr: 10000,
    duration_days: 3,
    travelers: 1,
    transport_preference: "Any",
    interests: ["Nature", "Sightseeing", "Photography"],
  },
  adv5: {
    start_location: "Coimbatore",
    preference: "Adventure",
    budget_inr: 25000,
    duration_days: 5,
    travelers: 1,
    transport_preference: "Any",
    interests: ["Adventure", "Trekking", "Nature"],
  },
  beach4: {
    start_location: "Coimbatore",
    preference: "Beaches",
    budget_inr: 15000,
    duration_days: 4,
    travelers: 1,
    transport_preference: "Any",
    interests: ["Beaches", "Food", "Photography"],
  },
  low2: {
    start_location: "Coimbatore",
    preference: "Adventure",
    budget_inr: 2000,
    duration_days: 5,
    travelers: 1,
    transport_preference: "Bus",
    interests: ["Adventure", "Trekking"],
    selected_destination_id: "DEST-RISHIKESH",
  },
};

function getSelectedInterests() {
  return Array.from(document.querySelectorAll('#interestsGroup input[type="checkbox"]:checked')).map((el) => el.value);
}

function applyPreset(presetKey) {
  const p = PRESETS[presetKey];
  if (!p) return;
  document.getElementById("startLocation").value = p.start_location;
  document.getElementById("preference").value = p.preference;
  document.getElementById("budgetInr").value = p.budget_inr;
  document.getElementById("durationDays").value = p.duration_days;
  document.getElementById("travelers").value = p.travelers;
  document.getElementById("transportPref").value = p.transport_preference;

  document.querySelectorAll('#interestsGroup input[type="checkbox"]').forEach((cb) => {
    cb.checked = p.interests.includes(cb.value);
  });

  submitPlanRequest(p.selected_destination_id ? { selected_destination_id: p.selected_destination_id } : {});
}

function setPipelineProgress(trace) {
  const ids = ["step1", "step2", "step3", "step4"];
  ids.forEach((id, idx) => {
    const el = document.getElementById(id);
    if (trace && trace[idx]) {
      el.classList.add("done");
      el.querySelector("small").textContent = trace[idx].summary;
    } else {
      el.classList.remove("done");
      el.querySelector("small").textContent = "Processing...";
    }
  });
}

async function submitPlanRequest(overrides = {}) {
  const payload = {
    start_location: document.getElementById("startLocation").value.trim(),
    preference: document.getElementById("preference").value,
    budget_inr: Number(document.getElementById("budgetInr").value),
    duration_days: Number(document.getElementById("durationDays").value),
    travelers: Number(document.getElementById("travelers").value),
    transport_preference: document.getElementById("transportPref").value,
    interests: getSelectedInterests(),
    ...overrides,
  };

  setPipelineProgress(null);

  const response = await fetch("/api/plan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const plan = await response.json();
  currentPlan = plan;
  renderPlan(plan);
}

function renderPlan(plan) {
  document.getElementById("emptyState").classList.add("hidden");
  document.getElementById("planResults").classList.remove("hidden");

  setPipelineProgress(plan.agent_trace);

  const destRec = plan.destination_recommendation;
  const dest = destRec.primary_destination;
  const route = destRec.route_info;
  const weather = destRec.weather_info;
  const budget = plan.budget_plan;

  const alertEl = document.getElementById("budgetAlert");
  if (destRec.budget_warning) {
    alertEl.textContent = "⚠️ " + destRec.budget_warning;
    alertEl.classList.remove("hidden");
  } else {
    alertEl.classList.add("hidden");
  }

  document.getElementById("destStatePill").textContent = `${dest.state} • ${dest.categories.join(" • ")}`;
  document.getElementById("destTitle").textContent = dest.name;

  document.getElementById("routeSummary").textContent =
    `${route.distance_km} km (${route.estimated_travel_hours} hrs) • ${route.recommended_transport.mode}`;
  document.getElementById("routeSource").textContent = route.data_source;

  document.getElementById("weatherSummary").textContent = `${weather.avg_temp_c} (${weather.best_season})`;
  document.getElementById("weatherSource").textContent = weather.data_source;

  document.getElementById("budgetHeadline").textContent =
    `₹${budget.total_estimated_inr.toLocaleString()} / ₹${budget.target_budget_inr.toLocaleString()}`;
  document.getElementById("stayTierText").textContent = budget.stay_tier;

  document.getElementById("safetyAdvisory").textContent = `⚠️ Travel & Safety Advisory: ${weather.safety_advisory}`;

  // Populate Edit & Regenerate controls
  const destSelect = document.getElementById("editDestSelect");
  destSelect.innerHTML = "";
  destRec.all_destination_options.forEach((opt) => {
    const o = document.createElement("option");
    o.value = opt.id;
    o.textContent = `${opt.name} (est. from ₹${opt.est_min_cost_inr.toLocaleString()})`;
    if (opt.id === dest.id) o.selected = true;
    destSelect.appendChild(o);
  });

  document.getElementById("editBudgetInput").value = plan.user_request.budget_inr;
  document.getElementById("editDurationInput").value = plan.user_request.duration_days;

  const actList = document.getElementById("activityToggleList");
  actList.innerHTML = "";
  const selectedNames = new Set(plan.activity_plan.selected_activities.map((a) => a.name));
  (plan.activity_plan.available_activities || []).forEach((name) => {
    const label = document.createElement("label");
    label.className = "check-chip";
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.value = name;
    cb.checked = selectedNames.has(name);
    label.appendChild(cb);
    label.appendChild(document.createTextNode(" " + name));
    actList.appendChild(label);
  });

  // Render Budget Table
  document.getElementById("budgetDisclaimer").textContent = budget.disclaimer;
  const tbody = document.getElementById("budgetTableBody");
  tbody.innerHTML = "";
  budget.breakdown.forEach((row) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${row.category}</td><td>${row.details}</td><td class="num">₹${row.estimated_inr.toLocaleString()}</td>`;
    tbody.appendChild(tr);
  });
  const totalTr = document.createElement("tr");
  totalTr.innerHTML = `<td><strong>Total Estimated Cost</strong></td><td><strong>${budget.within_budget ? "Within Budget ✅" : "Over Target Budget ⚠️"}</strong></td><td class="num"><strong>₹${budget.total_estimated_inr.toLocaleString()}</strong></td>`;
  tbody.appendChild(totalTr);

  const tipsEl = document.getElementById("optimizationTips");
  tipsEl.innerHTML = "";
  budget.optimization_tips.forEach((tip) => {
    const li = document.createElement("li");
    li.textContent = tip;
    tipsEl.appendChild(li);
  });

  // Render Day-by-Day Itinerary
  const timeline = document.getElementById("itineraryTimeline");
  timeline.innerHTML = "";
  plan.itinerary.forEach((day) => {
    const card = document.createElement("div");
    card.className = "day-card";
    const slotsHtml = day.slots
      .map(
        (s) => `
      <div class="slot-item">
        <div class="slot-time">${s.time_block} ${s.est_cost_inr > 0 ? `• Est. ₹${s.est_cost_inr}` : ""}</div>
        <div><strong>${s.title}</strong></div>
        <div class="muted">${s.details}</div>
      </div>`
      )
      .join("");

    card.innerHTML = `
      <div class="day-header">
        <strong>Day ${day.day} (${day.date}) — ${day.theme}</strong>
        <span class="muted">${day.weather_note}</span>
      </div>
      ${slotsHtml}
    `;
    timeline.appendChild(card);
  });
}

function downloadFile(filename, content, mimeType) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("travelForm").addEventListener("submit", (e) => {
    e.preventDefault();
    submitPlanRequest();
  });

  document.querySelectorAll(".btn-chip").forEach((btn) => {
    btn.addEventListener("click", () => applyPreset(btn.dataset.preset));
  });

  document.getElementById("regenerateBtn").addEventListener("click", () => {
    const chosenDest = document.getElementById("editDestSelect").value;
    const newBudget = Number(document.getElementById("editBudgetInput").value);
    const newDuration = Number(document.getElementById("editDurationInput").value);
    document.getElementById("budgetInr").value = newBudget;
    document.getElementById("durationDays").value = newDuration;

    const excluded = Array.from(document.querySelectorAll('#activityToggleList input[type="checkbox"]:not(:checked)')).map(
      (el) => el.value
    );

    submitPlanRequest({
      selected_destination_id: chosenDest,
      budget_inr: newBudget,
      duration_days: newDuration,
      excluded_activities: excluded,
    });
  });

  document.getElementById("downloadMdBtn").addEventListener("click", () => {
    if (!currentPlan) return;
    downloadFile("travel_itinerary.md", currentPlan.markdown_export, "text/markdown");
  });

  document.getElementById("downloadJsonBtn").addEventListener("click", () => {
    if (!currentPlan) return;
    downloadFile("travel_itinerary.json", JSON.stringify(currentPlan, null, 2), "application/json");
  });

  document.getElementById("printBtn").addEventListener("click", () => window.print());
});

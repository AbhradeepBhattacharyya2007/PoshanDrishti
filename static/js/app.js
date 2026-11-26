Chart.defaults.font.family = "Inter, sans-serif"; Chart.defaults.color = "#64748b";
"use strict";
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const api = async (url, opts) => {
  try { const r = await fetch(url, opts); const d = await r.json(); return { ok: r.ok, d }; }
  catch (e) { return { ok: false, d: { error: "Network error. Is the server running?" } }; }
};
const post = (url, body) => api(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
const S = { children: [], recipes: [], staples: {}, zones: {}, geo: {}, stats: null };
const charts = {};
const mk = (key, id, cfg) => { charts[key]?.destroy(); charts[key] = new Chart($(id), cfg); };
const COL = { Normal: "#15803d", MAM: "#eab308", SAM: "#dc2626" };

/* ---------- navigation ---------- */
document.querySelectorAll("#nav button").forEach(b => b.onclick = () => show(b.dataset.v));
function show(v) {
  document.querySelectorAll(".view").forEach(s => s.classList.toggle("on", s.id === "v-" + v));
  document.querySelectorAll("#nav button").forEach(b => b.classList.toggle("on", b.dataset.v === v));
  if (v === "map") { drawMap(); setTimeout(() => map.invalidateSize(), 50); }
  if (v === "card") cardPreview();
  if (v === "trends") trends();
  if (v === "lab") budget();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

/* ---------- bootstrap + dashboard ---------- */
async function load() {
  const { ok, d } = await api("/api/bootstrap");
  if (!ok) return;
  Object.assign(S, { trends: d.trends, children: d.children, recipes: d.recipes, staples: d.staples, zones: d.zones, geo: d.geo, stats: d.stats });
  const s = S.stats;
  $("kpis").innerHTML = [["Enrolled children", s.total, "#1e3a8a", `${s.states} states & UTs`], ["Healthy growth", s.normal, "#15803d", "Z ≥ -2 SD"],
    ["MAM watchlist", s.mam, "#a16207", "-3 ≤ Z < -2"], ["SAM critical", s.sam, "#dc2626", "Needs immediate care"]]
    .map(k => `<div class="kpi" style="--c:${k[2]}"><small>${k[0]}</small><h2>${k[1]}</h2><span class="muted">${k[3]}</span></div>`).join("");
  mk("d", "c-doughnut", { type: "doughnut", data: { labels: ["Normal", "MAM", "SAM"], datasets: [{ data: [s.normal, s.mam, s.sam], backgroundColor: Object.values(COL), borderWidth: 0 }] }, options: { responsive: true, maintainAspectRatio: false, cutout: "65%" } });
  const ck = Object.keys(s.cohorts);
  mk("c", "c-cohort", { type: "bar", data: { labels: ck, datasets: ["Normal", "MAM", "SAM"].map((n, i) => ({ label: n, data: ck.map(k => s.cohorts[k][i]), backgroundColor: COL[n], borderRadius: 6 })) },
    options: { responsive: true, maintainAspectRatio: false, scales: { x: { stacked: true }, y: { stacked: true, ticks: { precision: 0 } } } } });
  const sts = [...new Set(S.children.map(c => c.state))].sort(), cur = $("f-state").value || "All";
  $("f-state").innerHTML = `<option value="All">All states</option>` + sts.map(x => `<option>${esc(x)}</option>`).join("");
  $("f-state").value = sts.includes(cur) ? cur : "All";
  $("p-child").innerHTML = S.children.map((c, i) => `<option value="${i}">${esc(c.name)} · ${c.age}m · ${c.status}</option>`).join("");
  table(); recipes(); cardPreview();
}
function table() {
  const st = $("f-state").value, sf = $("f-status").value;
  $("tbody").innerHTML = S.children.filter(c => (st === "All" || c.state === st) && (sf === "All" || c.status === sf)).map(c => `
    <tr><td><b>${esc(c.name)}</b></td><td>${c.age}m · ${esc(c.gender?.[0])}</td><td>${esc(c.city)}, ${esc(c.state)}</td><td>${c.weight} kg / ${c.height} cm</td>
    <td><span class="badge ${c.status}">${c.status} (${c.zScore})</span></td><td>${esc(c.condition)}</td>
    <td><button class="btn-s" data-card="${c.id}">Card</button> <button class="btn-s" data-del="${c.id}">Delete</button></td></tr>`).join("") || `<tr><td colspan="7" class="muted">No children match.</td></tr>`;
}
$("f-state").onchange = $("f-status").onchange = table;
$("tbody").onclick = async e => {
  const t = e.target;
  if (t.dataset.card) { $("p-child").value = S.children.findIndex(c => c.id == t.dataset.card); show("card"); }
  if (t.dataset.del && confirm("Delete this child record?")) { await api("/api/children/" + t.dataset.del, { method: "DELETE" }); load(); }
};

/* ---------- Leaflet map ---------- */
let map, layer;
function drawMap() {
  if (!map) {
    map = L.map("map", { scrollWheelZoom: false }).setView([22.5, 79], 4.6);
    L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", { attribution: "© OpenStreetMap, © CARTO", maxZoom: 9 }).addTo(map);
    layer = L.layerGroup().addTo(map);
    $("m-jump").innerHTML = Object.keys(S.geo).sort().map(n => `<option>${esc(n)}</option>`).join("");
    $("m-jump").onchange = e => { const g = S.geo[e.target.value]; detail(e.target.value); map.flyTo([g.lat, g.lon], 6.5); };
    $("m-metric").onchange = drawMap;
  }
  layer.clearLayers();
  const m = $("m-metric").value, good = m !== "sam";
  const colour = v => { const t = m === "sam" ? [2.8, 4.2] : m === "normal" ? [80, 84] : [90, 94];
    const ok = good ? v >= t[1] : v <= t[0], mid = good ? v >= t[0] : v <= t[1]; return ok ? "#16a34a" : mid ? "#f97316" : "#dc2626"; };
  Object.entries(S.geo).forEach(([name, g]) => {
    L.circleMarker([g.lat, g.lon], { radius: 10 + Math.sqrt(g.awcs) / 24, color: "#fff", weight: 2, fillColor: colour(g[m]), fillOpacity: .85 })
      .bindTooltip(`${name}: ${g[m]}%`).on("click", () => { detail(name); $("m-jump").value = name; }).addTo(layer);
  });
  detail($("detail").dataset.s || "Karnataka");
}
function detail(n) {
  const g = S.geo[n]; if (!g) return; $("detail").dataset.s = n;
  $("detail").innerHTML = `<h3>${esc(n)}</h3><p class="muted">${esc(S.zones[n] || "")} zone · ${g.awcs.toLocaleString()} Anganwadi centres · THR ${g.thr}%</p>
  <div class="trio"><div style="background:#dcfce7;color:#166534">${g.normal}%<small>NORMAL</small></div><div style="background:#fef9c3;color:#854d0e">${g.mam}%<small>MAM</small></div><div style="background:#fee2e2;color:#991b1b">${g.sam}%<small>SAM</small></div></div>
  <p><b>🌾 Staples:</b> ${esc(S.staples[n] || "Rice, wheat, pulses")}</p><p style="margin-top:10px"><b>🏛 Scheme:</b> ${esc(g.scheme)}</p>`;
}

/* ---------- assess ---------- */
const LABELS = ["Hot cooked meal", "Take-home ration", "Hydration / thermal feed"];
const mealCard = (m, l) => `<div class="rc">${l ? `<span class="tag">${l}</span>` : `<span class="tag">${esc(m.region)}</span>`}<h4>${esc(m.name)}</h4>
  <div class="meta"><span class="tag">₹${m.cost.toFixed(2)}</span><span class="tag">${m.kcal} kcal</span><span class="tag">${m.protein} g protein</span></div>
  <details><summary>Ingredients &amp; method</summary><ul>${m.ingredients.map(i => `<li><b>${i.qty}${i.unit}</b> ${esc(i.item)}</li>`).join("")}</ul><ol>${m.steps.map(s => `<li>${esc(s)}</li>`).join("")}</ol></details></div>`;
$("assess-form").onsubmit = async e => {
  e.preventDefault(); const out = $("assess-out"); out.innerHTML = `<div class="card muted">Fetching live weather and building the plan…</div>`;
  const { ok, d } = await post("/api/assess", { name: $("a-name").value, age: $("a-age").value, gender: $("a-gender").value, height: $("a-height").value, weight: $("a-weight").value, city: $("a-city").value, condition: $("a-cond").value });
  if (!ok) { out.innerHTML = `<div class="card" style="color:#991b1b">${esc(d.error)}</div>`; return; }
  await load();
  out.innerHTML = `<div class="card"><div class="row"><div><h3>${esc(d.record.name)} saved</h3><p class="muted">${esc(d.weather.city)}, ${esc(d.weather.state)} · ${d.weather.temp}°C · ${esc(d.weather.climateLabel)}</p></div>
    <span class="badge ${d.triage.status}">${d.triage.status} · Z ${d.triage.zScore}</span></div><div class="note">${esc(d.plan.boosterNote)}</div>
    <div class="grid3">${d.plan.meals.map((m, i) => mealCard(m, LABELS[i])).join("")}</div></div>`;
};

/* ---------- recipes ---------- */
function recipes() {
  const c = $("r-climate").value, g = $("r-goal").value, k = +$("r-scale").value;
  $("recipes").innerHTML = S.recipes.filter(r => (c === "All" || r.climate === c) && (g === "All" || r.goal === g))
    .map(r => mealCard({ ...r, cost: r.cost * k, ingredients: r.ingredients.map(i => ({ ...i, qty: i.qty * k })) })).join("");
}
["r-climate", "r-goal", "r-scale"].forEach(i => $(i).onchange = recipes);

/* ---------- health card ---------- */
function rxFor(c) {
  const z = S.zones[c.state] || "All", cond = (c.condition || "").toLowerCase();
  const sc = r => (r.zones.includes(z) ? 10 : r.zones.includes("All") ? 4 : 0) + (c.status !== "Normal" && r.goal === "SAM" ? 7 : 0) + (/an(a)?emia|iron/.test(cond) && r.goal === "Anemia" ? 9 : 0);
  return ["HCM", "THR", "Drink"].map(t => S.recipes.filter(r => r.mealType === t).sort((a, b) => sc(b) - sc(a))[0]).filter(Boolean);
}
const curChild = () => S.children[$("p-child").value || 0];
function cardPreview() {
  const c = curChild(); if (!c) return; const bmi = (c.weight / (c.height / 100) ** 2).toFixed(1);
  $("card-prev").innerHTML = `<div class="rx"><div><b>PoshanDrishti · Nutritional Prescription</b><span class="badge ${c.status}">${c.status}</span></div><div>
    <p><b>${esc(c.name)}</b> · ${c.age} months (${esc(c.gender)}) · ${esc(c.city)}, ${esc(c.state)}</p><p>${c.weight} kg · ${c.height} cm · BMI ${bmi} · Z ${c.zScore}</p>
    <p>Note: ${esc(c.condition)}</p><p>Target: ${c.status === "SAM" ? "800 kcal / 22 g protein" : "500 kcal / 14 g protein"}</p>
    ${rxFor(c).map((m, i) => `<div class="m"><b>Rx ${i + 1}: ${esc(m.name)}</b> (${m.kcal} kcal)<br><small>${m.ingredients.map(x => `${esc(x.item)} ${x.qty}${x.unit}`).join(", ")}</small></div>`).join("")}</div></div>`;
}
$("p-child").onchange = cardPreview;
$("pdf-btn").onclick = () => {
  const c = curChild(); if (!c) return; const doc = new jspdf.jsPDF({ format: "a4" });
  doc.setFillColor(234, 88, 12); doc.rect(0, 0, 210, 22, "F"); doc.setTextColor(255); doc.setFontSize(13); doc.text("POSHANDRISHTI - NUTRITIONAL PRESCRIPTION & HEALTH CARD", 12, 11);
  doc.setFontSize(9); doc.text(`ID #PD-${c.id} | ${new Date().toLocaleDateString("en-IN")}`, 12, 18);
  doc.setTextColor(15, 23, 42); doc.setFontSize(10);
  let y = 34; const line = (t, x = 12, h = 5) => { const ls = doc.splitTextToSize(t, 185); if (y + ls.length * h > 285) { doc.addPage(); y = 15; } doc.text(ls, x, y); y += ls.length * h + 1; };
  line(`Child Name: ${c.name} (${c.age} Mos, ${c.gender}) | Location: ${c.city}, ${c.state}`);
  line(`Vitals: ${c.weight} kg | ${c.height} cm | WHO Status: ${c.status} (Z-Score: ${c.zScore})`); line(`Clinical Note: ${c.condition}`);
  line(`Regional staples: ${S.staples[c.state] || "Local millets, pulses & greens"}`); y += 4;
  rxFor(c).forEach((m, i) => { doc.setFont("helvetica", "bold"); line(`Rx ${i + 1}: ${m.name} (${m.kcal} kcal, ${m.protein} g protein, Rs.${m.cost.toFixed(2)})`); doc.setFont("helvetica", "normal");
    line("Ingredients: " + m.ingredients.map(x => `${x.item} (${x.qty}${x.unit})`).join(", "), 14); line("Method: " + m.steps.join(" "), 14); y += 3; });
  doc.setTextColor(153, 27, 27); line("REFER TO PHC: swelling of both feet, unable to drink, persistent vomiting, high fever, fast breathing."); doc.save(`Rx_Card_${c.name.replace(/\W+/g, "_")}.pdf`);
};

/* ---------- climate lab ---------- */
$("radar-btn").onclick = async () => {
  const o = $("radar-out"); o.innerHTML = `<p class="muted">Scanning…</p>`;
  const { ok, d } = await post("/api/radar", { city: $("x-city").value, samRate: $("x-sam").value, water: $("x-water").value });
  o.innerHTML = ok ? `<div class="note"><b>${d.riskScore}/100</b> <span class="badge ${d.badge}">${esc(d.level)}</span><p>${esc(d.weather.city)}, ${esc(d.weather.state)} · ${d.weather.temp}°C · ${esc(d.weather.season)}</p><p>${esc(d.directive)}</p></div>${d.series ? `<h3 style="margin-top:18px">Temperature &amp; rainfall: past 7 + next 7 days</h3><div class="chart sm"><canvas id="c-clim"></canvas></div>` : `<p class="muted">Forecast series unavailable.</p>`}` : `<p style="color:#991b1b">${esc(d.error)}</p>`;
  if (ok) climChart(d.series);
};
function climChart(s) {
  if (!s) return; const t = s.dates.map((x, i) => i === s.today_index ? x + " ●" : x);
  mk("clim", "c-clim", { data: { labels: t, datasets: [
    { type: "line", label: "Max °C", data: s.tmax, borderColor: "#ea580c", backgroundColor: "#ea580c", tension: .35, yAxisID: "y" },
    { type: "bar", label: "Rain mm", data: s.rain, backgroundColor: "rgba(59,130,246,.55)", borderRadius: 4, yAxisID: "y1" }] },
    options: { responsive: true, maintainAspectRatio: false, scales: { y: { title: { display: true, text: "°C" } }, y1: { position: "right", grid: { drawOnChartArea: false }, title: { display: true, text: "mm" } } } } });
}
function trends() {
  const T = S.trends; if (!T) return;
  mk("t1", "c-trend", { type: "line", data: { labels: T.months, datasets: [
    { label: "Healthy growth %", data: T.healthy, borderColor: "#15803d", backgroundColor: "rgba(21,128,61,.12)", fill: true, tension: .4 },
    { label: "THR delivery %", data: T.thr, borderColor: "#ea580c", tension: .4 }] }, options: { responsive: true, maintainAspectRatio: false, scales: { y: { min: 70, max: 100 } } } });
  const zc = ["#1e3a8a", "#15803d", "#ea580c", "#a855f7", "#0891b2", "#dc2626"];
  mk("t2", "c-zone", { type: "line", data: { labels: T.months, datasets: Object.entries(T.zoneSam).map(([z, v], i) => ({ label: z, data: v, borderColor: zc[i], tension: .4, pointRadius: 2 })) }, options: { responsive: true, maintainAspectRatio: false } });
  mk("t3", "c-nut", { type: "radar", data: { labels: T.nutrients.labels, datasets: [
    { label: "Standard ICDS", data: T.nutrients.standard, borderColor: "#94a3b8", backgroundColor: "rgba(148,163,184,.15)" },
    { label: "Millet-fortified", data: T.nutrients.millet, borderColor: "#1e3a8a", backgroundColor: "rgba(30,58,138,.18)" }] }, options: { responsive: true, maintainAspectRatio: false, scales: { r: { min: 0, max: 100 } } } });
}
function budget() {
  const b = +$("b-range").value, egg = $("b-egg").checked, mil = $("b-mil").checked; $("b-val").textContent = "₹" + b.toFixed(2);
  const prot = b * 1.45 + (egg ? 6.5 : 0) + (mil ? 4.8 : 0), kcal = Math.round(b * 42 + (egg ? 85 : 0) + (mil ? 110 : 0));
  const wks = Math.max(4, 18 - prot * .32 - kcal * .008), rate = Math.min(.28, prot / 110);
  $("b-out").innerHTML = [["Cost / day", "₹" + (b + (egg ? 2.5 : 0) + (mil ? 1.5 : 0)).toFixed(2)], ["Protein", prot.toFixed(1) + " g"], ["Energy", kcal + " kcal"], ["Est. recovery", wks.toFixed(1) + " wks"]].map(x => `<div>${x[0]}<b>${x[1]}</b></div>`).join("");
  const w = Array.from({ length: 13 }, (_, i) => "Wk " + i);
  mk("r", "c-rec", { type: "line", data: { labels: w, datasets: [{ label: "Static meal", data: w.map((_, i) => -3.2 + i * .09), borderColor: "#94a3b8", pointRadius: 0 }, { label: "Fortified plan", data: w.map((_, i) => Math.min(.2, -3.2 + i * rate)), borderColor: "#15803d", pointRadius: 0, fill: true, backgroundColor: "rgba(21,128,61,.1)" }] }, options: { responsive: true, maintainAspectRatio: false, scales: { y: { min: -3.5, max: .5 } } } });
}
["b-range", "b-egg", "b-mil"].forEach(i => $(i).oninput = budget);

/* ---------- floating chatbot ---------- */
let hist = [], card = null;
const bubble = (who, t) => { const d = document.createElement("div"); d.className = "msg " + who; d.textContent = t; $("chat-log").appendChild(d); $("chat-log").scrollTop = 1e9; return d; };
const toggle = open => { $("chat-win").classList.toggle("hidden", !open); $("chat-fab").classList.toggle("hidden", open); if (open) $("chat-in").focus(); };
$("chat-fab").onclick = () => toggle(true); $("chat-x").onclick = () => toggle(false);
async function ask(text) {
  bubble("user", text); const wait = bubble("bot", "Thinking…");
  const { ok, d } = await post("/api/chat", { message: text, history: hist.slice(-8), cardProfile: card, apiKey: localStorage.getItem("pd_groq") });
  wait.remove(); const r = ok ? d.reply : (d.error || "Something went wrong. Please try again.");
  bubble("bot", r); hist.push({ role: "user", content: text }, { role: "assistant", content: r });
}
$("chat-form").onsubmit = e => { e.preventDefault(); const t = $("chat-in").value.trim(); if (t) { $("chat-in").value = ""; ask(t); } };
document.querySelectorAll(".chips button").forEach(b => b.onclick = () => ask(b.textContent));
$("groq").value = localStorage.getItem("pd_groq") || ""; $("groq").onchange = e => localStorage.setItem("pd_groq", e.target.value.trim());
$("card-file").onchange = async e => {
  const f = e.target.files[0]; if (!f) return; const fd = new FormData(); fd.append("file", f);
  const { ok, d } = await api("/api/parse-card", { method: "POST", body: fd });
  if (!ok) return bubble("bot", d.error);
  card = d.profile; $("card-badge").textContent = `Card: ${card.name} (${card.status})`; bubble("bot", `Loaded ${card.name}'s card (${card.age}m, ${card.state}, ${card.status}). What would you like to know?`);
};
bubble("bot", "Namaste! 🙏 I'm Poshan Sahayak. Ask me about child growth, local foods, recipes, climate and health, or upload a health card.");
load();
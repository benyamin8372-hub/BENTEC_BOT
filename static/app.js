const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const state = { topic: "iran", items: [], city: "تهران", weather: null, requestId: 0, searchTimer: null };
const TOPICS = ["iran", "world", "technology", "science", "sports"];
const weatherLabels = { 0: ["صاف", "☀"], 1: ["عمدتاً صاف", "🌤"], 2: ["نیمه‌ابری", "⛅"], 3: ["ابری", "☁"], 45: ["مه‌آلود", "〰"], 48: ["مه‌آلود", "〰"], 51: ["نم‌نم باران", "🌦"], 53: ["باران ریز", "🌦"], 55: ["باران ریز", "🌧"], 61: ["باران سبک", "🌦"], 63: ["باران", "🌧"], 65: ["باران شدید", "🌧"], 71: ["برف سبک", "🌨"], 73: ["برف", "❄"], 75: ["برف شدید", "❄"], 80: ["رگبار پراکنده", "🌦"], 81: ["رگبار", "🌧"], 82: ["رگبار شدید", "🌧"], 95: ["رعدوبرق", "⛈"], 96: ["رعدوبرق و تگرگ", "⛈"], 99: ["رعدوبرق شدید", "⛈"] };
const safeText = (value) => String(value ?? "");
function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("bentech-theme", theme);
  $("#themeGlyph").textContent = theme === "dark" ? "☼" : "☾";
  $("#themeToggle").setAttribute("aria-label", theme === "dark" ? "فعال‌کردن پوسته روشن" : "فعال‌کردن پوسته تاریک");
}
function initTheme() {
  const saved = localStorage.getItem("bentech-theme");
  setTheme(saved || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"));
}
function updateClock() {
  const now = new Date();
  $("#clock").textContent = new Intl.DateTimeFormat("fa-IR", { hour: "2-digit", minute: "2-digit" }).format(now);
  $("#todayLabel").textContent = new Intl.DateTimeFormat("fa-IR", { weekday: "long", day: "numeric", month: "long" }).format(now);
  $("#year").textContent = new Intl.DateTimeFormat("fa-IR", { year: "numeric" }).format(now);
}
function formatDate(value) {
  if (!value) return "تازه";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "تازه" : new Intl.DateTimeFormat("fa-IR", { dateStyle: "medium" }).format(date);
}
function renderNews() {
  const query = $("#newsSearch").value.trim().toLocaleLowerCase("fa");
  const filtered = state.items.filter(item => !query || safeText(item.title).toLocaleLowerCase("fa").includes(query) || safeText(item.source).toLocaleLowerCase("fa").includes(query));
  $("#newsCount").textContent = filtered.length ? `${filtered.length.toLocaleString("fa-IR")} خبر` : "";
  $("#clearSearch").hidden = !query;
  const grid = $("#newsGrid");
  if (!filtered.length) {
    grid.innerHTML = `<div class="empty-state">${query ? "نتیجه‌ای برای این عبارت پیدا نشد." : "در این دسته فعلاً خبری برای نمایش وجود ندارد."}</div>`;
    return;
  }
  grid.innerHTML = filtered.map((item, index) => {
    const url = safeText(item.url);
    const title = safeText(item.title);
    const source = safeText(item.source || "منبع خبری");
    const published = formatDate(item.published);
    return `<article class="news-card" style="animation-delay:${Math.min(index * 35, 245)}ms"><h3><a href="${escapeAttribute(url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(title)}</a></h3><footer class="news-card-footer"><span class="news-source" title="${escapeAttribute(source)}">${escapeHTML(source)}</span><span>${escapeHTML(published)}</span><span class="news-actions"><button class="news-action" type="button" data-share="${index}" aria-label="اشتراک‌گذاری خبر: ${escapeAttribute(title)}" title="اشتراک‌گذاری">↗</button></span></footer></article>`;
  }).join("");
  $$(".news-action", grid).forEach(button => button.addEventListener("click", () => shareNews(filtered[Number(button.dataset.share)])));
}
function escapeHTML(value) { return safeText(value).replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]); }
function escapeAttribute(value) { return escapeHTML(value).replace(/\x60/g, "&#96;"); }
async function shareNews(item) {
  if (!item) return;
  const payload = { title: safeText(item.title), text: safeText(item.title), url: safeText(item.url) };
  try {
    if (navigator.share) await navigator.share(payload);
    else if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(`${payload.title}\n${payload.url}`);
      $("#newsStatus").textContent = "پیوند خبر کپی شد.";
    } else {
      window.open(`https://t.me/share/url?url=${encodeURIComponent(payload.url)}&text=${encodeURIComponent(payload.title)}`, "_blank", "noopener");
    }
  } catch (error) { if (error.name !== "AbortError") $("#newsStatus").textContent = "اشتراک‌گذاری در دسترس نیست."; }
}
async function loadNews(topic = state.topic) {
  state.topic = topic;
  const grid = $("#newsGrid");
  $("#newsStatus").textContent = "در حال دریافت خبرها…";
  grid.innerHTML = Array.from({ length: 6 }, () => '<div class="news-skeleton" aria-hidden="true"></div>').join("");
  $$(".tab").forEach(tab => { const selected = tab.dataset.topic === topic; tab.classList.toggle("active", selected); tab.setAttribute("aria-selected", String(selected)); });
  try {
    const response = await fetch(`/api/news?topic=${encodeURIComponent(topic)}&limit=18`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "دریافت خبرها ناموفق بود.");
    state.items = Array.isArray(data.items) ? data.items : [];
    $("#newsStatus").textContent = state.items.length ? "خبرهای تازه از منابع خبری" : "در این دسته خبری پیدا نشد.";
    renderNews();
  } catch (error) {
    state.items = [];
    $("#newsStatus").textContent = error.message || "اتصال به منبع خبر برقرار نشد.";
    grid.innerHTML = '<div class="empty-state">دریافت خبرها با مشکل روبه‌رو شد. اتصال اینترنت را بررسی و دوباره تلاش کن.</div>';
    $("#newsCount").textContent = "";
  }
}
function getFavorites() {
  try { return JSON.parse(localStorage.getItem("bentech-favorite-cities") || "[]").filter(city => typeof city === "string"); }
  catch { return []; }
}
function renderFavorites() {
  const container = $("#favoriteCities");
  container.innerHTML = getFavorites().map(city => `<button class="favorite-city" type="button" data-city="${escapeAttribute(city)}">${escapeHTML(city)}</button>`).join("");
  $$(".favorite-city", container).forEach(button => button.addEventListener("click", () => loadWeather(button.dataset.city)));
}
function saveFavorite() {
  const favorites = getFavorites();
  if (favorites.includes(state.city)) { $("#weatherStatus").textContent = "این شهر قبلاً ذخیره شده است."; return; }
  favorites.unshift(state.city);
  localStorage.setItem("bentech-favorite-cities", JSON.stringify(favorites.slice(0, 5)));
  renderFavorites();
  $("#weatherStatus").textContent = "شهر به فهرست علاقه‌مندی‌ها اضافه شد.";
}
function drawForecast(forecast) {
  const host = $("#forecastChart");
  if (!Array.isArray(forecast) || !forecast.length) { host.innerHTML = '<div class="chart-loading">پیش‌بینی در دسترس نیست.</div>'; return; }
  const width = 480, height = 190, pad = { top: 20, right: 24, bottom: 30, left: 24 };
  const values = forecast.flatMap(day => [Number(day.high), Number(day.low)]).filter(Number.isFinite);
  if (!values.length) { host.innerHTML = '<div class="chart-loading">داده کافی برای رسم نمودار وجود ندارد.</div>'; return; }
  const min = Math.min(...values) - 3, max = Math.max(...values) + 3;
  const x = index => pad.left + index * ((width - pad.left - pad.right) / Math.max(forecast.length - 1, 1));
  const y = value => pad.top + (max - value) * ((height - pad.top - pad.bottom) / Math.max(max - min, 1));
  const line = key => forecast.map((day, i) => `${i ? "L" : "M"} ${x(i)} ${y(Number(day[key]))}`).join(" ");
  const days = forecast.map(day => new Intl.DateTimeFormat("fa-IR", { weekday: "short" }).format(new Date(day.date + "T12:00:00")));
  const gridLines = [0, 1, 2].map(i => { const val = min + (max - min) * i / 2; return `<line x1="${pad.left}" y1="${y(val)}" x2="${width-pad.right}" y2="${y(val)}" stroke="var(--line)" stroke-dasharray="3 5"/><text x="${width-pad.right}" y="${y(val)-6}" text-anchor="end" fill="var(--muted-2)" font-size="10">${Math.round(val)}°</text>`; }).join("");
  const points = key => forecast.map((day, i) => `<circle cx="${x(i)}" cy="${y(Number(day[key]))}" r="4" fill="var(--surface)" stroke="${key === "high" ? "var(--gold)" : "var(--mint)"}" stroke-width="2"/><text x="${x(i)}" y="${y(Number(day[key])) + (key === "high" ? -12 : 19)}" text-anchor="middle" fill="var(--text)" font-size="11">${Math.round(Number(day[key]))}°</text>`).join("");
  const labels = days.map((day, i) => `<text x="${x(i)}" y="${height-4}" text-anchor="middle" fill="var(--muted)" font-size="10">${day}</text>`).join("");
  host.innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="نمودار پیش‌بینی دمای سه روز آینده"><title>پیش‌بینی دمای سه روز آینده</title>${gridLines}<path d="${line("high")}" fill="none" stroke="var(--gold)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><path d="${line("low")}" fill="none" stroke="var(--mint)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>${points("high")}${points("low")}${labels}</svg>`;
}
async function loadWeather(city) {
  const name = safeText(city).trim();
  if (name.length < 2) { $("#weatherStatus").textContent = "نام شهر باید حداقل دو حرف داشته باشد."; return; }
  const requestId = ++state.requestId;
  $("#weatherStatus").textContent = "در حال دریافت اطلاعات هواشناسی…";
  $("#forecastChart").innerHTML = '<div class="chart-loading">در حال دریافت پیش‌بینی…</div>';
  try {
    const response = await fetch(`/api/weather?city=${encodeURIComponent(name)}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "هواشناسی دریافت نشد.");
    if (requestId !== state.requestId) return;
    state.city = data.city || name;
    state.weather = data;
    const [condition, icon] = weatherLabels[data.weather_code] || [data.condition || "نامشخص", "◌"];
    $("#weatherCity").textContent = data.city;
    $("#weatherCountry").textContent = data.country;
    $("#temperature").textContent = data.temperature ?? "--";
    $("#feelsLike").textContent = data.feels_like ?? "--";
    $("#condition").textContent = condition || data.condition;
    $("#weatherIcon").textContent = icon;
    $("#humidity").textContent = (data.humidity ?? "--") + "%";
    $("#wind").textContent = (data.wind ?? "--") + " km/h";
    $("#high").textContent = data.high ?? "--";
    $("#low").textContent = data.low ?? "--";
    $("#weatherStatus").textContent = "آخرین دریافت: " + (data.updated_at || "اکنون") + " · منبع: Open-Meteo";
    $("#cityInput").value = state.city;
    drawForecast(data.forecast);
  } catch (error) {
    if (requestId !== state.requestId) return;
    $("#weatherStatus").textContent = error.message || "سرویس هواشناسی موقتاً پاسخ‌گو نیست.";
    $("#forecastChart").innerHTML = '<div class="chart-loading">پیش‌بینی فعلاً در دسترس نیست.</div>';
  }
}
function initNavigation() {
  $("#menuToggle").addEventListener("click", () => {
    const open = $("#menuToggle").getAttribute("aria-expanded") === "true";
    $("#menuToggle").setAttribute("aria-expanded", String(!open));
    $("#mobileNav").hidden = open;
  });
  $$("#mobileNav a").forEach(link => link.addEventListener("click", () => { $("#mobileNav").hidden = true; $("#menuToggle").setAttribute("aria-expanded", "false"); }));
  document.addEventListener("keydown", event => {
    if (event.key === "/" && !["INPUT", "TEXTAREA"].includes(document.activeElement.tagName)) { event.preventDefault(); $("#newsSearch").focus(); }
    if (event.key === "Escape") { $("#newsSearch").blur(); $("#mobileNav").hidden = true; $("#menuToggle").setAttribute("aria-expanded", "false"); }
  });
}
initTheme();
updateClock();
setInterval(updateClock, 30000);
initNavigation();
$("#themeToggle").addEventListener("click", () => setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark"));
$$(".tab").forEach(tab => tab.addEventListener("click", () => loadNews(tab.dataset.topic)));
$("#weatherForm").addEventListener("submit", event => { event.preventDefault(); loadWeather($("#cityInput").value); });
$("#saveCity").addEventListener("click", saveFavorite);
$("#refreshNews").addEventListener("click", () => loadNews());
$("#newsSearch").addEventListener("input", () => { clearTimeout(state.searchTimer); state.searchTimer = setTimeout(renderNews, 140); });
$("#clearSearch").addEventListener("click", () => { $("#newsSearch").value = ""; renderNews(); $("#newsSearch").focus(); });
$("#refreshNews").addEventListener("click", () => loadNews());
renderFavorites();
loadNews();
loadWeather("تهران");

const $ = (selector) => document.querySelector(selector);
const newsGrid = $("#newsGrid");
let activeTopic = "iran";

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}
function updateClock() {
  const now = new Date();
  $("#clock").textContent = new Intl.DateTimeFormat("fa-IR", {hour:"2-digit", minute:"2-digit"}).format(now);
  $("#todayLabel").textContent = new Intl.DateTimeFormat("fa-IR", {weekday:"long", day:"numeric", month:"long"}).format(now);
  $("#year").textContent = new Intl.DateTimeFormat("fa-IR", {year:"numeric"}).format(now);
}
function formatDate(value) {
  if (!value) return "تازه";
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? "تازه" : new Intl.DateTimeFormat("fa-IR", {dateStyle:"short"}).format(parsed);
}
async function loadNews(topic = activeTopic) {
  activeTopic = topic;
  $("#newsStatus").textContent = "در حال دریافت خبرها…";
  newsGrid.innerHTML = Array.from({length:6}, () => '<div class="news-card skeleton"></div>').join("");
  try {
    const response = await fetch(`/api/news?topic=${encodeURIComponent(topic)}&limit=12`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "دریافت خبرها ناموفق بود.");
    $("#newsStatus").textContent = data.count ? `${data.count} خبر دریافت شد` : "در این دسته خبری پیدا نشد.";
    newsGrid.innerHTML = data.items.length ? data.items.map(item => `
      <article class="news-card">
        <a href="${escapeHTML(item.url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(item.title)}</a>
        <footer><span class="source">${escapeHTML(item.source)}</span><span>${escapeHTML(formatDate(item.published))}</span></footer>
      </article>`).join("") : '<div class="empty-state">در حال حاضر خبری برای نمایش وجود ندارد.</div>';
  } catch (error) {
    $("#newsStatus").textContent = error.message;
    newsGrid.innerHTML = '<div class="empty-state">اتصال به منبع خبر برقرار نشد. کمی بعد دوباره تلاش کن.</div>';
  }
}
async function loadWeather(city) {
  const status = $("#weatherStatus");
  status.textContent = "در حال دریافت اطلاعات…";
  try {
    const response = await fetch(`/api/weather?city=${encodeURIComponent(city)}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "هواشناسی دریافت نشد.");
    $("#weatherCity").textContent = data.city;
    $("#weatherCountry").textContent = data.country;
    $("#temperature").textContent = data.temperature ?? "--";
    $("#feelsLike").textContent = data.feels_like ?? "--";
    $("#condition").textContent = data.condition;
    $("#humidity").textContent = (data.humidity ?? "--") + "%";
    $("#wind").textContent = (data.wind ?? "--") + " km/h";
    $("#high").textContent = data.high ?? "--";
    $("#low").textContent = data.low ?? "--";
    status.textContent = "آخرین دریافت: " + (data.updated_at || "اکنون") + " · منبع: Open-Meteo";
  } catch (error) {
    status.textContent = error.message;
  }
}
document.querySelectorAll(".tab").forEach(button => button.addEventListener("click", () => {
  document.querySelectorAll(".tab").forEach(tab => {
    const selected = tab === button;
    tab.classList.toggle("active", selected);
    tab.setAttribute("aria-selected", String(selected));
  });
  loadNews(button.dataset.topic);
}));
$("#weatherForm").addEventListener("submit", event => {
  event.preventDefault();
  const city = $("#cityInput").value.trim();
  if (city.length >= 2) loadWeather(city);
});
$("#refreshNews").addEventListener("click", () => loadNews());
$("#refreshAll").addEventListener("click", () => {
  loadNews();
  loadWeather($("#weatherCity").textContent || "تهران");
});
updateClock();
setInterval(updateClock, 30000);
loadNews();
loadWeather("تهران");

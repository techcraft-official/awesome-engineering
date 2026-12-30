// The generated anchors work even when storage or JavaScript is unavailable.
const vi = lang === "vi";
const theme = document.getElementById("btn-theme");
const root = document.documentElement;
function paintTheme() {
  theme.textContent = root.dataset.theme === "light" ? "☾" : "☼";
}
function remember(key, value) {
  try { localStorage.setItem(key, value); } catch {}
}
theme.hidden = false;
paintTheme();
theme.onclick = () => {
  root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
  remember("tc_theme", root.dataset.theme);
  paintTheme();
};
for (const a of document.querySelectorAll(".path-lang a")) {
  a.onclick = () => remember("tc_lang", a.hreflang);
}

function list(key) {
  try {
    const data = JSON.parse(localStorage.getItem("tc_" + key));
    return Array.isArray(data) ? data : [];
  } catch { return []; }
}
function resume() {
  const done = new Set(list("done"));
  const recent = list("recent");
  for (const card of document.querySelectorAll(".path-tile")) {
    const main = card.querySelector(".path-main");
    const steps = [...card.querySelectorAll(".step")];
    const pending = steps.filter(step => !done.has(step.dataset.slug));
    const last = recent.find(slug => pending.some(step => step.dataset.slug === slug));
    const next = pending.find(step => step.dataset.slug === last) || pending[0] || steps[0];
    const count = steps.length - pending.length;
    const action = !pending.length ? (vi ? "Ôn lại" : "Review")
      : last || count ? (vi ? "Học tiếp" : "Continue") : (vi ? "Bắt đầu" : "Start");
    main.href = next.href;
    main.querySelector("small").textContent = next.querySelector("b").textContent;
    main.querySelector(".path-go").textContent =
      action + " · " + (vi ? "Bài " : "Lesson ") + (steps.indexOf(next) + 1) + " →";
    steps.forEach((step, i) => {
      step.querySelector("span").textContent = done.has(step.dataset.slug) ? "✓" : String(i + 1).padStart(2, "0");
    });
    const status = card.querySelector("summary");
    if (status) {
      status.textContent = count ? (vi ? "Đã học " : "Completed ") + count + "/" + steps.length
        : (vi ? "Xem " + steps.length + " bài" : "View " + steps.length + " lessons");
    }
  }
}
resume();
window.addEventListener("pageshow", resume);
window.addEventListener("storage", event => {
  if (!event.key || ["tc_done", "tc_recent"].includes(event.key)) resume();
});
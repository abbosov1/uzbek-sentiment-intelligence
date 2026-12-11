"use strict";

const labels = {
  uzedsa: [
    ["POS", 134377, "--pos"],
    ["NEG", 67597, "--neg"],
    ["NEU", 98382, "--neu"],
    ["MIX", 4008, "--mix"],
  ],
  uzum: [
    ["excellent", 252538, "--pos"],
    ["good", 18337, "--pos"],
    ["fair", 15801, "--neu"],
    ["poor", 12927, "--neg"],
    ["very poor", 52548, "--neg"],
  ],
};
const domains = {
  general: 198438,
  personal: 34071,
  news: 28858,
  tech: 10956,
  med: 7455,
  edu: 7163,
  transport: 6505,
  service: 5911,
  marketing: 5007,
};
const models = [
  "Majority baseline",
  "TF-IDF + Logistic Regression",
  "TF-IDF + Linear SVM",
  "TahrirchiBERT",
  "XLM-RoBERTa",
  "mBERT",
];
const el = (id) => document.getElementById(id);
const number = (value) => new Intl.NumberFormat("fr-FR").format(value);

function distribution() {
  const rows = labels[el("source").value];
  const total = rows.reduce((sum, row) => sum + row[1], 0);
  el("distribution").innerHTML = rows
    .map(([label, count, color]) => {
      const share = (count * 100) / total;
      return (
        '<div class="barrow"><div class="barline"><span>' +
        label +
        "</span><b>" +
        number(count) +
        " · " +
        number(+share.toFixed(1)) +
        '%</b></div><div class="track" aria-hidden="true"><i style="width:' +
        share +
        "%;background:var(" +
        color +
        ')"></i></div></div>'
      );
    })
    .join("");
}
function menu(open) {
  el("sidebar").classList.toggle("open", open);
  el("menu").setAttribute("aria-expanded", String(open));
}
function route(focus) {
  const sections = [...document.querySelectorAll("main > section")];
  const current =
    sections.find((node) => "#" + node.id === location.hash) || el("datasets");
  sections.forEach((node) => (node.hidden = node !== current));
  document.querySelectorAll("aside a").forEach((link) => {
    if (link.hash === "#" + current.id)
      link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  const title = current.querySelector("h1").textContent;
  el("breadcrumb").textContent = title;
  document.title = title + " · Uzbek Sentiment Intelligence";
  menu(false);
  window.scrollTo(0, 0);
  if (focus) el("content").focus();
}
function theme(dark) {
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  el("theme").setAttribute("aria-pressed", String(dark));
}
function toggleTheme() {
  theme(document.documentElement.dataset.theme !== "dark");
}
el("theme").onclick = toggleTheme;
el("settingsTheme").onclick = toggleTheme;
el("menu").onclick = () => menu(!el("sidebar").classList.contains("open"));
el("sidebar").onclick = (event) => {
  if (event.target.closest("a")) menu(false);
};
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && el("sidebar").classList.contains("open")) {
    menu(false);
    el("menu").focus();
  }
});
el("source").onchange = distribution;
el("review").oninput = () => {
  el("count").textContent = number(el("review").value.length) + " / 5 000";
};
el("clear").onclick = () => {
  el("review").value = "";
  el("review").oninput();
  el("review").focus();
};
el("authmode").onchange = () => {
  el("confirm").hidden = el("authmode").selectedIndex === 0;
};
el("domainRows").innerHTML = Object.entries(domains)
  .map(
    ([domain, count]) =>
      "<tr><th>" +
      domain +
      "</th><td>" +
      number(count) +
      "</td><td>" +
      number(+((count * 100) / 304364).toFixed(1)) +
      "%</td></tr>",
  )
  .join("");
el("experiments").innerHTML = models
  .map(
    (model, i) =>
      "<tr><th>" +
      model +
      "</th><td>EXP-00" +
      (i + 1) +
      "</td><td>O‘lchanmagan</td></tr>",
  )
  .join("");
window.addEventListener("hashchange", () => route(true));
theme(window.matchMedia("(prefers-color-scheme: dark)").matches);
distribution();
route(false);

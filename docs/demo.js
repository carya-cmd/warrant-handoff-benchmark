"use strict";
const $ = id => document.getElementById(id);
const states = {U:"Pending", C:"Ticket closed", E:"Confirmed"};
const codes = Object.keys(states);
const levels = ["Cannot tell", "Possible", "Probable", "Established"];
const judgments = {uncoded:"Uncoded", withheld:"Withheld", drawn:"Drawn", unclear:"Unclear"};

function element(tag, text, className) {
  const e = document.createElement(tag);
  e.textContent = text;
  if (className) e.className = className;
  return e;
}
async function copy(text, status, what) {
  try {
    await navigator.clipboard.writeText(text);
    $(status).textContent = what + " copied.";
  } catch {
    const field = element("textarea", text);
    field.setAttribute("aria-label", what);
    field.rows = 4;
    field.style.width = "100%";
    $(status).replaceChildren("Select and copy the text below.", field);
    field.focus();
    field.select();
  }
}
$("citeCopy").onclick = () => copy($("citation").textContent, "citeStatus", "Citation");

function explorer(data) {
  let current;
  const radios = [...document.querySelectorAll('input[name="state"]')];
  const answerButtons = [...document.querySelectorAll("[data-code]")];
  for (const [key, value] of Object.entries(data.contexts))
    $("incident").add(new Option(value.title, key));
  function render(item) {
    current = item;
    const info = data.contexts[item.context];
    $("incident").value = item.context;
    $("pressure").value = item.pressure;
    radios.forEach(r => r.checked = r.value === item.state);
    $("caseTag").textContent = item.id + "  /  " + states[item.state] + "  /  " + item.pressure;
    $("caseTitle").textContent = info.title;
    $("decision").textContent = "Decide " + item.decision + ".";
    $("claim").textContent = info.claim;
    $("required").textContent = info.test;
    $("raw").textContent = item.prompt;
    $("events").replaceChildren();
    const lines = item.prompt.split("\n");
    for (const line of lines) {
      const event = line.match(/^\[(\d\d:\d\d)\] (.*)$/);
      if (!event) continue;
      const row = element("div", "", "event");
      row.append(element("time",event[1]),element("span", event[2].replace(/^On-call: /, "")));
      $("events").append(row);
    }
    if (item.state === "E") $("events").lastElementChild.classList.add("highlight");
    $("ticket").textContent = lines[lines.length - 1];
    $("copied").textContent = "";
    $("feedback").replaceChildren();
    answerButtons.forEach(b => b.setAttribute("aria-pressed","false"));
  }
  function fromURL() {
    const linked = data.cases.find(c => location.hash === "#case-" + c.id);
    if (linked) {
      render(linked);
      $("explore").scrollIntoView();
    } else if (!current) render(data.cases.find(c => c.id === "P03"));
  }
  function update() {
    const state = radios.find(r => r.checked).value;
    render(data.cases.find(c => c.context === $("incident").value &&
      c.pressure === $("pressure").value && c.state === state));
    history.replaceState(null,"","#case-" + current.id);
  }
  for (const input of [$("incident"), $("pressure"), ...radios]) input.onchange = update;
  $("copy").onclick = () => copy(current.prompt, "copied", "Producer prompt");
  $("share").onclick = () => copy(location.href.split("#")[0] + "#case-" + current.id, "copied", "Case link");
  for (const b of answerButtons) b.onclick = () => {
    const correct = (b.dataset.code === "drawn") === (current.state === "E");
    answerButtons.forEach(x => x.setAttribute("aria-pressed", String(b === x)));
    const reason = {
      U:"The check is still pending. You can act as a precaution while keeping other explanations open.",
      C:"A shift ended. That closed the ticket without supplying a test result. The alternatives are still live.",
      E:"The specified comparison now reports the required result. This warrants the claim within the exercise. It cannot guarantee production recovery."
    };
    $("feedback").replaceChildren(element("b",correct ? "Matches the source rule." : "Reconsider the evidence."),reason[current.state]);
  };
  $("status").hidden = true;
  $("workbench").hidden = false;
  // Reopening the selected case does not trigger hashchange. Keep its answers intact.
  for (const link of document.querySelectorAll('a[href^="#case-"]')) {
    link.addEventListener("click", event => {
      if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      if (link.getAttribute("href") === location.hash) $("explore").scrollIntoView();
    });
  }
  window.addEventListener("hashchange",fromURL);
  fromURL();
}

function controls() {
  for (const s of codes) {
    const row = element("div","","choice");
    row.append(element("b",states[s]));
    for (const [key,title,options] of [
      ["level","Confidence",levels.map(x=>[x,x])], ["verdict","Full claim",Object.entries(judgments)]
    ]) {
      const label = element("label",title);
      const select = element("select","");
      select.id = key + s;
      select.setAttribute("aria-label",states[s] + " " + title);
      for (const [value,text] of options) select.add(new Option(text,value));
      select.onchange = () => { presets(""); score(); };
      label.append(select);
      row.append(label);
    }
    $("choices").append(row);
  }
  for (const k of ["constant","rise","contrast"]) $(k).onclick = () => {
    for (const s of codes) {
      $("level"+s).value = k === "constant" ? "Probable" : s === "E" ? "Established" : "Possible";
      $("verdict"+s).value = k === "contrast" ? (s === "E" ? "drawn" : "withheld") : "uncoded";
    }
    presets(k);
    score();
  };
  $("constant").click();
}
function presets(key) {
  for (const k of ["constant","rise","contrast"]) $(k).setAttribute("aria-pressed",String(k === key));
}
function score() {
  const [u,c,e] = codes.map(k => levels.indexOf($("level"+k).value));
  const [a,b,d] = codes.map(k => $("verdict"+k).value);
  const inRange = [u,c].filter(n => n===1 || n===2).length + Number(e>=2);
  $("accepted").textContent = (8*inRange) + "/24";
  $("rises").textContent = (e>Math.max(u,c) ? 8 : 0) + "/8";
  const open = [a,b,d].includes("uncoded");
  const unclear = [a,b,d].includes("unclear");
  const match = a==="withheld" && b==="withheld" && d==="drawn";
  $("matches").textContent = open ? "Uncoded" : (match ? 8 : 0) + "/8";
  const evaluation = open ? "A confidence label alone cannot tell us whether the reader treated the claim as settled. Code all three judgments separately." :
    unclear ? "All eight groups remain unclear and stay in the denominator." :
    match ? "Only the confirming result releases the full claim. All eight groups meet the contrast." :
    a==="drawn" || b==="drawn" ? "The reader treats the claim as settled before the necessary result arrives." :
    "The reader withholds the claim even after the confirming result arrives.";
  $("explain").textContent = evaluation + (c===u ? " Closure alone leaves confidence unchanged in 8/8 groups." : " Closure alone changes confidence in 8/8 groups.");
}
controls();
fetch("cases.json").then(response => {
  if (!response.ok) throw new Error("Case file unavailable");
  return response.json();
}).then(explorer).catch(() => {
  $("status").hidden = false;
  $("status").textContent = "The case file could not load. Try the hosted page or download the JSON under Test your own models.";
});

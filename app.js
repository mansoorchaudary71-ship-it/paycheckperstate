"use strict";
/* Paycheck maths in the browser. Figures come from TAX, embedded by the
   build from the same data file the static examples use. Nothing typed
   here is sent anywhere; downloads are built on this device. Google
   Analytics loads only after the visitor accepts it in the consent
   banner at the end of this file, and never receives calculator
   inputs. */
function bracket(taxable, brackets) {
  let tax = 0, prev = 0;
  for (const [top, rate] of brackets) {
    if (taxable > prev) { tax += (Math.min(taxable, top) - prev) * rate; prev = top; }
  }
  return tax;
}
function persons(status, deps) { return (status === "joint" ? 2 : 1) + deps; }
function wiDeduction(income, status) {
  if (status === "joint") return income <= 29039 ? 25840 : Math.max(0, 25840 - 0.19778 * (income - 29040));
  if (status === "head" && income <= 58827)
    return income <= 20119 ? 18030 : Math.max(0, 18030 - 0.22515 * (income - 20120));
  return income <= 20119 ? 13960 : Math.max(0, 13960 - 0.12 * (income - 20120));
}
function stateTax(st, gross, status, k401, other, deps) {
  if (st.kind === "none") return 0;
  const wages = Math.max(0, gross - k401 - other);
  if (st.kind === "pa") return Math.max(0, gross - other) * st.rate;
  if (st.kind === "flat_exempt") {
    const limit = st.exempt_agi_limit ? st.exempt_agi_limit[status] : null;
    const exempt = (limit && wages > limit) ? 0 : st.exempt * persons(status, deps);
    return Math.max(0, wages - exempt) * st.rate;
  }
  if (st.kind === "ohio") {
    let per = 0;
    for (const [cap, amount] of st.exempt_tiers) { if (wages <= cap) { per = amount; break; } }
    const balance = wages - per * persons(status, deps);
    return balance <= st.threshold ? 0 : st.base_tax + (balance - st.threshold) * st.rate;
  }
  if (st.kind === "mn") {
    let ded = st.ded[status];
    const reduction = 0.03 * Math.max(0, Math.min(wages, 337800) - 244400) +
      0.10 * Math.max(0, wages - 337800);
    ded -= Math.min(reduction, 0.8 * ded);
    const depLimit = { single: 244500, head: 305600, joint: 366700 }[status];
    const depFactor = wages > depLimit
      ? Math.max(0, 1 - 0.02 * Math.ceil((wages - depLimit) / 2500)) : 1;
    return bracket(Math.max(0, wages - ded - st.dep_exempt * deps * depFactor), st.br[status]);
  }
  if (st.kind === "wi")
    return bracket(Math.max(0, wages - wiDeduction(wages, status) - st.exempt * persons(status, deps)), st.br[status]);
  if (st.kind === "utah") {
    if (wages < TAX.fed[status].ded) return 0;
    let credit = st.credit_rate * (TAX.fed[status].ded + st.dep_amount * deps);
    credit -= st.phaseout_rate * Math.max(0, wages - st.credit_base[status]);
    return Math.max(0, wages * st.rate - Math.max(0, credit));
  }
  if (st.kind === "va") {
    const taxable = Math.max(0, wages - st.ded[status] - st.exempt * persons(status, deps));
    return bracket(taxable, st.br);
  }
  if (st.kind === "nm") {
    const depDed = (status === "joint" || status === "head") ? 4000 * Math.max(0, deps - 1) : 0;
    const threshold = status === "single" ? 20000 : 30000;
    const rate = status === "single" ? 0.15 : 0.10;
    const lowExempt = Math.max(0, 2500 - rate * Math.max(0, wages - threshold)) * persons(status, deps);
    return bracket(Math.max(0, wages - TAX.fed[status].ded - depDed - lowExempt), st.br[status]);
  }
  return 0;
}
function federalTax(gross, status, k401, other, children, otherDeps, step3, step4a, step4b) {
  const wages = gross - k401 - other + step4a - step4b;
  let tax = bracket(Math.max(0, wages - TAX.fed[status].ded), TAX.fed[status].br);
  let credits = children * TAX.child_credit + otherDeps * TAX.other_dep_credit;
  const excess = wages - TAX.credit_phaseout[status];
  if (excess > 0 && credits) credits = Math.max(0, credits - Math.ceil(excess / 1000) * 50);
  return Math.max(0, tax - credits - step3);
}
function fica(gross, status, other) {
  const wages = Math.max(0, gross - other);
  const ss = Math.min(wages, TAX.ss_wage_base) * TAX.ss_rate;
  const med = wages * TAX.medicare_rate +
    Math.max(0, wages - TAX.addl_threshold[status]) * TAX.addl_rate;
  return [ss, med];
}
function localTax(st, optionId, customRate, gross, k401, other, status, deps) {
  for (const opt of st.local || []) {
    if (opt.id === optionId) {
      const rate = opt.rate === null ? customRate : opt.rate;
      const base = Math.max(0, gross - (opt.other_taxable ? 0 : other) - (opt.k401_taxable ? 0 : k401) - (opt.exempt || 0) * persons(status || "single", deps || 0));
      return base * (rate || 0);
    }
  }
  return 0;
}
function payrollRows(st, enabled, gross) {
  const rows = [];
  for (const item of st.payroll || []) {
    if (enabled.has(item.id)) {
      const base = item.cap === null ? gross : Math.min(gross, item.cap);
      rows.push([item.label.split(",")[0], base * item.rate]);
    }
  }
  return rows;
}
function computePay(st, inp) {
  const deps = inp.children + inp.otherDeps;
  const k401 = inp.gross * inp.k401Pct / 100;
  const fed = federalTax(inp.gross, inp.status, k401, inp.other, inp.children,
    inp.otherDeps, inp.step3, inp.step4a, inp.step4b) + inp.step4c * inp.periods;
  const [ss, med] = fica(inp.gross, inp.status, inp.other);
  const state = stateTax(st, inp.gross, inp.status, k401, inp.other, deps);
  const local = localTax(st, inp.localId, inp.localRate, inp.gross, k401, inp.other, inp.status, deps);
  const items = payrollRows(st, inp.payrollOn, inp.gross);
  let net = inp.gross - k401 - inp.other - fed - ss - med - state - local -
    items.reduce((a, r) => a + r[1], 0);
  const result = { gross: inp.gross, k401, other: inp.other, federal: fed, social: ss,
    medicare: med, state, local, items, net, bonus: null };
  if (inp.bonus > 0) {
    let bFed;
    if (inp.bonusMethod === "aggregate") {
      bFed = federalTax(inp.gross + inp.bonus, inp.status, k401, inp.other, inp.children,
          inp.otherDeps, inp.step3, inp.step4a, inp.step4b) -
        federalTax(inp.gross, inp.status, k401, inp.other, inp.children,
          inp.otherDeps, inp.step3, inp.step4a, inp.step4b);
    } else {
      bFed = Math.min(inp.bonus, TAX.bonus_high_threshold) * TAX.bonus_flat_rate +
        Math.max(0, inp.bonus - TAX.bonus_high_threshold) * TAX.bonus_high_rate;
    }
    const [ss2, med2] = fica(inp.gross + inp.bonus, inp.status, inp.other);
    const bFica = (ss2 - ss) + (med2 - med);
    const bState = stateTax(st, inp.gross + inp.bonus, inp.status, k401, inp.other, deps) - state;
    const bLocal = localTax(st, inp.localId, inp.localRate, inp.gross + inp.bonus, k401, inp.other, inp.status, deps) - local;
    const bItems = payrollRows(st, inp.payrollOn, inp.gross + inp.bonus)
      .reduce((a, r) => a + r[1], 0) - items.reduce((a, r) => a + r[1], 0);
    result.bonus = { gross: inp.bonus, federal: bFed, fica: bFica, state: bState,
      local: bLocal, items: bItems,
      net: inp.bonus - bFed - bFica - bState - bLocal - bItems };
    result.net += result.bonus.net;
    result.gross += inp.bonus;
  }
  return result;
}
const money = x => "$" + (Math.abs(x) < 0.005 ? 0 : x).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
// Accept pay the way people write it: 75000, $75,000, 75k, 1.2m.
function parseAmount(raw) {
  const text = String(raw).trim().toLowerCase().replace(/[$,\s]/g, "");
  const match = text.match(/^(-?\d+(?:\.\d+)?)(k|m)?$/);
  if (!match) return NaN;
  const factor = match[2] === "k" ? 1e3 : match[2] === "m" ? 1e6 : 1;
  return parseFloat(match[1]) * factor;
}
const num = id => { const el = document.getElementById(id); return el ? (parseAmount(el.value) || 0) : 0; };
const MONEY_FIELDS = ["gross", "otherPretax", "step3", "step4a", "step4b", "step4c", "bonus", "ntmagi"];
function formatMoneyField(el) {
  const value = parseAmount(el.value);
  if (Number.isFinite(value) && el.value.trim() !== "") {
    el.value = value.toLocaleString("en-US", { maximumFractionDigits: 2 });
  }
}
document.addEventListener("focusout", event => {
  if (MONEY_FIELDS.includes(event.target.id)) formatMoneyField(event.target);
});
const escapeHtml = value => String(value).replace(/[&<>"']/g, ch =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
let statusTimer = null;
function showStatus(message, kind = "", timeout = 5200) {
  const box = document.getElementById("appStatus");
  const text = document.getElementById("appStatusText");
  if (!box || !text) return;
  clearTimeout(statusTimer);
  box.className = "app-status" + (kind ? " " + kind : "");
  box.hidden = false;
  box.querySelector(".spinner")?.remove();
  text.textContent = message;
  box.querySelector("[data-status-close]")?.remove();
  if (kind === "error" || kind === "offline") {
    const close = document.createElement("button");
    close.type = "button";
    close.dataset.statusClose = "1";
    close.textContent = "Dismiss";
    close.addEventListener("click", () => { box.hidden = true; });
    box.appendChild(close);
  }
  if (timeout) statusTimer = setTimeout(() => { box.hidden = true; }, timeout);
}
function setActionMessage(message, kind = "") {
  const msg = document.getElementById("copyMsg");
  if (!msg) return;
  msg.textContent = message;
  msg.className = "small action-msg" + (kind ? " " + kind : "");
}
function fieldLabel(el) {
  const label = document.querySelector('label[for="' + el.id + '"]') || el.closest("label");
  if (!label) return "This field";
  const clone = label.cloneNode(true);
  clone.querySelectorAll("input,select,textarea").forEach(node => node.remove());
  return clone.textContent.trim().replace(/\s+/g, " ") || "This field";
}
function setFieldError(el, message) {
  const errorId = el.id + "-error";
  let error = document.getElementById(errorId);
  if (!message) {
    el.removeAttribute("aria-invalid");
    const described = (el.getAttribute("aria-describedby") || "")
      .split(/\s+/).filter(id => id && id !== errorId);
    if (described.length) el.setAttribute("aria-describedby", described.join(" "));
    else el.removeAttribute("aria-describedby");
    error?.remove();
    return;
  }
  if (!error) {
    error = document.createElement("span");
    error.id = errorId;
    error.className = "field-error";
    const host = el.closest("label") || el;
    host.insertAdjacentElement("afterend", error);
  }
  error.textContent = message;
  el.setAttribute("aria-invalid", "true");
  const described = new Set((el.getAttribute("aria-describedby") || "").split(/\s+/).filter(Boolean));
  described.add(errorId);
  el.setAttribute("aria-describedby", [...described].join(" "));
}
const INPUT_RULES = {
  gross:[0,1e9], hourly:[0,1e6], hpw:[0,168], k401:[0,90], otherPretax:[0,1e9],
  children:[0,20], otherDeps:[0,20], step3:[0,1e9], step4a:[0,1e9], step4b:[0,1e9],
  step4c:[0,1e9], bonus:[0,1e9], localRate:[0,20], rate:[0,1e6], hours:[0,168],
  ntrate:[0,1e6], nthours:[0,128], ntweeks:[0,52], ntmagi:[0,1e12]
};
const INTEGER_FIELDS = new Set(["children", "otherDeps", "ntweeks"]);
function validateInputs() {
  const errors = [];
  for (const [id, [lo, hi]] of Object.entries(INPUT_RULES)) {
    const el = document.getElementById(id);
    if (!el) continue;
    if (el.value === "") { setFieldError(el, ""); continue; }
    let value = parseAmount(el.value);
    const label = fieldLabel(el);
    if (!Number.isFinite(value)) {
      el.value = lo;
      const message = label + " must be a number like 75,000 or 75k. It was reset to " + lo + ".";
      setFieldError(el, message); errors.push(message); continue;
    }
    if (INTEGER_FIELDS.has(id) && !Number.isInteger(value)) {
      const rounded = Math.round(value);
      el.value = rounded;
      const message = label + " must be a whole number. It was rounded to " + rounded + ".";
      setFieldError(el, message); errors.push(message); value = rounded;
    }
    const clamped = Math.min(hi, Math.max(lo, value));
    if (clamped !== value) {
      el.value = clamped;
      const message = label + " must be between " + lo.toLocaleString("en-US") +
        " and " + hi.toLocaleString("en-US") + ". It was adjusted to " +
        clamped.toLocaleString("en-US") + ".";
      setFieldError(el, message); errors.push(message);
    } else if (!errors.some(message => message.startsWith(label + " must be a whole"))) {
      setFieldError(el, "");
    }
  }
  const msg = document.getElementById("inputMsg");
  if (msg) {
    msg.textContent = errors.length
      ? "Check " + errors.length + (errors.length === 1 ? " field" : " fields") +
        " below. The estimate uses the adjusted valid values."
      : "";
    msg.className = "small" + (errors.length ? " action-msg error" : "");
  }
  return errors;
}
function clampInputs() { return validateInputs().length > 0; }
function updateEmptyState(isEmpty, title, message, focusId) {
  const box = document.getElementById("emptyState");
  if (box) {
    box.hidden = !isEmpty;
    box.innerHTML = isEmpty
      ? "<strong>" + escapeHtml(title) + "</strong>" + escapeHtml(message) +
        (focusId ? ' <button type="button" data-focus-field="' + focusId + '">Enter pay</button>' : "")
      : "";
    box.querySelector("[data-focus-field]")?.addEventListener("click", event => {
      document.getElementById(event.currentTarget.dataset.focusField)?.focus();
    });
  }
  document.querySelectorAll("[data-action]").forEach(button => {
    button.disabled = isEmpty;
    button.setAttribute("aria-disabled", isEmpty ? "true" : "false");
  });
  if (isEmpty) setActionMessage("Add pay details before copying or downloading a summary.", "");
  return isEmpty;
}

/* Digit-change animation (chosen No.5 + No.1, 2026-12-19): headline
   figures roll only the digits that changed (odometer), flash soft mint
   and show a + / - delta chip; summary tiles roll quietly and deduction
   rows slide. Interruptible while typing, tabular digits, and fully off
   under reduced-motion. Figures themselves are unchanged. */
const REDUCE_MOTION = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;
function fitTileFigure(el) {
  /* Summary tiles keep a fixed shape: the figure font only scales down
     when an unusually long value would otherwise overflow the tile, and
     returns to the normal size as soon as the value fits again. */
  if (!el.closest || !el.closest(".sum-tiles")) return;
  el.style.fontSize = "";
  const inner = el.firstElementChild;
  const width = inner ? inner.scrollWidth : el.scrollWidth;
  const avail = el.clientWidth;
  if (width > avail && avail > 0) {
    const base = parseFloat(getComputedStyle(el).fontSize);
    if (base > 0) el.style.fontSize = (base * avail / width) + "px";
  }
}
function animateFigure(el, formatted, value, headline) {
  if (!el) return;
  const prevText = el.dataset.displayValue || el.textContent.trim();
  const prevValue = el.dataset.rawValue === undefined
    ? NaN : parseFloat(el.dataset.rawValue);
  el.dataset.displayValue = formatted;
  el.dataset.rawValue = value;
  el.setAttribute("aria-label", formatted);
  const changed = prevText !== formatted;
  if (!changed || REDUCE_MOTION() || !Number.isFinite(prevValue)) {
    el.textContent = formatted;
    fitTileFigure(el);
    return;
  }
  const up = value >= prevValue;
  const align = Math.max(prevText.length, formatted.length);
  const oldPad = prevText.padStart(align, " ");
  const newPad = formatted.padStart(align, " ");
  let html = '<span aria-hidden="true">';
  for (let i = 0; i < align; i++) {
    const o = oldPad[i], n = newPad[i];
    if (n === " ") continue;
    if (o === n) { html += escapeHtml(n); continue; }
    if (/\d/.test(n) && /\d/.test(o)) {
      const strip = up ? o + n : n + o;
      html += '<span class="odo"><span class="odo-strip' +
        (up ? " odo-up" : " odo-down") + '"><span>' + strip[0] +
        "</span><span>" + strip[1] + "</span></span></span>";
    } else {
      html += '<span class="odo-fade">' + escapeHtml(n) + "</span>";
    }
  }
  el.innerHTML = html + "</span>";
  fitTileFigure(el);
  if (!headline) return;
  el.classList.remove("digit-flash");
  void el.offsetWidth;
  el.classList.add("digit-flash");
  const diff = value - prevValue;
  if (Math.abs(diff) < 0.005) return;
  let chip = el.parentNode.querySelector(":scope > .delta-chip");
  if (!chip) {
    chip = document.createElement("span");
    chip.className = "delta-chip";
    chip.setAttribute("aria-hidden", "true");
    el.after(chip);
  }
  chip.textContent = (diff > 0 ? "+" : "-") + money(Math.abs(diff));
  chip.classList.toggle("down", diff < 0);
  chip.classList.remove("show");
  void chip.offsetWidth;
  chip.classList.add("show");
}
const prevRowValues = {};

let currentSummary = null;

function syncStateOptions(st) {
  const host = document.getElementById("stateOptions");
  if (!host || host.dataset.slug === st.slug) return;
  host.dataset.slug = st.slug;
  let html = "";
  if ((st.local || []).length) {
    html += '<label for="localSel">Local income tax<select id="localSel">' +
      st.local.map(o => '<option value="' + o.id + '">' + o.label + "</option>").join("") +
      '</select></label><label for="localRate">Custom local rate % (only for the custom option)' +
      '<input id="localRate" type="number" value="1" min="0" max="20" step="0.01" inputmode="decimal"></label>';
  }
  if ((st.payroll || []).length) {
    html += '<fieldset class="adv"><legend>State employee premiums</legend>' +
      st.payroll.map(i => '<label class="check"><input type="checkbox" data-payroll="' + i.id + '"' +
        (i.default ? " checked" : "") + "> " + i.label + "</label>").join("") + "</fieldset>";
  }
  host.innerHTML = html;
}
function calc() {
  const box = document.getElementById("calc");
  if (!box) return;
  const stateSelect = document.getElementById("stateSel");
  const slug = stateSelect ? stateSelect.value : box.dataset.state;
  const st = TAX.states[slug];
  if (!st) return;
  syncStateOptions(st);
  clampInputs();
  const hourly = num("hourly"), hpw = num("hpw");
  const gross = hourly > 0 ? hourly * hpw * 52 : num("gross");
  const isEmpty = !(gross > 0);
  updateEmptyState(isEmpty, "Start with your pay",
    hourly > 0
      ? "Add hours per week, or enter an annual gross salary instead."
      : "Enter an annual gross salary, or an hourly rate with hours per week. The $75,000 example returns when you enter pay again.",
    hourly > 0 ? "hpw" : "gross");
  const periods = parseInt(document.getElementById("freq").value, 10);
  const payrollOn = new Set();
  box.querySelectorAll("[data-payroll]").forEach(el => { if (el.checked) payrollOn.add(el.dataset.payroll); });
  const localSel = document.getElementById("localSel");
  const inp = {
    gross, periods, status: document.getElementById("status").value,
    k401Pct: num("k401"), other: num("otherPretax"),
    children: Math.round(num("children")), otherDeps: Math.round(num("otherDeps")),
    step3: num("step3"), step4a: num("step4a"), step4b: num("step4b"), step4c: num("step4c"),
    bonus: num("bonus"), bonusMethod: document.getElementById("bonusMethod").value,
    localId: localSel ? localSel.value : "none", localRate: num("localRate") / 100,
    payrollOn
  };
  inp.other = Math.min(inp.other, inp.gross);
  inp.step4c = Math.min(inp.step4c, inp.gross / periods || 0);
  const r = computePay(st, inp);
  const rows = [["Gross pay", inp.gross]];
  if (r.k401) rows.push(["401(k) / 403(b) deferral", -r.k401]);
  if (r.other) rows.push(["Other pre-tax (health, HSA, FSA)", -r.other]);
  rows.push(["Federal income tax", -r.federal], ["Social Security", -r.social],
    ["Medicare", -r.medicare]);
  if (st.kind !== "none") rows.push([st.name + " state income tax", -r.state]);
  if (r.local) { const opt=(st.local||[]).find(o=>o.id===inp.localId); rows.push([opt?opt.label:"Local income tax", -r.local]); }
  for (const [label, value] of r.items) rows.push([label, -value]);
  if (r.bonus) {
    rows.push(["Bonus gross", r.bonus.gross]);
    rows.push(["Bonus withholding (federal, FICA, state, local)",
      -(r.bonus.federal + r.bonus.fica + r.bonus.state + r.bonus.local + r.bonus.items)]);
  }
  rows.push(["Take-home pay", r.net]);
  animateFigure(document.getElementById("net"), money(r.net / periods),
    r.net / periods, true);
  animateFigure(document.getElementById("netYear"), money(r.net), r.net, false);
  animateFigure(document.getElementById("netMonth"), money(r.net / 12),
    r.net / 12, false);
  const keepPct = r.gross ? r.net / r.gross * 100 : 0;
  animateFigure(document.getElementById("keepRate"),
    keepPct.toFixed(1) + "%", keepPct, false);
  const breakBar = document.getElementById("breakBar");
  if (breakBar && inp.gross > 0) {
    const itemsTotal = r.items.reduce((sum, [, v]) => sum + v, 0);
    const segs = {net: Math.max(0, inp.gross - r.federal - r.social -
        r.medicare - r.state - r.local - itemsTotal - r.k401 - r.other),
      fed: r.federal, fica: r.social + r.medicare,
      state: r.state + r.local + itemsTotal, other: r.k401 + r.other};
    breakBar.querySelectorAll("i[data-seg]").forEach(el => {
      el.style.width = (Math.max(0, segs[el.dataset.seg] || 0) /
        inp.gross * 100).toFixed(2) + "%";
    });
  }
  const dedKind = (label, value) => {
    if (value >= 0) return "";
    const low = label.toLowerCase();
    if (low.startsWith("federal")) return "fed";
    if (low.includes("social security") || low.includes("medicare")) return "fica";
    if (low.includes("401(k)") || low.includes("pre-tax") ||
        low.includes("bonus withholding")) return "";
    return "state";
  };
  document.getElementById("rows").innerHTML = rows.map(([label, value], i) => {
    const kind = dedKind(label, value);
    const rowClass = i === rows.length - 1 ? "fin" : kind ? "ded-" + kind : "";
    const moved = prevRowValues[label] !== undefined &&
      Math.abs(prevRowValues[label] - value) >= 0.005 && !REDUCE_MOTION();
    prevRowValues[label] = value;
    const cellClass = ' class="' + (value < 0 ? "neg" + (kind ? " " + kind : "") : "") +
      (moved ? " row-moved" : "") + '"';
    return "<tr" + (rowClass ? ' class="' + rowClass + '"' : "") + "><td>" + label +
      "</td><td" + cellClass + ">" + money(value) +
      "</td><td" + cellClass + ">" + money(value / periods) + "</td></tr>";
  }).join("");
  const bonusBox = document.getElementById("bonusSummary");
  if (bonusBox) {
    bonusBox.innerHTML = r.bonus
      ? "<h3>Bonus breakdown</h3><p>Bonus " + money(r.bonus.gross) +
        ": federal withholding " + money(r.bonus.federal) + ", FICA " + money(r.bonus.fica) +
        ", state " + money(r.bonus.state) + ", local and premiums " +
        money(r.bonus.local + r.bonus.items) + ". Net bonus " + money(r.bonus.net) +
        ". The per-paycheck headline spreads this net bonus evenly across the year; a separate bonus check will differ.</p>"
      : "";
  }
  currentSummary = {
    title: st.name + " paycheck estimate 2027",
    inputs: [["State", st.name], ["Annual gross salary", money(inp.gross)],
      ["Pay frequency (periods a year)", periods], ["Filing status", {single:"Single",joint:"Married filing jointly",head:"Head of household"}[inp.status] || inp.status],
      ["401(k) / 403(b) %", inp.k401Pct], ["Other pre-tax per year", money(inp.other)],
      ["Children under 17", inp.children], ["Other dependents", inp.otherDeps],
      ["W-4 Step 3 extra credits", money(inp.step3)], ["W-4 Step 4a other income", money(inp.step4a)],
      ["W-4 Step 4b deductions", money(inp.step4b)], ["W-4 Step 4c extra per paycheck", money(inp.step4c)],
      ["Bonus", money(inp.bonus)], ["Bonus method", inp.bonusMethod === "aggregate" ? "Aggregate" : "Flat supplemental rate"],
      ["Hourly rate", money(hourly)], ["Hours per week", hpw],
      ["Local tax option", ((st.local||[]).find(o=>o.id===inp.localId)||{}).label || "None"],
      ["Custom local rate %", inp.localRate*100],
      ["State premiums on", [...inp.payrollOn].join(", ") || "None"]],
    rows: rows.map(([label, value]) => [label, value, value / periods]), columns: ["Per year", "Per paycheck"],
    headlineLabel: "Take-home pay per paycheck", headlineValue: r.net / periods,
    headlineCaption: "Take-home " + money(r.net) + " a year, " + money(r.net / 12) + " a month. You keep " + (inp.gross ? (r.net / (inp.gross + (r.bonus ? r.bonus.gross : 0)) * 100).toFixed(1) : "0.0") + "% of gross pay.",
    note: "Estimate only, not tax advice. Built in your browser from your current inputs."
  };
  if (isEmpty) currentSummary = null;
}
async function copySummary(button) {
  if (!currentSummary) {
    setActionMessage("Add pay details before copying a summary.", "error");
    showStatus("Nothing to copy yet. Enter pay first.", "error");
    return;
  }
  const report = reportData();
  const text = report.title + "\n" + report.headlineLabel + ": " +
    reportMoney(report.headlineValue) + "\nInputs\n" +
    report.inputs.map(r => r[0] + ": " + r[1]).join("\n") +
    "\nResults\n" + report.rows.map(r => r[0] + ": " +
      report.columns.map((col, i) => reportMoney(r[i + 1]) + " " + col.toLowerCase()).join(", ")
    ).join("\n") + "\n" + report.note + "\n" + report.sourceUrl;
  const original = button?.textContent;
  if (button) { button.disabled = true; button.textContent = "Copying..."; }
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
    } else {
      const area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      const copied = document.execCommand("copy");
      area.remove();
      if (!copied) throw new Error("Clipboard unavailable");
    }
    setActionMessage("Summary copied. You can paste it into notes, email or a spreadsheet.", "success");
    showStatus("Summary copied.", "success", 3200);
  } catch (error) {
    setActionMessage("Copy was blocked by the browser. Download Excel or PDF instead, or allow clipboard access and try again.", "error");
    showStatus("Copy blocked. Download Excel or PDF instead.", "error", 7000);
  } finally {
    if (button) { button.disabled = false; button.textContent = original; }
  }
}
function runDownload(button, label, createFile) {
  if (!currentSummary) {
    setActionMessage("Add pay details before downloading a summary.", "error");
    showStatus("Nothing to download yet. Enter pay first.", "error");
    return;
  }
  const original = button?.innerHTML;
  if (button) { button.disabled = true; button.textContent = "Preparing..."; }
  setActionMessage("Preparing your " + label + " download...", "");
  setTimeout(() => {
    try {
      createFile();
      setActionMessage(label + " download started. Check your downloads folder.", "success");
      showStatus(label + " download started.", "success", 3800);
    } catch (error) {
      setActionMessage(label + " could not be created in this browser. Try Copy summary or reload the page.", "error");
      showStatus(label + " download failed. Try Copy summary.", "error", 7000);
    } finally {
      if (button) { button.disabled = false; button.innerHTML = original; }
    }
  }, 30);
}

/* Downloads: professional Excel and PDF reports, both assembled here
   from the current calculator summary. No server involved. The Excel
   workbook follows the Office Open XML element order strictly; an
   earlier version placed sheetViews/pageSetup out of order, which made
   strict spreadsheet apps repair the file and show an empty sheet. */
const CRC_TABLE = (() => {
  const table = [];
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();
function crc32(bytes) {
  let crc = 0xFFFFFFFF;
  for (const b of bytes) crc = CRC_TABLE[(crc ^ b) & 0xFF] ^ (crc >>> 8);
  return (crc ^ 0xFFFFFFFF) >>> 0;
}
function zipStore(files) {
  const enc = new TextEncoder();
  const chunks = [], central = [];
  let offset = 0;
  const now = new Date();
  const dosTime = (now.getHours() << 11) | (now.getMinutes() << 5) |
    Math.floor(now.getSeconds() / 2);
  const dosDate = ((Math.max(1980, now.getFullYear()) - 1980) << 9) |
    ((now.getMonth() + 1) << 5) | now.getDate();
  for (const [name, text] of files) {
    const nameBytes = enc.encode(name), data = enc.encode(text);
    const crc = crc32(data);
    const local = new DataView(new ArrayBuffer(30));
    local.setUint32(0, 0x04034b50, true);
    local.setUint16(4, 20, true);            /* version needed */
    local.setUint16(6, 0x0800, true);        /* UTF-8 names */
    local.setUint16(8, 0, true);             /* stored, no compression */
    local.setUint16(10, dosTime, true);
    local.setUint16(12, dosDate, true);
    local.setUint32(14, crc, true);
    local.setUint32(18, data.length, true);
    local.setUint32(22, data.length, true);
    local.setUint16(26, nameBytes.length, true);
    chunks.push(new Uint8Array(local.buffer), nameBytes, data);
    const cen = new DataView(new ArrayBuffer(46));
    cen.setUint32(0, 0x02014b50, true);
    cen.setUint16(4, 20, true);              /* version made by */
    cen.setUint16(6, 20, true);
    cen.setUint16(8, 0x0800, true);
    cen.setUint16(10, 0, true);
    cen.setUint16(12, dosTime, true);
    cen.setUint16(14, dosDate, true);
    cen.setUint32(16, crc, true);
    cen.setUint32(20, data.length, true);
    cen.setUint32(24, data.length, true);
    cen.setUint16(28, nameBytes.length, true);
    cen.setUint32(38, 0x20, true);           /* archive attribute */
    cen.setUint32(42, offset, true);
    central.push(new Uint8Array(cen.buffer), nameBytes);
    offset += 30 + nameBytes.length + data.length;
  }
  const centralSize = central.reduce((a, c) => a + c.length, 0);
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true);
  end.setUint16(8, files.length, true);
  end.setUint16(10, files.length, true);
  end.setUint32(12, centralSize, true);
  end.setUint32(16, offset, true);
  return new Blob([...chunks, ...central, new Uint8Array(end.buffer)],
    { type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" });
}
const xmlEsc = s => String(s)
  .replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g, "")
  .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
  .replace(/"/g, "&quot;");
const reportMoney = x => (x < 0 ? "-" : "") + money(Math.abs(x));
function reportData() {
  if (!currentSummary) return null;
  const cleanText = v => String(v == null ? "" : v).replace(/\s+/g, " ").trim();
  const cleanNum = v => Number.isFinite(Number(v)) ? Number(v) : 0;
  const columns = (currentSummary.columns && currentSummary.columns.length)
    ? currentSummary.columns.map(cleanText)
    : [cleanText(currentSummary.periodLabel || "Amount")];
  const rows = (currentSummary.rows || []).map(row => [
    cleanText(row[0]),
    ...columns.map((_, i) => cleanNum(row[i + 1]))
  ]);
  const last = rows[rows.length - 1] || ["Result", 0];
  const headlineValue = currentSummary.headlineValue !== undefined
    ? cleanNum(currentSummary.headlineValue)
    : cleanNum(last[columns.length]);
  const sourceUrl = (typeof location !== "undefined" && location.href)
    ? location.href.split("#")[0].split("?")[0]
    : "https://paycheckperstate.com/";
  const title = cleanText(currentSummary.title) || "Paycheck estimate";
  return {
    title,
    inputs: (currentSummary.inputs || []).map(([k, v]) => [cleanText(k), cleanText(v)]),
    rows,
    columns,
    note: cleanText(currentSummary.note),
    headlineLabel: cleanText(currentSummary.headlineLabel) || last[0],
    headlineValue,
    headlineCaption: cleanText(currentSummary.headlineCaption),
    sourceUrl,
    fileBase: title.toLowerCase().replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "") || "paycheck-estimate",
    stamp: new Date().toLocaleDateString("en-US",
      { year: "numeric", month: "long", day: "numeric" }),
    isoStamp: new Date().toISOString()
  };
}
function createExcelFile() {
  const report = reportData();
  if (!report) return;
  /* Style indexes in xl/styles.xml below:
     1 brand bar, 2 title, 3 subtitle, 4 section header, 5 table header,
     6 label, 7 label tinted, 8 value, 9 value tinted, 10 money,
     11 money tinted, 12 total label, 13 total money, 14 note,
     15 headline label, 16 headline money */
  const rows = [], merges = [];
  const add = (cells, height) => { rows.push({ cells, height }); return rows.length; };
  let r = add([{ v: "Paycheck Per State", s: 1 }], 36);
  merges.push("A" + r + ":C" + r);
  r = add([{ v: report.title, s: 2 }], 28);
  merges.push("A" + r + ":C" + r);
  r = add([{ v: "Prepared " + report.stamp + "  |  " + report.sourceUrl, s: 3 }], 18);
  merges.push("A" + r + ":C" + r);
  add([], 8);
  r = add([{ v: report.headlineLabel, s: 15 },
           { v: report.headlineValue, s: 16 }], 30);
  merges.push("B" + r + ":C" + r);
  if (report.headlineCaption) {
    r = add([{ v: report.headlineCaption, s: 3 }], 18);
    merges.push("A" + r + ":C" + r);
  }
  add([], 8);
  r = add([{ v: "YOUR INPUTS", s: 4 }], 24);
  merges.push("A" + r + ":C" + r);
  report.inputs.forEach(([k, v], i) => {
    const tint = i % 2 === 1;
    const rowNo = add([{ v: k, s: tint ? 7 : 6 },
                       { v: v, s: tint ? 9 : 8 }], 20);
    merges.push("B" + rowNo + ":C" + rowNo);
  });
  add([], 8);
  r = add([{ v: "RESULTS", s: 4 }], 24);
  merges.push("A" + r + ":C" + r);
  if (report.columns.length > 1) {
    add([{ v: "Item", s: 5 }, { v: report.columns[0], s: 5 },
         { v: report.columns[1], s: 5 }], 24);
  } else {
    const rowNo = add([{ v: "Item", s: 5 }, { v: report.columns[0], s: 5 }], 24);
    merges.push("B" + rowNo + ":C" + rowNo);
  }
  report.rows.forEach((row, i) => {
    const label = row[0];
    const total = i === report.rows.length - 1 ||
      (/take-home|net pay|gross pay|deduction$/i.test(label) &&
       !/tax|premium|contribution|withholding/i.test(label));
    const tint = i % 2 === 1;
    const cells = [{ v: label, s: total ? 12 : tint ? 7 : 6 }];
    report.columns.forEach((_, j) => {
      cells.push({ v: row[j + 1], s: total ? 13 : tint ? 11 : 10 });
    });
    const rowNo = add(cells, total ? 26 : 21);
    if (report.columns.length === 1) merges.push("B" + rowNo + ":C" + rowNo);
  });
  add([], 8);
  r = add([{ v: "NOTES", s: 4 }], 24);
  merges.push("A" + r + ":C" + r);
  const noteLines = [report.note,
    "Estimate only, not tax advice. Verify figures with the IRS and your state revenue department."];
  noteLines.filter(Boolean).forEach(line => {
    const height = Math.max(20, Math.ceil(line.length / 88) * 16 + 6);
    const rowNo = add([{ v: line, s: 14 }], height);
    merges.push("A" + rowNo + ":C" + rowNo);
  });
  r = add([{ v: "Source calculator: " + report.sourceUrl, s: 14 }], 20);
  merges.push("A" + r + ":C" + r);

  const sheetRows = rows.map((row, i) => {
    const cells = row.cells.map((cell, j) => {
      const ref = String.fromCharCode(65 + j) + (i + 1);
      return typeof cell.v === "number"
        ? '<c r="' + ref + '" s="' + cell.s + '"><v>' +
          (Number.isFinite(cell.v) ? cell.v.toFixed(2) : "0.00") + "</v></c>"
        : '<c r="' + ref + '" s="' + cell.s + '" t="inlineStr"><is><t xml:space="preserve">' +
          xmlEsc(cell.v) + "</t></is></c>";
    }).join("");
    return '<row r="' + (i + 1) + '" ht="' + row.height +
      '" customHeight="1">' + cells + "</row>";
  }).join("");

  const styles = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">' +
    '<numFmts count="1"><numFmt numFmtId="164" formatCode="&quot;$&quot;#,##0.00;[Red]-&quot;$&quot;#,##0.00"/></numFmts>' +
    '<fonts count="10">' +
    '<font><sz val="11"/><name val="Calibri"/><color rgb="FF0F172A"/></font>' +
    '<font><b/><sz val="17"/><name val="Calibri"/><color rgb="FFFFFFFF"/></font>' +
    '<font><b/><sz val="14"/><name val="Calibri"/><color rgb="FF0F172A"/></font>' +
    '<font><sz val="10"/><name val="Calibri"/><color rgb="FF475569"/></font>' +
    '<font><b/><sz val="11"/><name val="Calibri"/><color rgb="FFFFFFFF"/></font>' +
    '<font><b/><sz val="11"/><name val="Calibri"/><color rgb="FF0F172A"/></font>' +
    '<font><b/><sz val="12"/><name val="Calibri"/><color rgb="FF065F46"/></font>' +
    '<font><i/><sz val="10"/><name val="Calibri"/><color rgb="FF475569"/></font>' +
    '<font><b/><sz val="12"/><name val="Calibri"/><color rgb="FF065F46"/></font>' +
    '<font><b/><sz val="16"/><name val="Calibri"/><color rgb="FF065F46"/></font>' +
    '</fonts>' +
    '<fills count="7">' +
    '<fill><patternFill patternType="none"/></fill>' +
    '<fill><patternFill patternType="gray125"/></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FF047857"/><bgColor rgb="FF047857"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFF8FAFC"/><bgColor rgb="FFF8FAFC"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FF059669"/><bgColor rgb="FF059669"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFECFDF5"/><bgColor rgb="FFECFDF5"/></patternFill></fill>' +
    '<fill><patternFill patternType="solid"><fgColor rgb="FFD1FAE5"/><bgColor rgb="FFD1FAE5"/></patternFill></fill>' +
    '</fills>' +
    '<borders count="3">' +
    '<border><left/><right/><top/><bottom/><diagonal/></border>' +
    '<border><left style="thin"><color rgb="FFE2E8F0"/></left><right style="thin"><color rgb="FFE2E8F0"/></right>' +
    '<top style="thin"><color rgb="FFE2E8F0"/></top><bottom style="thin"><color rgb="FFE2E8F0"/></bottom><diagonal/></border>' +
    '<border><left style="thin"><color rgb="FFA7F3D0"/></left><right style="thin"><color rgb="FFA7F3D0"/></right>' +
    '<top style="medium"><color rgb="FF059669"/></top><bottom style="thin"><color rgb="FFA7F3D0"/></bottom><diagonal/></border>' +
    '</borders>' +
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>' +
    '<cellXfs count="17">' +
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>' +
    '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center" indent="1"/></xf>' +
    '<xf numFmtId="0" fontId="2" fillId="3" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center" indent="1"/></xf>' +
    '<xf numFmtId="0" fontId="3" fillId="3" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center" indent="1"/></xf>' +
    '<xf numFmtId="0" fontId="4" fillId="4" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center" indent="1"/></xf>' +
    '<xf numFmtId="0" fontId="4" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" horizontal="center"/></xf>' +
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center" indent="1" wrapText="1"/></xf>' +
    '<xf numFmtId="0" fontId="0" fillId="5" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" indent="1" wrapText="1"/></xf>' +
    '<xf numFmtId="0" fontId="5" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" horizontal="right"/></xf>' +
    '<xf numFmtId="0" fontId="5" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" horizontal="right"/></xf>' +
    '<xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" horizontal="right"/></xf>' +
    '<xf numFmtId="164" fontId="0" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" horizontal="right"/></xf>' +
    '<xf numFmtId="0" fontId="6" fillId="6" borderId="2" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" indent="1" wrapText="1"/></xf>' +
    '<xf numFmtId="164" fontId="8" fillId="6" borderId="2" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" horizontal="right"/></xf>' +
    '<xf numFmtId="0" fontId="7" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment vertical="center" indent="1" wrapText="1"/></xf>' +
    '<xf numFmtId="0" fontId="6" fillId="5" borderId="2" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" indent="1" wrapText="1"/></xf>' +
    '<xf numFmtId="164" fontId="9" fillId="5" borderId="2" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" horizontal="right"/></xf>' +
    '</cellXfs>' +
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>' +
    '</styleSheet>';

  /* Worksheet children in strict schema order: sheetPr, dimension,
     sheetViews, sheetFormatPr, cols, sheetData, mergeCells,
     printOptions, pageMargins, pageSetup, headerFooter. */
  const lastRow = rows.length;
  const sheet = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" ' +
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">' +
    '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>' +
    '<dimension ref="A1:C' + lastRow + '"/>' +
    '<sheetViews><sheetView workbookViewId="0" showGridLines="0">' +
    '<pane ySplit="3" topLeftCell="A4" activePane="bottomLeft" state="frozen"/>' +
    '<selection pane="bottomLeft" activeCell="A4" sqref="A4"/></sheetView></sheetViews>' +
    '<sheetFormatPr defaultRowHeight="15"/>' +
    '<cols><col min="1" max="1" width="52" customWidth="1"/>' +
    '<col min="2" max="2" width="24" customWidth="1"/>' +
    '<col min="3" max="3" width="24" customWidth="1"/></cols>' +
    '<sheetData>' + sheetRows + '</sheetData>' +
    '<mergeCells count="' + merges.length + '">' +
    merges.map(m => '<mergeCell ref="' + m + '"/>').join("") + '</mergeCells>' +
    '<printOptions horizontalCentered="1"/>' +
    '<pageMargins left="0.45" right="0.45" top="0.5" bottom="0.5" header="0.3" footer="0.3"/>' +
    '<pageSetup paperSize="1" orientation="portrait" fitToWidth="1" fitToHeight="0"/>' +
    '<headerFooter><oddFooter><C>Paycheck Per State - paycheckperstate.com - Page &amp;P of &amp;N</C></oddFooter></headerFooter>' +
    '</worksheet>';

  const sheetName = report.title.replace(/[\[\]:*?/\\]/g, " ").slice(0, 31).trim() || "Report";
  const workbook = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" ' +
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">' +
    '<fileVersion appName="xl" lastEdited="4" lowestEdited="4" rupBuild="4505"/>' +
    '<workbookPr/>' +
    '<bookViews><workbookView xWindow="0" yWindow="0" windowWidth="16000" windowHeight="9000"/></bookViews>' +
    '<sheets><sheet name="' + xmlEsc(sheetName) + '" sheetId="1" r:id="rId1"/></sheets>' +
    '<definedNames><definedName name="_xlnm.Print_Area" localSheetId="0">' +
    "'" + sheetName.replace(/'/g, "''") + "'!$A$1:$C$" + lastRow +
    '</definedName></definedNames>' +
    '<calcPr calcId="124519" fullCalcOnLoad="1"/></workbook>';
  const core = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" ' +
    'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" ' +
    'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">' +
    '<dc:title>' + xmlEsc(report.title) + '</dc:title>' +
    '<dc:creator>Paycheck Per State</dc:creator>' +
    '<cp:lastModifiedBy>Paycheck Per State</cp:lastModifiedBy>' +
    '<dc:description>Calculator report prepared from the inputs shown in the workbook. ' +
    xmlEsc(report.sourceUrl) + '</dc:description>' +
    '<dcterms:created xsi:type="dcterms:W3CDTF">' + report.isoStamp + '</dcterms:created>' +
    '<dcterms:modified xsi:type="dcterms:W3CDTF">' + report.isoStamp + '</dcterms:modified>' +
    '</cp:coreProperties>';
  const appProps = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" ' +
    'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">' +
    '<Application>Paycheck Per State</Application><Company>Paycheck Per State</Company></Properties>';

  const blob = zipStore([
    ["[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/><Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>'],
    ["_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/></Relationships>'],
    ["docProps/core.xml", core],
    ["docProps/app.xml", appProps],
    ["xl/workbook.xml", workbook],
    ["xl/_rels/workbook.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>'],
    ["xl/styles.xml", styles],
    ["xl/worksheets/sheet1.xml", sheet]
  ]);
  saveBlob(blob, report.fileBase + ".xlsx");
}
function createPDFFile() {
  const report = reportData();
  if (!report) return;
  const esc = s => String(s).replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)")
    .replace(/[^\x20-\x7E]/g, "-");
  const EMERALD = "0.016 0.471 0.341", GREEN = "0.02 0.588 0.412",
        MINT = "0.925 0.992 0.961", MINT2 = "0.82 0.98 0.882",
        SLATE = "0.278 0.333 0.412", WHITE = "1 1 1", INK = "0.059 0.09 0.165",
        RED = "0.69 0.18 0.18";
  const pages = [];
  let ops = [], y = 0;
  const rect = (x, yy, w, h, color) => ops.push(color + " rg " + x + " " + yy + " " + w + " " + h + " re f");
  const text = (x, yy, str, size, bold, color, align) => {
    const w = String(str).length * size * (bold ? 0.56 : 0.5);
    const xx = align === "right" ? x - w : align === "center" ? x - w / 2 : x;
    ops.push("BT /" + (bold ? "F2" : "F1") + " " + size + " Tf " + color + " rg " +
      xx.toFixed(1) + " " + yy.toFixed(1) + " Td (" + esc(str) + ") Tj ET");
  };
  const wrap = (str, max) => {
    const out = []; let line = "";
    for (const word of String(str).split(" ")) {
      if ((line + " " + word).trim().length > max && line.trim()) {
        out.push(line.trim()); line = word;
      } else line += " " + word;
    }
    if (line.trim()) out.push(line.trim());
    return out.length ? out : [""];
  };
  const newPage = first => {
    if (ops.length) pages.push(ops.join("\n"));
    ops = [];
    rect(0, 716, 612, 76, EMERALD);
    rect(0, 710, 612, 6, GREEN);
    text(56, 748, "Paycheck Per State", 21, true, WHITE);
    text(556, 748, "paycheckperstate.com", 10, false, "0.82 0.98 0.882", "right");
    y = 682;
    if (first) {
      wrap(report.title, 52).forEach(line => {
        text(56, y, line, 17, true, INK); y -= 21;
      });
      text(56, y, "Prepared " + report.stamp + " from your calculator inputs", 10.5, false, SLATE);
      y -= 16;
      text(56, y, report.sourceUrl, 9.5, false, SLATE); y -= 24;
      rect(56, y - 34, 500, 46, MINT);
      rect(56, y + 10, 500, 2, GREEN);
      text(68, y - 8, report.headlineLabel, 11, true, "0.016 0.373 0.275");
      text(544, y - 12, reportMoney(report.headlineValue), 17, true,
        "0.016 0.373 0.275", "right");
      y -= 50;
      if (report.headlineCaption) {
        text(56, y, report.headlineCaption, 10, false, SLATE); y -= 26;
      }
    }
  };
  const ensure = need => { if (y - need < 84) newPage(false); };
  const sectionBar = label => {
    ensure(64);
    rect(56, y - 6, 500, 24, GREEN);
    text(68, y + 1, label, 11, true, WHITE);
    y -= 28;
  };
  const twoCol = report.columns.length > 1;
  const valueX = twoCol ? [430, 544] : [544];
  const labelMax = twoCol ? 52 : 68;
  newPage(true);
  sectionBar("YOUR INPUTS");
  report.inputs.forEach(([k, v], i) => {
    const lines = wrap(k, 62);
    ensure(20 + lines.length * 13);
    if (i % 2 === 1) rect(56, y - 4 - (lines.length - 1) * 13, 500,
      17 + (lines.length - 1) * 13, MINT);
    lines.forEach((line, j) => text(68, y - j * 13, line, 10.5, false, INK));
    text(544, y, v, 10.5, true, INK, "right");
    y -= 17 + (lines.length - 1) * 13;
  });
  y -= 10;
  sectionBar("RESULTS");
  ensure(30);
  rect(56, y - 6, 500, 24, EMERALD);
  text(68, y + 1, "Item", 11, true, WHITE);
  report.columns.forEach((col, j) =>
    text(valueX[j], y + 1, col, 11, true, WHITE, "right"));
  y -= 28;
  report.rows.forEach((row, i) => {
    const label = row[0];
    const total = i === report.rows.length - 1 ||
      (/take-home|net pay|gross pay|deduction$/i.test(label) &&
       !/tax|premium|contribution|withholding/i.test(label));
    const lines = wrap(label, labelMax);
    const height = (total ? 22 : 17) + (lines.length - 1) * 13;
    ensure(height + 8);
    if (total) {
      rect(56, y - 5 - (lines.length - 1) * 13, 500, height, MINT2);
      rect(56, y + 14, 500, 2, GREEN);
    } else if (i % 2 === 1) {
      rect(56, y - 4 - (lines.length - 1) * 13, 500, height, MINT);
    }
    lines.forEach((line, j) =>
      text(68, y - j * 13, line, total ? 11.5 : 11, total, INK));
    report.columns.forEach((_, j) => {
      const value = row[j + 1];
      text(valueX[j], y, reportMoney(value), total ? 11.5 : 11, total,
        total ? "0.016 0.373 0.275" : value < 0 ? RED : INK, "right");
    });
    y -= height;
  });
  y -= 14;
  const noteLines = [
    ...wrap(report.note, 92),
    ...wrap("Estimate only, not tax advice. Verify figures with the IRS and your state revenue department.", 92),
    ...wrap("Source calculator: " + report.sourceUrl, 92)
  ].filter(Boolean);
  ensure(noteLines.length * 13 + 62);
  sectionBar("NOTES");
  rect(56, y - noteLines.length * 13 - 8, 500, noteLines.length * 13 + 20, MINT);
  let ny = y + 2;
  noteLines.forEach(line => { text(68, ny, line, 10, false, SLATE); ny -= 13; });
  pages.push(ops.join("\n"));

  const objects = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [" + pages.map((_, i) => (3 + i * 2) + " 0 R").join(" ") +
      "] /Count " + pages.length + " >>"
  ];
  pages.forEach((content, i) => {
    const foot = "\nBT /F1 9 Tf " + SLATE + " rg 56 42 Td (Paycheck Per State - paycheckperstate.com) Tj ET" +
      "\nBT /F1 9 Tf " + SLATE + " rg 520 42 Td (Page " + (i + 1) + " of " + pages.length + ") Tj ET";
    const full = content + foot;
    objects.push("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents " +
      (4 + i * 2) + " 0 R /Resources << /Font << /F1 " + (3 + pages.length * 2) +
      " 0 R /F2 " + (4 + pages.length * 2) + " 0 R >> >> >>");
    objects.push("<< /Length " + full.length + " >>\nstream\n" + full + "\nendstream");
  });
  objects.push("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>");
  objects.push("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>");
  const infoIndex = objects.length + 1;
  objects.push("<< /Title (" + esc(report.title) + ") /Author (Paycheck Per State) " +
    "/Subject (Calculator report from paycheckperstate.com) " +
    "/Creator (Paycheck Per State) /Producer (Paycheck Per State) >>");
  let pdf = "%PDF-1.4\n";
  const offsets = [];
  objects.forEach((body, i) => {
    offsets.push(pdf.length);
    pdf += (i + 1) + " 0 obj\n" + body + "\nendobj\n";
  });
  const xref = pdf.length;
  pdf += "xref\n0 " + (objects.length + 1) + "\n0000000000 65535 f \n";
  for (const off of offsets) pdf += String(off).padStart(10, "0") + " 00000 n \n";
  pdf += "trailer\n<< /Size " + (objects.length + 1) + " /Root 1 0 R /Info " +
    infoIndex + " 0 R >>\nstartxref\n" + xref + "\n%%EOF";
  saveBlob(new Blob([pdf], { type: "application/pdf" }), report.fileBase + ".pdf");
}
function downloadExcel(button) { runDownload(button, "Excel", createExcelFile); }
function downloadPDF(button) { runDownload(button, "PDF", createPDFFile); }
function saveBlob(blob, name) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 400);
}

/* Overtime tools */
function overtime() {
  clampInputs();
  const rate = num("rate"), hours = num("hours");
  const multEl = document.getElementById("mult");
  if (!multEl) return;
  const mult = parseFloat(multEl.value);
  const isEmpty = !(rate > 0 && hours > 0);
  updateEmptyState(isEmpty, "Start with rate and hours",
    rate > 0 ? "Add total hours for this week." : "Enter your hourly rate and total hours for this week.",
    rate > 0 ? "hours" : "rate");
  const regular = Math.min(hours, 40), extra = Math.max(0, hours - 40);
  const regPay = regular * rate, otPay = extra * rate * mult;
  const premium = extra * rate * (mult - 1);
  animateFigure(document.getElementById("otTotal"), money(regPay + otPay),
    regPay + otPay, true);
  document.getElementById("otRows").innerHTML =
    "<tr><td>Regular pay (" + regular + " hours)</td><td>" + money(regPay) + "</td></tr>" +
    "<tr><td>Overtime pay (" + extra + " hours at " + mult + "x)</td><td>" + money(otPay) + "</td></tr>" +
    "<tr><td>Overtime premium portion</td><td>" + money(premium) + "</td></tr>" +
    '<tr class="fin"><td>Gross pay for the week</td><td>' + money(regPay + otPay) + "</td></tr>";
  currentSummary = { title: "Overtime pay estimate",
    inputs: [["Hourly rate", money(rate)], ["Total hours this week", hours], ["Multiplier", mult + "x"]],
    rows: [["Regular pay", regPay, regPay], ["Overtime pay", otPay, otPay],
      ["Overtime premium portion", premium, premium], ["Gross pay for the week", regPay + otPay, regPay + otPay]],
    note: "Gross pay before taxes and deductions. Estimate only.", columns: ["This week"],
    headlineLabel: "Gross pay for the week", headlineValue: regPay + otPay };
  if (isEmpty) currentSummary = null;
}
function ntcalc() {
  clampInputs();
  const rate = num("ntrate"), otHours = num("nthours"), weeks = num("ntweeks");
  const statusEl = document.getElementById("ntstatus");
  if (!statusEl) return;
  const joint = statusEl.value === "joint";
  const mfs = statusEl.value === "mfs";
  const magi = num("ntmagi");
  const isEmpty = !(rate > 0 && otHours > 0 && weeks > 0);
  updateEmptyState(isEmpty, "Start with your overtime",
    "Enter hourly rate, overtime hours per week and weeks with overtime. Modified adjusted gross income can stay at zero if that is correct.",
    !(rate > 0) ? "ntrate" : !(otHours > 0) ? "nthours" : "ntweeks");
  const qualified = rate * 0.5 * otHours * weeks;
  const cap = joint ? 25000 : 12500;
  let deduction = mfs ? 0 : Math.min(qualified, cap);
  const threshold = joint ? 300000 : 150000;
  const phaseOut = magi > threshold ? Math.ceil((magi - threshold) / 1000) * 100 : 0;
  deduction = Math.max(0, deduction - phaseOut);
  const overtimeGross = rate * 1.5 * otHours * weeks;
  const socialSecurity = overtimeGross * 0.062;
  const medicare = overtimeGross * 0.0145;
  animateFigure(document.getElementById("ntTotal"), money(deduction),
    deduction, true);
  document.getElementById("ntRows").innerHTML =
    "<tr><td>Qualified overtime premium</td><td>" + money(qualified) + "</td></tr>" +
    "<tr><td>Deduction cap</td><td>" + money(cap) + "</td></tr>" +
    "<tr><td>Phase-out reduction</td><td>" + money(phaseOut) + "</td></tr>" +
    '<tr class="fin"><td>Estimated deduction</td><td>' + money(deduction) + "</td></tr>" +
    "<tr><td>Annual overtime gross pay</td><td>" + money(overtimeGross) + "</td></tr>" +
    "<tr><td>Social Security on overtime (6.2%, before wage-base limit)</td><td>" + money(socialSecurity) + "</td></tr>" +
    "<tr><td>Medicare on overtime (1.45%, before additional Medicare)</td><td>" + money(medicare) + "</td></tr>";
  currentSummary = { title: "No tax on overtime deduction estimate 2027",
    inputs: [["Hourly rate", money(rate)], ["Overtime hours a week", otHours],
      ["Weeks with overtime", weeks], ["Filing status", joint ? "Married filing jointly" : (mfs ? "Married filing separately (not eligible)" : "Single / head of household")],
      ["Modified adjusted gross income", money(magi)]],
    rows: [["Qualified overtime premium", qualified, qualified],
      ["Deduction cap", cap, cap], ["Phase-out reduction", phaseOut, phaseOut],
      ["Estimated deduction", deduction, deduction], ["Annual overtime gross pay", overtimeGross, overtimeGross],
      ["Social Security on overtime (6.2%, before wage-base limit)", socialSecurity, socialSecurity],
      ["Medicare on overtime (1.45%, before additional Medicare)", medicare, medicare]],
    columns: ["Amount"], headlineLabel: "Estimated deduction", headlineValue: deduction,
    note: "Federal deduction estimate only. FICA still applies to all overtime pay, subject to the Social Security wage base and additional Medicare threshold; state tax may still apply. Qualified overtime is the FLSA-required premium portion.", };
  if (isEmpty) currentSummary = null;
}

function severance() {
  clampInputs();
  if (!document.getElementById("sevsalary")) return;
  const salary = num("sevsalary"), years = num("sevyears"), weeksPerYear = num("sevweeks");
  const stateRate = num("sevstate") / 100;
  const isEmpty = !(salary > 0 && years > 0 && weeksPerYear > 0);
  updateEmptyState(isEmpty, "Start with your severance",
    "Enter annual salary, years of service and weeks of pay per year in your employer's policy.",
    !(salary > 0) ? "sevsalary" : !(years > 0) ? "sevyears" : "sevweeks");
  const weeks = years * weeksPerYear;
  const gross = salary / 52 * weeks;
  const fed = Math.min(gross, TAX.bonus_high_threshold) * TAX.bonus_flat_rate +
    Math.max(0, gross - TAX.bonus_high_threshold) * TAX.bonus_high_rate;
  const ss = Math.min(gross, TAX.ss_wage_base) * TAX.ss_rate;
  const med = gross * TAX.medicare_rate;
  const state = gross * stateRate;
  const net = gross - fed - ss - med - state;
  animateFigure(document.getElementById("sevTotal"), money(net),
    net, true);
  document.getElementById("sevRows").innerHTML =
    "<tr><td>Severance weeks (" + years + " years x " + weeksPerYear + ")</td><td>" + weeks + " weeks</td></tr>" +
    "<tr><td>Gross severance pay</td><td>" + money(gross) + "</td></tr>" +
    '<tr class="ded-fed"><td class="neg fed">Federal supplemental withholding (" + (gross > TAX.bonus_high_threshold ? "22%/37%" : "22%") + ")</td><td class="neg fed">-' + money(fed) + "</td></tr>" +
    '<tr class="ded-fica"><td class="neg fica">Social Security (6.2%)</td><td class="neg fica">-' + money(ss) + "</td></tr>" +
    '<tr class="ded-fica"><td class="neg fica">Medicare (1.45%)</td><td class="neg fica">-' + money(med) + "</td></tr>" +
    '<tr class="ded-state"><td class="neg state">State withholding (your rate)</td><td class="neg state">-' + money(state) + "</td></tr>" +
    '<tr class="fin"><td>Estimated net severance</td><td>' + money(net) + "</td></tr>";
  currentSummary = { title: "Severance pay estimate 2027",
    inputs: [["Annual salary", money(salary)], ["Years of service", years],
      ["Weeks per year of service", weeksPerYear], ["State withholding rate", (stateRate * 100) + "%"]],
    rows: [["Gross severance pay", gross, gross], ["Federal supplemental withholding", -fed, -fed],
      ["Social Security", -ss, -ss], ["Medicare", -med, -med],
      ["State withholding", -state, -state], ["Estimated net severance", net, net]],
    columns: ["Amount"], headlineLabel: "Estimated net severance", headlineValue: net,
    note: "Severance is taxable wages. Federal withholding uses the 22% supplemental rate; final tax is settled on your return. Estimate only.",
    };
  if (isEmpty) currentSummary = null;
}
function holidaypay() {
  clampInputs();
  if (!document.getElementById("holrate")) return;
  const rate = num("holrate"), hours = num("holhours"), ptoHours = num("holpto");
  const mult = parseFloat(document.getElementById("holmult").value);
  const isEmpty = !(rate > 0 && (hours > 0 || ptoHours > 0));
  updateEmptyState(isEmpty, "Start with your holiday pay",
    "Enter your hourly rate and the hours you work or take as paid holiday time.",
    !(rate > 0) ? "holrate" : "holhours");
  const worked = rate * mult * hours;
  const premium = rate * (mult - 1) * hours;
  const pto = rate * ptoHours;
  const total = worked + pto;
  animateFigure(document.getElementById("holTotal"), money(total),
    total, true);
  document.getElementById("holRows").innerHTML =
    "<tr><td>Worked holiday pay (" + hours + " hours at " + mult + "x)</td><td>" + money(worked) + "</td></tr>" +
    "<tr><td>Premium portion above straight time</td><td>" + money(premium) + "</td></tr>" +
    "<tr><td>Paid holiday time off (" + ptoHours + " hours)</td><td>" + money(pto) + "</td></tr>" +
    '<tr class="fin"><td>Total holiday pay (gross)</td><td>' + money(total) + "</td></tr>";
  currentSummary = { title: "Holiday pay estimate",
    inputs: [["Hourly rate", money(rate)], ["Holiday hours worked", hours],
      ["Multiplier", mult + "x"], ["Paid holiday hours off", ptoHours]],
    rows: [["Worked holiday pay", worked, worked], ["Premium portion", premium, premium],
      ["Paid holiday time off", pto, pto], ["Total holiday pay (gross)", total, total]],
    columns: ["Amount"], headlineLabel: "Total holiday pay (gross)", headlineValue: total,
    note: "Gross pay before taxes. Federal law does not require holiday premium pay; your employer policy or contract sets the multiplier.",
    };
  if (isEmpty) currentSummary = null;
}
function retropay() {
  clampInputs();
  if (!document.getElementById("retroold")) return;
  const oldRate = num("retroold"), newRate = num("retronew");
  const hours = num("retroh"), periods = num("retrop");
  const isEmpty = !(oldRate > 0 && newRate > 0 && hours > 0 && periods > 0);
  updateEmptyState(isEmpty, "Start with your retro pay",
    "Enter your old rate, new rate, hours per pay period and how many periods the raise covers.",
    !(oldRate > 0) ? "retroold" : !(newRate > 0) ? "retronew" : !(hours > 0) ? "retroh" : "retrop");
  const diff = newRate - oldRate;
  const totalHours = hours * periods;
  const gross = diff * totalHours;
  const fed = Math.min(Math.max(0, gross), TAX.bonus_high_threshold) * TAX.bonus_flat_rate +
    Math.max(0, gross - TAX.bonus_high_threshold) * TAX.bonus_high_rate;
  const ss = Math.min(Math.max(0, gross), TAX.ss_wage_base) * TAX.ss_rate;
  const med = Math.max(0, gross) * TAX.medicare_rate;
  const net = gross - fed - ss - med;
  animateFigure(document.getElementById("retroTotal"), money(net),
    net, true);
  document.getElementById("retroRows").innerHTML =
    "<tr><td>Rate increase per hour</td><td>" + money(diff) + "</td></tr>" +
    "<tr><td>Hours covered (" + hours + " x " + periods + " periods)</td><td>" + totalHours + " hours</td></tr>" +
    "<tr><td>Gross back pay owed</td><td>" + money(gross) + "</td></tr>" +
    '<tr class="ded-fed"><td class="neg fed">Federal supplemental withholding (" + (gross > TAX.bonus_high_threshold ? "22%/37%" : "22%") + ")</td><td class="neg fed">-' + money(fed) + "</td></tr>" +
    '<tr class="ded-fica"><td class="neg fica">Social Security and Medicare (7.65%)</td><td class="neg fica">-' + money(ss + med) + "</td></tr>" +
    '<tr class="fin"><td>Estimated net retro pay</td><td>' + money(net) + "</td></tr>";
  currentSummary = { title: "Retro pay estimate 2027",
    inputs: [["Old hourly rate", money(oldRate)], ["New hourly rate", money(newRate)],
      ["Hours per pay period", hours], ["Pay periods covered", periods]],
    rows: [["Gross back pay owed", gross, gross], ["Federal supplemental withholding", -fed, -fed],
      ["Social Security and Medicare", -(ss + med), -(ss + med)],
      ["Estimated net retro pay", net, net]],
    columns: ["Amount"], headlineLabel: "Estimated net retro pay", headlineValue: net,
    note: "Back pay is taxable wages in the year paid. Withholding estimate uses the 22% supplemental rate plus FICA; final tax settles on your return.",
    };
  if (isEmpty) currentSummary = null;
}

/* Complete interface states shared by every page. */
function clearPageInputs() {
  document.querySelectorAll(".calc input, .calc select, #contactForm input, #contactForm textarea")
    .forEach(el => {
      if (el.type === "checkbox") el.checked = el.defaultChecked;
      else if (el.tagName === "SELECT") {
        const selected = [...el.options].findIndex(option => option.defaultSelected);
        el.selectedIndex = selected >= 0 ? selected : 0;
      } else if (["gross", "rate", "hours", "ntrate", "nthours", "ntweeks", "sevsalary", "holrate", "retroold", "retronew"].includes(el.id)) {
        el.value = "";
      } else {
        el.value = el.defaultValue || "";
      }
      setFieldError(el, "");
    });
  calc(); overtime(); ntcalc(); severance(); holidaypay(); retropay();
  const contactStatus = document.getElementById("contactStatus");
  if (contactStatus) contactStatus.textContent = "";
  showStatus("Inputs cleared. No account or session was stored.", "success", 4200);
}
function initUiStates() {
  const status = document.getElementById("appStatus");
  if (!navigator.onLine) {
    showStatus("You are offline. Saved calculators still work; reconnect for the newest pages.", "offline", 0);
  } else if (status) {
    status.hidden = true;
  }
  window.addEventListener("offline", () => {
    showStatus("Connection lost. This calculator keeps working on your device; new pages may use saved copies.", "offline", 0);
  });
  window.addEventListener("online", () => {
    showStatus("Back online. Reload for the newest pages and figures.", "success", 5200);
  });
  const progress = document.getElementById("pageProgress");
  document.addEventListener("click", event => {
    const link = event.target.closest("a[href]");
    if (!link || event.defaultPrevented || event.button !== 0 ||
        event.metaKey || event.ctrlKey || event.shiftKey || event.altKey ||
        link.target === "_blank" || link.hasAttribute("download")) return;
    const url = new URL(link.href, window.location.href);
    if (url.origin !== window.location.origin ||
        (url.pathname === window.location.pathname && url.hash)) return;
    progress?.classList.add("active");
  });
  window.addEventListener("pageshow", () => progress?.classList.remove("active"));

  if ("serviceWorker" in navigator &&
      (window.location.protocol === "https:" || ["localhost", "127.0.0.1"].includes(window.location.hostname))) {
    const css = document.querySelector('link[href*="assets/style.css"]');
    const base = css ? css.getAttribute("href").replace(/assets\/style\.css.*$/, "") : "./";
    navigator.serviceWorker.register(base + "sw.js", { scope: base }).catch(() => {
      if (!navigator.onLine) {
        showStatus("You are offline and this browser could not save pages for offline use.", "offline", 0);
      }
    });
  }

  const sessionBox = document.getElementById("sessionState");
  const hasInputs = document.querySelector(".calc input, #contactForm input, #contactForm textarea");
  if (sessionBox && hasInputs) {
    let lastActivity = Date.now();
    let promptShown = false;
    const markActivity = () => {
      lastActivity = Date.now();
      if (promptShown) { sessionBox.hidden = true; promptShown = false; }
    };
    document.addEventListener("input", event => {
      if (!sessionBox.contains(event.target)) markActivity();
    }, { passive: true });
    document.addEventListener("keydown", event => {
      if (!sessionBox.contains(event.target)) markActivity();
    }, { passive: true });
    const checkIdle = () => {
      if (promptShown || Date.now() - lastActivity < 30 * 60 * 1000) return;
      promptShown = true;
      sessionBox.hidden = false;
      sessionBox.innerHTML = "<strong>Still using this calculator?</strong> " +
        "There is no account or session to expire. Inputs stay only in this open tab and are discarded when it closes." +
        '<div class="session-actions"><button type="button" data-session-keep>Keep my inputs</button>' +
        '<button type="button" data-session-clear>Clear inputs</button></div>';
      sessionBox.querySelector("[data-session-keep]").addEventListener("click", markActivity);
      sessionBox.querySelector("[data-session-clear]").addEventListener("click", () => {
        sessionBox.hidden = true;
        promptShown = false;
        clearPageInputs();
        lastActivity = Date.now();
      });
    };
    setInterval(checkIdle, 60000);
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) checkIdle();
    });
  }

  const contactForm = document.getElementById("contactForm");
  if (contactForm) {
    contactForm.addEventListener("submit", event => {
      const name = document.getElementById("contact-name");
      const email = document.getElementById("contact-email");
      const message = document.getElementById("contact-message");
      const statusEl = document.getElementById("contactStatus");
      const checks = [
        [name, name.value.trim() ? "" : "Enter your name."],
        [email, /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim())
          ? "" : "Enter a valid email address, such as name@example.com."],
        [message, message.value.trim().length >= 10
          ? "" : "Write a message of at least 10 characters."]
      ];
      let firstInvalid = null;
      checks.forEach(([el, error]) => {
        setFieldError(el, error);
        if (error && !firstInvalid) firstInvalid = el;
      });
      if (firstInvalid) {
        event.preventDefault();
        if (statusEl) {
          statusEl.textContent = "Check the highlighted fields, then send again.";
          statusEl.className = "small action-msg error";
        }
        firstInvalid.focus();
        showStatus("Contact form needs attention before sending.", "error", 5200);
        return;
      }
      if (statusEl) {
        statusEl.textContent = "Thank you. Opening your email app — press Send there to deliver the message; this website does not store it.";
        statusEl.className = "small action-msg success";
      }
      showStatus("Thank you. Opening your email app — press Send there to finish.", "success", 6500);
    });
    contactForm.addEventListener("input", event => setFieldError(event.target, ""));
  }
}



/* Fintech rulebook controls: segmented pills, affixes and trust badge.
   Logic and figures untouched. */
function initRulebook() {
  const affixes = {gross:["$","/yr"],hourly:["$","/hr"],hpw:["","/wk"],
    k401:["","%"],otherPretax:["$","/yr"],step3:["$",""],step4a:["$",""],
    step4b:["$",""],step4c:["$",""],bonus:["$",""],localRate:["","%"],
    rate:["$","/hr"],ntrate:["$","/hr"],ntmagi:["$",""],sevsalary:["$","/yr"],
    sevstate:["","%"],holrate:["$","/hr"],retroold:["$","/hr"],retronew:["$","/hr"]};
  Object.entries(affixes).forEach(([id,[pre,suf]]) => {
    const input = document.getElementById(id);
    if (!input || input.closest(".affix")) return;
    const wrap = document.createElement("span"); wrap.className = "affix";
    input.parentNode.insertBefore(wrap, input); wrap.appendChild(input);
    if (pre) { const el=document.createElement("span"); el.className="affix-pre";
      el.setAttribute("aria-hidden","true"); el.textContent=pre; wrap.insertBefore(el,input); }
    if (suf) { const el=document.createElement("span"); el.className="affix-suf";
      el.setAttribute("aria-hidden","true"); el.textContent=suf; wrap.appendChild(el); }
  });
  document.querySelectorAll('.calc input[type="number"]').forEach(el => {
    if (!el.getAttribute("inputmode")) el.setAttribute("inputmode","decimal");
  });
  const short = {freq:{"52":"Weekly","26":"Every 2 weeks","24":"Twice monthly","12":"Monthly"},
    status:{single:"Single",joint:"Married filing jointly",head:"Head of household"}};
  ["freq","status","mult","holmult","ntstatus","bonusMethod"].forEach(id => {
    const select = document.getElementById(id);
    if (!select || select.dataset.segmented) return;
    select.dataset.segmented = "1";
    const group = document.createElement("span"); group.className = "segmented";
    group.setAttribute("role","group");
    const label = select.closest("label");
    group.setAttribute("aria-label", label ? label.childNodes[0].textContent.trim() : id);
    [...select.options].forEach(option => {
      const btn = document.createElement("button"); btn.type = "button";
      btn.textContent = (short[id] && short[id][option.value]) || option.textContent;
      btn.title = option.textContent;
      btn.setAttribute("aria-pressed", String(option.value === select.value));
      btn.addEventListener("click", () => {
        select.value = option.value;
        group.querySelectorAll("button").forEach(b =>
          b.setAttribute("aria-pressed", String(b === btn)));
        select.dispatchEvent(new Event("input",{bubbles:true}));
        select.dispatchEvent(new Event("change",{bubbles:true}));
      });
      group.appendChild(btn);
    });
    select.classList.add("sr-select"); select.tabIndex = -1;
    select.setAttribute("aria-hidden","true");
    select.parentNode.insertBefore(group, select.nextSibling);
  });
  const calcSection = document.getElementById("calc");
  if (calcSection) {
    const firstCard = calcSection.querySelector(".card");
    const heading = firstCard && firstCard.querySelector("h2");
    if (heading && !firstCard.querySelector(".trust-badge")) {
      const badge = document.createElement("p"); badge.className = "trust-badge";
      badge.textContent = "Updated for 2027 Federal & State Tax Brackets";
      heading.after(badge);
    }
    const cards = calcSection.querySelectorAll(":scope > .card");
    const summary = cards[cards.length - 1];
    if (summary && !summary.querySelector(".how-link")) {
      const link = document.createElement("a"); link.className = "how-link";
      link.href = "/methodology/"; link.textContent = "How this is calculated";
      summary.appendChild(link);
    }
  }
}

/* Premium motions 1-4: gliding active pill (segmented + state rail),
   smooth FAQ / advanced-deduction accordion. Breakdown bar re-flow and
   menu grow are CSS transitions driven from calc() and hover/focus. */
function initPremiumMotion() {
  const reduce = REDUCE_MOTION();
  const place = (glider, el) => {
    if (!glider || !el) return;
    glider.style.width = el.offsetWidth + "px";
    glider.style.height = el.offsetHeight + "px";
    glider.style.transform =
      "translate(" + el.offsetLeft + "px," + el.offsetTop + "px)";
  };
  document.querySelectorAll(".segmented").forEach(group => {
    const glider = document.createElement("span");
    glider.className = "seg-glider"; glider.setAttribute("aria-hidden", "true");
    group.prepend(glider);
    const sync = () => place(glider,
      group.querySelector('button[aria-pressed="true"]'));
    sync(); requestAnimationFrame(sync);
    group.addEventListener("click", () => requestAnimationFrame(sync));
  });
  document.querySelectorAll(".rail-nav").forEach(nav => {
    const glider = document.createElement("span");
    glider.className = "rail-glider"; glider.setAttribute("aria-hidden", "true");
    nav.prepend(glider); nav.classList.add("has-glider");
    const sync = () => place(glider, nav.querySelector("a.on"));
    sync(); requestAnimationFrame(sync);
    nav.addEventListener("click", event => {
      const link = event.target.closest("a");
      if (link) requestAnimationFrame(() => place(glider, link));
    });
  });
  if (!window.__paycheckGliderResize) {
    window.__paycheckGliderResize = true;
    window.addEventListener("resize", () => {
      document.querySelectorAll(".segmented").forEach(group =>
        place(group.querySelector(".seg-glider"),
          group.querySelector('button[aria-pressed="true"]')));
      document.querySelectorAll(".rail-nav").forEach(nav =>
        place(nav.querySelector(".rail-glider"), nav.querySelector("a.on")));
    }, {passive: true});
  }
  if (reduce) return;
  document.querySelectorAll("details").forEach(details => {
    const summary = details.querySelector(":scope > summary");
    if (!summary || details.dataset.smooth) return;
    details.dataset.smooth = "1";
    const body = document.createElement("div"); body.className = "faq-body";
    [...details.childNodes].forEach(node => {
      if (node !== summary) body.appendChild(node);
    });
    details.appendChild(body);
    let animating = false;
    summary.addEventListener("click", event => {
      event.preventDefault();
      if (animating) return;
      animating = true;
      if (details.open) {
        body.style.height = body.scrollHeight + "px";
        requestAnimationFrame(() => {
          body.style.transition = "height .28s ease";
          body.style.height = "0px";
        });
        setTimeout(() => {
          details.open = false;
          body.style.height = ""; body.style.transition = "";
          animating = false;
        }, 300);
      } else {
        details.open = true;
        const target = body.scrollHeight;
        body.style.height = "0px";
        requestAnimationFrame(() => {
          body.style.transition = "height .28s ease";
          body.style.height = target + "px";
        });
        setTimeout(() => {
          body.style.height = ""; body.style.transition = "";
          animating = false;
        }, 300);
      }
    });
  });
}

/* Page content setup. Runs on first load and again after a state
   swap, so every control on the swapped-in page works exactly as it
   would after a full load. Global one-time setup (UI states, ripple,
   state swapping) stays in the DOMContentLoaded handler below. */
function initPageContent() {
  initRulebook();
  initPremiumMotion();
  calc(); overtime(); ntcalc(); severance(); holidaypay(); retropay();
  const box = document.getElementById("calc");
  if (box && !box.dataset.bound) {
    box.dataset.bound = "1";
    box.addEventListener("input", calc);
  }
  /* Centre the active state tab inside its own rail only. Using
     scrollIntoView here also scrolled the whole page down to the
     rail, so state pages did not open at the top. */
  document.querySelectorAll(".rail-nav a.on").forEach(a => {
    const nav = a.closest(".rail-nav");
    if (!nav || nav.scrollWidth <= nav.clientWidth) return;
    const navRect = nav.getBoundingClientRect();
    const aRect = a.getBoundingClientRect();
    nav.scrollLeft += (aRect.left - navRect.left) - (nav.clientWidth - aRect.width) / 2;
  });
  /* Premium arrows scrolling the homepage state photo tabs */
  const fan = document.querySelector(".photo-fan");
  const fanArrows = document.querySelectorAll("[data-fan-scroll]");
  if (fan && fanArrows.length && !fan.dataset.bound) {
    fan.dataset.bound = "1";
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const syncArrows = () => {
      const max = fan.scrollWidth - fan.clientWidth;
      fanArrows.forEach(btn => {
        const dir = Number(btn.dataset.fanScroll);
        btn.disabled = dir < 0 ? fan.scrollLeft <= 4 : fan.scrollLeft >= max - 4;
      });
    };
    fanArrows.forEach(btn => {
      btn.addEventListener("click", () => {
        const amount = Math.min(760, Math.max(320, fan.clientWidth * 0.8));
        fan.scrollBy({ left: Number(btn.dataset.fanScroll) * amount,
          behavior: reduceMotion ? "auto" : "smooth" });
      });
    });
    fan.addEventListener("scroll", syncArrows, { passive: true });
    window.addEventListener("resize", syncArrows);
    syncArrows();
  }
}

/* No-refresh state switching (2026-12-19): changing state in the
   Switch-state table, the ranking table, the header States menu, the
   footer or search loads that state's page data in place instead of
   refreshing the whole page. The address bar, title and meta update
   to the new state, Back/Forward work, the page opens at the top,
   and the pay figures already entered carry across to the new state.
   Static pages are unchanged for search engines and no-JS visitors;
   if the in-place load ever fails, it falls back to a normal load. */
const STATE_PAGE_RE = /^\/([a-z-]+)-paycheck-calculator\/$/;
const stateSwapCache = new Map();
let stateSwapBusy = false;
let stateSwapPending = null;
let stateSwapPath = window.location.pathname;
function stateSwapEligible(pathname) {
  return pathname === "/paycheck-calculator/" || STATE_PAGE_RE.test(pathname);
}
function fetchStatePage(url) {
  if (!stateSwapCache.has(url)) {
    stateSwapCache.set(url, fetch(url, { credentials: "same-origin" })
      .then(res => {
        if (!res.ok) throw new Error("state page " + res.status);
        return res.text();
      })
      .catch(err => { stateSwapCache.delete(url); throw err; }));
  }
  return stateSwapCache.get(url);
}
function captureCalcInputs() {
  const ids = ["gross", "hourly", "hpw", "freq", "status", "k401",
    "otherPretax", "children", "otherDeps", "step3", "step4a", "step4b",
    "step4c", "bonus", "bonusMethod", "stateSel", "localSel", "localRate"];
  const saved = {};
  ids.forEach(id => {
    const el = document.getElementById(id);
    if (el) saved[id] = el.value;
  });
  saved.advOpen = [...document.querySelectorAll("details.adv")]
    .map(d => d.open);
  saved.premiums = {};
  document.querySelectorAll('input[type="checkbox"][id]').forEach(el => {
    saved.premiums[el.id] = el.checked;
  });
  return saved;
}
function restoreCalcInputs(saved, fromSlug) {
  Object.entries(saved).forEach(([id, value]) => {
    if (id === "advOpen" || id === "premiums") return;
    const el = document.getElementById(id);
    if (!el) return;
    if (el.tagName === "SELECT" &&
        ![...el.options].some(o => o.value === value)) return;
    el.value = value;
  });
  if (saved.premiums) Object.entries(saved.premiums).forEach(([id, on]) => {
    const el = document.getElementById(id);
    if (el && el.type === "checkbox") el.checked = on;
  });
  const stateSel = document.getElementById("stateSel");
  if (stateSel && saved.stateSel === undefined && fromSlug &&
      [...stateSel.options].some(o => o.value === fromSlug)) {
    stateSel.value = fromSlug;
  }
  document.querySelectorAll("details.adv").forEach((d, i) => {
    if (saved.advOpen && saved.advOpen[i]) d.open = true;
  });
}
function syncHeadFrom(doc) {
  document.title = doc.title;
  const copy = selector => {
    const from = doc.querySelector(selector);
    const to = document.querySelector(selector);
    if (from && to) {
      [...from.attributes].forEach(attr => to.setAttribute(attr.name, attr.value));
    }
  };
  copy('meta[name="description"]');
  copy('link[rel="canonical"]');
  copy('meta[property="og:title"]');
  copy('meta[property="og:description"]');
  copy('meta[property="og:url"]');
  copy('meta[name="twitter:title"]');
  copy('meta[name="twitter:description"]');
  document.querySelectorAll('head script[type="application/ld+json"]')
    .forEach(el => el.remove());
  doc.querySelectorAll('head script[type="application/ld+json"]')
    .forEach(el => document.head.appendChild(document.importNode(el, true)));
}
async function loadStatePage(url, push, restoreScroll) {
  if (stateSwapBusy) { stateSwapPending = { url, push, restoreScroll }; return; }
  stateSwapBusy = true;
  const progress = document.getElementById("pageProgress");
  const main = document.getElementById("main");
  progress?.classList.add("active");
  main?.setAttribute("aria-busy", "true");
  try {
    const text = await fetchStatePage(url);
    const doc = new DOMParser().parseFromString(text, "text/html");
    const newMain = doc.getElementById("main");
    if (!newMain || !main) throw new Error("state page has no main");
    const saved = captureCalcInputs();
    const fromMatch = stateSwapPath.match(STATE_PAGE_RE);
    const fromSlug = fromMatch ? fromMatch[1] : null;
    if (push) {
      history.replaceState({ stateSwap: true, scrollY: window.scrollY },
        "", window.location.href);
    }
    main.replaceWith(document.importNode(newMain, true));
    document.body.className = doc.body.className;
    syncHeadFrom(doc);
    if (push) history.pushState({ stateSwap: true, scrollY: 0 }, "", url);
    stateSwapPath = new URL(url, window.location.href).pathname;
    if (window.ppsTrackPageView) window.ppsTrackPageView(stateSwapPath);
    restoreCalcInputs(saved, fromSlug);
    initPageContent();
    const swapped = document.getElementById("main");
    if (swapped && !REDUCE_MOTION()) swapped.classList.add("main-swap-in");
    window.scrollTo(0, restoreScroll || 0);
    const h1 = swapped && swapped.querySelector("h1");
    if (h1 && !restoreScroll) {
      h1.setAttribute("tabindex", "-1");
      h1.focus({ preventScroll: true });
    }
    const status = document.getElementById("appStatus");
    if (status) status.hidden = true;
  } catch (err) {
    if (push) { window.location.href = url; return; }
    window.location.reload();
    return;
  } finally {
    stateSwapBusy = false;
    progress?.classList.remove("active");
    document.getElementById("main")?.removeAttribute("aria-busy");
  }
  if (stateSwapPending) {
    const next = stateSwapPending;
    stateSwapPending = null;
    if (new URL(next.url, window.location.href).pathname !== stateSwapPath) {
      loadStatePage(next.url, next.push, next.restoreScroll);
    }
  }
}
function initStateSwap() {
  if (!stateSwapEligible(window.location.pathname)) return;
  const eligibleLink = event => {
    if (event.defaultPrevented || event.button !== 0 ||
        event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
      return null;
    }
    const link = event.target.closest && event.target.closest("a[href]");
    if (!link || link.target === "_blank" || link.hasAttribute("download")) {
      return null;
    }
    const url = new URL(link.href, window.location.href);
    if (url.origin !== window.location.origin || url.hash ||
        !stateSwapEligible(url.pathname) ||
        !stateSwapEligible(stateSwapPath)) {
      return null;
    }
    return { link, url };
  };
  /* Capture phase, so in-place state changes win over ordinary
     link handling. */
  document.addEventListener("click", event => {
    const hit = eligibleLink(event);
    if (!hit) return;
    event.preventDefault();
    const overlay = document.querySelector(".search-overlay.open");
    if (overlay) {
      overlay.classList.remove("open");
      document.body.style.overflow = "";
    }
    hit.link.blur();
    if (hit.url.pathname === stateSwapPath) {
      window.scrollTo({ top: 0,
        behavior: REDUCE_MOTION() ? "auto" : "smooth" });
      return;
    }
    loadStatePage(hit.url.href, true, 0);
  }, true);
  /* Warm the cache on hover/focus so the swap feels instant. */
  const warm = event => {
    const link = event.target.closest && event.target.closest("a[href]");
    if (!link) return;
    const url = new URL(link.href, window.location.href);
    if (url.origin === window.location.origin &&
        stateSwapEligible(url.pathname) &&
        url.pathname !== stateSwapPath) {
      fetchStatePage(url.href).catch(() => {});
    }
  };
  document.addEventListener("pointerover", warm, { passive: true });
  document.addEventListener("focusin", warm);
  window.addEventListener("popstate", event => {
    if (!stateSwapEligible(window.location.pathname) ||
        !stateSwapEligible(stateSwapPath)) {
      return;
    }
    if (window.location.pathname === stateSwapPath) return;
    loadStatePage(window.location.href, false,
      (event.state && event.state.scrollY) || 0);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initUiStates();
  initPageContent();
  initStateSwap();
  /* Ripple press effect on every button and tab */
  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.addEventListener("pointerdown", event => {
      const target = event.target.closest(
        "button, .btn, .rail-cta, .fan-arrow, .contact, .arrow, .rail-nav a, .photo-tab, .foot-links a, .foot-states a");
      if (!target || target.disabled) return;
      const rect = target.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height) * 2.2;
      const ripple = document.createElement("span");
      ripple.className = "ripple";
      ripple.style.width = ripple.style.height = size + "px";
      ripple.style.left = (event.clientX - rect.left) + "px";
      ripple.style.top = (event.clientY - rect.top) + "px";
      target.appendChild(ripple);
      setTimeout(() => ripple.remove(), 700);
    });
  }
});

/* Header search: states, guides and calculators. Runs on its own so a
   problem elsewhere on the page can never stop the search button. */
function initSearch() {
  if (document.body.dataset.searchReady) return;
  document.body.dataset.searchReady = "1";
  const SEARCH_INDEX = [
    ["Paycheck Calculator by State", "Calculator", "", "home all states salary take home net pay"],
    ["All State Paycheck Calculators", "Calculator", "paycheck-calculator/", "hub compare states choose"],
    ["Texas (TX) Paycheck Calculator", "State", "texas-paycheck-calculator/", "tx texas no state income tax"],
    ["Florida (FL) Paycheck Calculator", "State", "florida-paycheck-calculator/", "fl florida no state income tax"],
    ["Ohio (OH) Paycheck Calculator", "State", "ohio-paycheck-calculator/", "oh ohio columbus city tax"],
    ["Illinois (IL) Paycheck Calculator", "State", "illinois-paycheck-calculator/", "il illinois flat tax chicago"],
    ["Pennsylvania (PA) Paycheck Calculator", "State", "pennsylvania-paycheck-calculator/", "pa pennsylvania philadelphia wage tax local eit"],
    ["Michigan (MI) Paycheck Calculator", "State", "michigan-paycheck-calculator/", "mi michigan detroit city tax"],
    ["Minnesota (MN) Paycheck Calculator", "State", "minnesota-paycheck-calculator/", "mn minnesota paid leave premium"],
    ["Utah (UT) Paycheck Calculator", "State", "utah-paycheck-calculator/", "ut utah taxpayer credit"],
    ["Wisconsin (WI) Paycheck Calculator", "State", "wisconsin-paycheck-calculator/", "wi wisconsin brackets"],
    ["Washington (WA) Paycheck Calculator", "State", "washington-paycheck-calculator/", "wa washington wa cares paid leave no income tax"],
    ["New Mexico (NM) Paycheck Calculator", "State", "new-mexico-paycheck-calculator/", "nm new mexico brackets"],
    ["Virginia (VA) Paycheck Calculator", "State", "virginia-paycheck-calculator/", "va virginia take home pay brackets"],
    ["Severance Pay Calculator", "Calculator", "severance-pay-calculator/", "severance pay tax layoff weeks salary"],
    ["Holiday Pay Calculator", "Calculator", "holiday-pay-calculator/", "holiday pay premium pto time and a half"],
    ["Retro Pay Calculator", "Calculator", "retro-pay-calculator/", "retro pay back pay raise owed"],
    ["Overtime Calculator", "Calculator", "overtime-calculator/", "overtime time and a half double time hourly"],
    ["No Tax on Overtime Calculator", "Calculator", "no-tax-on-overtime-calculator/", "overtime deduction premium irs"],
    ["Paycheck Guides", "Guide", "blog/", "guides blog learn"],
    ["How Paycheck Taxes Work", "Guide", "blog/how-paycheck-taxes-work/", "federal fica deductions explained"],
    ["Form W-4 Explained", "Guide", "blog/w4-explained/", "w4 w-4 withholding dependents steps"],
    ["Gross Pay vs Net Pay", "Guide", "blog/gross-vs-net-pay/", "gross net pay stub difference"],
    ["States With No Income Tax on Wages", "Guide", "blog/no-income-tax-states/", "no income tax texas florida washington move"],
    ["Methodology", "Guide", "methodology/", "formulas sources how calculated"]
  ];
  const openers = document.querySelectorAll("[data-search-open]");
  if (openers.length) {
    const css = document.querySelector('link[href*="assets/style.css"]');
    const base = css ? css.getAttribute("href").replace(/assets\/style\.css.*$/, "") : "./";
    const overlay = document.createElement("div");
    overlay.className = "search-overlay";
    overlay.innerHTML =
      '<div class="search-panel" role="dialog" aria-modal="true" aria-label="Search">' +
      '<div class="search-head"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">' +
      '<circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="2.4"/>' +
      '<path d="M16.5 16.5L21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>' +
      '<input type="text" inputmode="search" autocomplete="off" placeholder="Search states..." aria-label="Search states, guides and calculators">' +
      '<button type="button" class="search-close" aria-label="Close search">&#10005;</button></div>' +
      '<ul class="search-results" aria-live="polite" aria-busy="false"></ul>' +
      '<div class="search-foot"><span><kbd>&uarr;</kbd> <kbd>&darr;</kbd> navigate</span>' +
      '<span><kbd>Enter</kbd> open</span><span><kbd>Esc</kbd> close</span></div></div>';
    document.body.appendChild(overlay);
    const input = overlay.querySelector("input");
    const list = overlay.querySelector(".search-results");
    let active = 0, current = [], lastFocus = null;
    const render = () => {
      list.setAttribute("aria-busy", "true");
      const q = input.value.trim().toLowerCase();
      const terms = q.split(/\s+/).filter(Boolean);
      current = SEARCH_INDEX
        .map(([title, cat, url, keys]) => {
          const hay = (title + " " + cat + " " + keys).toLowerCase();
          if (!terms.every(t => hay.includes(t))) return null;
          let score = 0;
          if (title.toLowerCase().startsWith(q)) score += 5;
          if (title.toLowerCase().includes(q)) score += 3;
          if (keys.includes(q)) score += 2;
          return { title, cat, url, score };
        })
        .filter(Boolean)
        .sort((a, b) => b.score - a.score)
        .slice(0, 9);
      active = 0;
      list.setAttribute("aria-busy", "false");
      list.innerHTML = current.length
        ? current.map((r, i) =>
            '<li><a href="' + base + r.url + '" class="' + (i === active ? "active" : "") + '">' +
            '<span class="cat ' + (r.cat === "Guide" ? "guide" : r.cat === "Calculator" ? "tool" : "") + '">' + r.cat + "</span>" +
            "<span><b>" + r.title + "</b><small>" + r.cat + "</small></span></a></li>").join("")
        : '<li class="search-empty"><strong>No results for &ldquo;' + escapeHtml(input.value.trim()) +
          '&rdquo;.</strong><br>Check the spelling, or try one of these:' +
          '<div class="search-empty-actions">' +
          ["Texas", "Ohio", "Overtime", "W-4", "All states"].map(term =>
            '<button type="button" data-search-suggestion="' + term + '">' + term + "</button>").join("") +
          "</div></li>";
    };
    const setActive = i => {
      const links = list.querySelectorAll("a");
      if (!links.length) return;
      active = (i + links.length) % links.length;
      links.forEach((a, j) => a.classList.toggle("active", j === active));
      links[active].scrollIntoView({ block: "nearest" });
    };
    const open = () => {
      lastFocus = document.activeElement;
      overlay.classList.add("open");
      document.body.style.overflow = "hidden";
      input.value = "";
      render();
      setTimeout(() => input.focus(), 30);
    };
    const close = () => {
      overlay.classList.remove("open");
      document.body.style.overflow = "";
      if (lastFocus) lastFocus.focus();
    };
    document.addEventListener("click", e => {
      if (e.target.closest("[data-search-open]")) open();
    });
    overlay.querySelector(".search-close").addEventListener("click", close);
    overlay.addEventListener("click", e => { if (e.target === overlay) close(); });
    list.addEventListener("click", e => {
      const suggestion = e.target.closest("[data-search-suggestion]");
      if (!suggestion) return;
      input.value = suggestion.dataset.searchSuggestion === "All states"
        ? "" : suggestion.dataset.searchSuggestion;
      clearTimeout(searchTimer);
      render();
      input.focus();
    });
    let searchTimer = null;
    input.addEventListener("input", () => {
      list.setAttribute("aria-busy", "true");
      clearTimeout(searchTimer);
      searchTimer = setTimeout(render, 120);
    });
    overlay.addEventListener("keydown", e => {
      if (e.key !== "Tab") return;
      const focusable = [...overlay.querySelectorAll("input,button,a[href]")].filter(el=>el.offsetParent!==null);
      if (!focusable.length) return;
      const first=focusable[0], last=focusable[focusable.length-1];
      if (e.shiftKey && document.activeElement===first){e.preventDefault();last.focus();}
      else if (!e.shiftKey && document.activeElement===last){e.preventDefault();first.focus();}
    });
    input.addEventListener("keydown", e => {
      if (e.key === "ArrowDown") { e.preventDefault(); setActive(active + 1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); setActive(active - 1); }
      else if (e.key === "Enter") {
        const link = list.querySelectorAll("a")[active];
        if (link) link.click();
      }
    });
    document.addEventListener("keydown", e => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); open(); }
      else if (e.key === "Escape" && overlay.classList.contains("open")) close();
    });
  }
}
if (document.readyState === "loading")
  document.addEventListener("DOMContentLoaded", initSearch);
else
  initSearch();

/* 7E Focused Explorer (homepage): map + table + compare tray, poster layout.
   Metrics come from the same computePay engine as the calculators. */
(function () {
  const root = document.getElementById("compareStates");
  if (!root || typeof TAX === "undefined") return;
  let salary = 75000, metric = "burden";
  const pinned = ["texas", "florida", "illinois"];
  let selected = null;
  const slugs = [...root.querySelectorAll("[data-cmp-row]")].map(r => r.dataset.cmpRow);
  const resultOf = slug => {
    const st = TAX.states[slug];
    return computePay(st, { gross: salary, status: "single", k401Pct: 0, other: 0,
      children: 0, otherDeps: 0, step3: 0, step4a: 0, step4b: 0, step4c: 0,
      periods: 26, localId: "none", localRate: 0,
      payrollOn: new Set((st.payroll || []).map(i => i.id)),
      bonus: 0, bonusMethod: "flat" });
  };
  const burdenOf = r => r.state + r.items.reduce((a, i) => a + i[1], 0);
  const valueOf = (r) => metric === "income" ? r.state
    : metric === "takehome" ? r.net
    : metric === "keep" ? r.net / salary * 100 : burdenOf(r);
  const fmt = v => metric === "keep" ? v.toFixed(1) + "%" : money(v);
  const shade = t => {
    const lo = [143, 208, 168], dk = [4, 92, 63];
    return "rgb(" + lo.map((c, i) => Math.round(c + (dk[i] - c) * t)).join(",") + ")";
  };
  function render() {
    const res = {}, vals = {};
    slugs.forEach(slug => { res[slug] = resultOf(slug); vals[slug] = valueOf(res[slug]); });
    const hi = Math.max(...slugs.map(s => burdenOf(res[s]))) || 1;
    const order = [...slugs].sort((a, b) =>
      metric === "takehome" || metric === "keep" ? vals[b] - vals[a] : vals[a] - vals[b]);
    const tbody = root.querySelector("tbody");
    order.forEach((slug, i) => {
      const row = root.querySelector(`[data-cmp-row="${slug}"]`);
      row.querySelector("[data-cmp-cost]").textContent = fmt(vals[slug]);
      const badge = row.querySelector("[data-cmp-badge]");
      badge.textContent = i < 2 ? "LOWEST" : i < 5 ? "LOW" : i < 9 ? "MEDIUM" : "HIGH";
      badge.className = "cmp7-overall" + (i < 2 ? " lowest" : i >= 9 ? " high" : "");
      row.classList.toggle("best", i === 0);
      row.classList.toggle("pinned", pinned.includes(slug));
      row.classList.toggle("selected", slug === selected);
      if (slug === selected) row.setAttribute("aria-current", "true");
      else row.removeAttribute("aria-current");
      tbody.appendChild(row);
    });
    root.querySelector("[data-cmp-col]").textContent =
      metric === "takehome" ? "Take-home" : metric === "keep" ? "You keep" : "Est. cost";
    root.querySelectorAll("[data-cmp-tile]").forEach(t => {
      const slug = t.dataset.cmpTile;
      t.setAttribute("fill", shade(burdenOf(res[slug]) / hi));
      t.classList.toggle("pinned", pinned.includes(slug));
      t.classList.toggle("selected", slug === selected);
    });
    root.querySelector("[data-cmp-count]").textContent =
      pinned.length + (pinned.length === 1 ? " state pinned" : " states pinned");
    root.querySelector("[data-cmp-chips]").innerHTML = pinned.map(slug =>
      `<span class="cmp7-chip">${TAX.states[slug].abbr} ${TAX.states[slug].name}` +
      `<button type="button" data-cmp-unpin="${slug}" aria-label="Unpin ${TAX.states[slug].name}">×</button></span>`).join("");
    root.querySelectorAll("[data-cmp-unpin]").forEach(b =>
      b.addEventListener("click", () => toggle(b.dataset.cmpUnpin)));
    const label = root.querySelector("[data-cmp-diff-label]");
    if (pinned.length > 1) {
      const sorted = [...pinned].sort((a, b) => burdenOf(res[a]) - burdenOf(res[b]));
      const best = sorted[0], worst = sorted[sorted.length - 1];
      label.firstChild.textContent =
        `Est. savings ${TAX.states[best].abbr} vs ${TAX.states[worst].abbr}`;
      root.querySelector("[data-cmp-diff]").textContent =
        money(burdenOf(res[worst]) - burdenOf(res[best])) + " /yr";
    } else {
      label.firstChild.textContent = "Est. savings";
      root.querySelector("[data-cmp-diff]").textContent = "Pin 2+ states";
    }
  }
  function toggle(slug) {
    const i = pinned.indexOf(slug);
    if (i >= 0) pinned.splice(i, 1);
    if (selected === slug) selected = null;
    render();
  }
  /* Pressing a state on the map (or its row) selects that state's
     line in the table: strong highlight, pinned to the tray, and
     scrolled into view so the selection is visible on phones too,
     where the table sits below the map. Unpin via the tray chips. */
  function press(slug) {
    selected = slug;
    if (!pinned.includes(slug)) {
      if (pinned.length >= 3) pinned.shift();
      pinned.push(slug);
    }
    const box = root.querySelector("[data-cmp-search]");
    if (box.value) {
      box.value = "";
      root.querySelectorAll("[data-cmp-row]").forEach(r => { r.style.display = ""; });
      const empty = root.querySelector("[data-cmp-empty]");
      if (empty) empty.hidden = true;
    }
    render();
    const row = root.querySelector(`[data-cmp-row="${slug}"]`);
    if (row) row.scrollIntoView({ block: "nearest",
      behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }
  root.querySelectorAll("[data-cmp-tile]").forEach(t => {
    t.addEventListener("click", () => press(t.dataset.cmpTile));
    t.addEventListener("keydown", e => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); press(t.dataset.cmpTile); }
    });
  });
  root.querySelectorAll("[data-cmp-row]").forEach(row =>
    row.addEventListener("click", e => {
      if (!e.target.closest("a")) press(row.dataset.cmpRow);
    }));
  root.querySelectorAll("[data-cmp-salary]").forEach(b =>
    b.addEventListener("click", () => {
      salary = Number(b.dataset.cmpSalary);
      root.querySelectorAll("[data-cmp-salary]").forEach(x =>
        x.setAttribute("aria-pressed", x === b ? "true" : "false"));
      render();
    }));
  root.querySelectorAll("[data-cmp-metric]").forEach(b =>
    b.addEventListener("click", () => {
      metric = b.dataset.cmpMetric;
      root.querySelectorAll("[data-cmp-metric]").forEach(x =>
        x.setAttribute("aria-pressed", x === b ? "true" : "false"));
      render();
    }));
  const search = root.querySelector("[data-cmp-search]");
  const emptyRow = document.createElement("tr");
  emptyRow.setAttribute("data-cmp-empty", "");
  emptyRow.hidden = true;
  emptyRow.innerHTML = '<td colspan="4" role="status">No covered state matches that search. Clear it to see all 12 states.</td>';
  const firstRow = root.querySelector("[data-cmp-row]");
  if (firstRow) firstRow.parentNode.appendChild(emptyRow);
  let cmpTimer = null;
  search.addEventListener("input", () => {
    clearTimeout(cmpTimer);
    cmpTimer = setTimeout(() => {
      const q = search.value.trim().toLowerCase();
      let visible = 0;
      root.querySelectorAll("[data-cmp-row]").forEach(row => {
        const st = TAX.states[row.dataset.cmpRow];
        const show = !q || st.name.toLowerCase().includes(q) ||
          st.abbr.toLowerCase() === q;
        row.style.display = show ? "" : "none";
        if (show) visible++;
      });
      emptyRow.hidden = visible !== 0;
    }, 120);
  });
  search.addEventListener("keydown", e => {
    if (e.key !== "Enter") return;
    const q = search.value.trim().toLowerCase();
    const hit = slugs.find(s => TAX.states[s].name.toLowerCase().startsWith(q) ||
      TAX.states[s].abbr.toLowerCase() === q);
    if (hit) press(hit);
  });
  /* Map pan and zoom, as the poster promises. */
  const map = root.querySelector("[data-cmp-map]"), svg = map.querySelector("svg");
  let scale = 1, tx = 0, ty = 0, drag = null;
  const apply = () => { svg.style.transform = `translate(${tx}px,${ty}px) scale(${scale})`; };
  const clamp = () => {
    const r = map.getBoundingClientRect();
    tx = Math.max(-r.width * (scale - 1) / 2 - 40, Math.min(r.width * (scale - 1) / 2 + 40, tx));
    ty = Math.max(-r.height * (scale - 1) / 2 - 40, Math.min(r.height * (scale - 1) / 2 + 40, ty));
  };
  const zoom = f => { scale = Math.max(1, Math.min(3.2, scale * f)); if (scale === 1) { tx = ty = 0; } clamp(); apply(); };
  root.querySelectorAll("[data-cmp-zoom]").forEach(b =>
    b.addEventListener("click", () => zoom(Number(b.dataset.cmpZoom) > 0 ? 1.3 : 1 / 1.3)));
  root.querySelector("[data-cmp-reset]").addEventListener("click", () => {
    scale = 1; tx = ty = 0; apply();
  });
  map.addEventListener("wheel", e => {
    if (!e.ctrlKey && scale === 1 && e.deltaY > 0) return;
    e.preventDefault(); zoom(e.deltaY < 0 ? 1.12 : 1 / 1.12);
  }, { passive: false });
  map.addEventListener("pointerdown", e => {
    drag = { x: e.clientX - tx, y: e.clientY - ty, moved: false };
  });
  map.addEventListener("pointermove", e => {
    if (!drag || scale === 1) return;
    const nx = e.clientX - drag.x, ny = e.clientY - drag.y;
    if (Math.abs(nx - tx) + Math.abs(ny - ty) > 3) drag.moved = true;
    tx = nx; ty = ny; clamp(); apply();
  });
  ["pointerup", "pointercancel", "pointerleave"].forEach(ev =>
    map.addEventListener(ev, () => { drag = null; }));
  map.addEventListener("click", e => {
    if (drag && drag.moved) { e.stopPropagation(); e.preventDefault(); }
  }, true);
  render();
})();

/* Header dropdowns: click/tap toggles States and Tools; hover still
   works on desktop. One open at a time; outside click or Esc closes. */
(function () {
  const drops = document.querySelectorAll(".has-drop");
  if (!drops.length) return;
  const closeAll = except => drops.forEach(d => {
    if (d !== except) {
      d.classList.remove("open");
      const b = d.querySelector(".drop-btn");
      if (b) b.setAttribute("aria-expanded", "false");
    }
  });
  drops.forEach(d => {
    const btn = d.querySelector(".drop-btn");
    if (!btn) return;
    btn.addEventListener("click", e => {
      e.stopPropagation();
      const willOpen = !d.classList.contains("open");
      closeAll(d);
      d.classList.toggle("open", willOpen);
      btn.setAttribute("aria-expanded", String(willOpen));
      if (!willOpen) btn.blur();
    });
  });
  document.addEventListener("click", e => {
    if (!e.target.closest(".has-drop")) closeAll(null);
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") {
      closeAll(null);
      if (document.activeElement &&
          document.activeElement.closest(".has-drop")) {
        document.activeElement.blur();
      }
    }
  });
  let scrollY0 = window.scrollY;
  window.addEventListener("scroll", () => {
    if (Math.abs(window.scrollY - scrollY0) > 80) {
      closeAll(null);
      scrollY0 = window.scrollY;
    }
  }, { passive: true });
})();

/* Cookie consent + Google Analytics (2026-12-23). GA4 loads only after
   the visitor presses Accept; Reject, or no choice, means the script
   is never requested and no analytics cookies are set. The choice is
   kept in local storage (key pps-consent) so the banner does not
   reappear; the footer Cookie settings button reopens it. Calculator
   inputs are never sent to analytics. */
(function () {
  var GA_ID = "G-DS88BNDHPD";
  var KEY = "pps-consent";
  var banner = document.getElementById("consentBanner");
  var gaLoaded = false;

  function storedChoice() {
    try { return window.localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function storeChoice(value) {
    try { window.localStorage.setItem(KEY, value); } catch (e) { /* private mode */ }
  }
  function loadAnalytics() {
    if (gaLoaded) return;
    gaLoaded = true;
    window["ga-disable-" + GA_ID] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("consent", "default", {
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied",
      analytics_storage: "granted"
    });
    window.gtag("js", new Date());
    window.gtag("config", GA_ID);
    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(script);
  }
  function stopAnalytics() {
    window["ga-disable-" + GA_ID] = true;
    var names = document.cookie.split(";").map(function (part) {
      return part.split("=")[0].trim();
    }).filter(function (name) { return name.indexOf("_ga") === 0; });
    names.forEach(function (name) {
      document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
      document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; domain=." + window.location.hostname;
    });
  }
  function hideBanner() { if (banner) banner.hidden = true; }
  function showBanner() { if (banner) banner.hidden = false; }

  window.ppsTrackPageView = function (path) {
    if (gaLoaded && window.gtag) {
      window.gtag("event", "page_view", { page_path: path });
    }
  };

  var accept = document.getElementById("consentAccept");
  var reject = document.getElementById("consentReject");
  if (accept) accept.addEventListener("click", function () {
    storeChoice("accepted");
    hideBanner();
    loadAnalytics();
  });
  if (reject) reject.addEventListener("click", function () {
    storeChoice("rejected");
    hideBanner();
    stopAnalytics();
  });
  document.querySelectorAll("[data-consent-open]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      showBanner();
      var target = document.getElementById("consentAccept");
      if (target) target.focus();
    });
  });

  if (storedChoice() === "accepted") {
    loadAnalytics();
  } else if (storedChoice() !== "rejected") {
    showBanner();
  }
})();

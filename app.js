"use strict";
/* Paycheck maths in the browser. Figures come from TAX, embedded by the
   build from the same data file the static examples use. Nothing typed
   here is sent anywhere; downloads are built on this device. */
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
    if (wages > 244400) ded *= 1 - 0.8 * Math.min(1, (wages - 244400) / (1107750 - 244400));
    return bracket(Math.max(0, wages - ded - st.dep_exempt * deps), st.br[status]);
  }
  if (st.kind === "wi")
    return bracket(Math.max(0, wages - wiDeduction(wages, status) - st.exempt * persons(status, deps)), st.br[status]);
  if (st.kind === "utah") {
    if (wages < TAX.fed[status].ded) return 0;
    let credit = st.credit_rate * (TAX.fed[status].ded + st.dep_amount * deps);
    credit -= st.phaseout_rate * Math.max(0, wages - st.credit_base[status]);
    return Math.max(0, wages * st.rate - Math.max(0, credit));
  }
  if (st.kind === "nm") return bracket(Math.max(0, wages - TAX.fed[status].ded), st.br[status]);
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
function localTax(st, optionId, customRate, gross, k401, other) {
  for (const opt of st.local || []) {
    if (opt.id === optionId) {
      const rate = opt.rate === null ? customRate : opt.rate;
      const base = Math.max(0, gross - other - (opt.k401_taxable ? 0 : k401) - (opt.exempt || 0));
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
  const local = localTax(st, inp.localId, inp.localRate, inp.gross, k401, inp.other);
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
    const bLocal = localTax(st, inp.localId, inp.localRate, inp.gross + inp.bonus, k401, inp.other) - local;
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
const money = x => "$" + x.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const num = id => { const el = document.getElementById(id); return el ? (parseFloat(el.value) || 0) : 0; };
let currentSummary = null;

function calc() {
  const box = document.getElementById("calc");
  if (!box) return;
  const stateSelect = document.getElementById("stateSel");
  const slug = stateSelect ? stateSelect.value : box.dataset.state;
  const st = TAX.states[slug];
  const hourly = num("hourly"), hpw = num("hpw") || 40;
  const gross = hourly > 0 ? hourly * hpw * 52 : num("gross");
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
  const r = computePay(st, inp);
  const rows = [["Gross pay", inp.gross]];
  if (r.k401) rows.push(["401(k) / 403(b) deferral", -r.k401]);
  if (r.other) rows.push(["Other pre-tax (health, HSA, FSA)", -r.other]);
  rows.push(["Federal income tax", -r.federal], ["Social Security", -r.social],
    ["Medicare", -r.medicare]);
  if (st.kind !== "none") rows.push([st.name + " state income tax", -r.state]);
  if (r.local) rows.push(["Local income tax", -r.local]);
  for (const [label, value] of r.items) rows.push([label, -value]);
  if (r.bonus) {
    rows.push(["Bonus gross", r.bonus.gross]);
    rows.push(["Bonus withholding (federal, FICA, state, local)",
      -(r.bonus.federal + r.bonus.fica + r.bonus.state + r.bonus.local + r.bonus.items)]);
  }
  rows.push(["Take-home pay", r.net]);
  document.getElementById("net").textContent = money(r.net / periods);
  document.getElementById("netYear").textContent = money(r.net);
  document.getElementById("netMonth").textContent = money(r.net / 12);
  document.getElementById("keepRate").textContent =
    (r.gross ? (r.net / r.gross * 100).toFixed(1) : "0.0") + "%";
  document.getElementById("rows").innerHTML = rows.map(([label, value]) =>
    "<tr><td>" + label + "</td><td>" + money(value) + "</td><td>" +
    money(value / periods) + "</td></tr>").join("");
  const bonusBox = document.getElementById("bonusSummary");
  if (bonusBox) {
    bonusBox.innerHTML = r.bonus
      ? "<h3>Bonus breakdown</h3><p>Bonus " + money(r.bonus.gross) +
        ": federal withholding " + money(r.bonus.federal) + ", FICA " + money(r.bonus.fica) +
        ", state " + money(r.bonus.state) + ", local and premiums " +
        money(r.bonus.local + r.bonus.items) + ". Net bonus " + money(r.bonus.net) + ".</p>"
      : "";
  }
  currentSummary = {
    title: st.name + " paycheck estimate 2026",
    inputs: [["State", st.name], ["Annual gross salary", money(inp.gross)],
      ["Pay frequency (periods a year)", periods], ["Filing status", inp.status],
      ["401(k) / 403(b) %", inp.k401Pct], ["Other pre-tax per year", money(inp.other)],
      ["Children under 17", inp.children], ["Other dependents", inp.otherDeps],
      ["W-4 Step 3 extra credits", money(inp.step3)], ["W-4 Step 4a other income", money(inp.step4a)],
      ["W-4 Step 4b deductions", money(inp.step4b)], ["W-4 Step 4c extra per paycheck", money(inp.step4c)],
      ["Bonus", money(inp.bonus)], ["Bonus method", inp.bonusMethod]],
    rows: rows.map(([label, value]) => [label, value, value / periods]),
    note: "Estimate only, not tax advice. Built in your browser from your current inputs."
  };
}
function copySummary() {
  if (!currentSummary) return;
  const text = currentSummary.title + "\n" + currentSummary.rows
    .map(r => r[0] + ": " + money(r[1]) + " a year").join("\n");
  if (navigator.clipboard) navigator.clipboard.writeText(text);
}

/* Downloads: a real .xlsx (stored zip of spreadsheet parts) and a plain
   PDF, both assembled here from the current summary. No server involved. */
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
  for (const [name, text] of files) {
    const nameBytes = enc.encode(name), data = enc.encode(text);
    const crc = crc32(data);
    const local = new DataView(new ArrayBuffer(30));
    local.setUint32(0, 0x04034b50, true); local.setUint16(4, 20, true);
    local.setUint32(14, crc, true);
    local.setUint32(18, data.length, true); local.setUint32(22, data.length, true);
    local.setUint16(26, nameBytes.length, true);
    chunks.push(new Uint8Array(local.buffer), nameBytes, data);
    const cen = new DataView(new ArrayBuffer(46));
    cen.setUint32(0, 0x02014b50, true); cen.setUint16(4, 20, true); cen.setUint16(6, 20, true);
    cen.setUint32(16, crc, true);
    cen.setUint32(20, data.length, true); cen.setUint32(24, data.length, true);
    cen.setUint16(28, nameBytes.length, true); cen.setUint32(42, offset, true);
    central.push(new Uint8Array(cen.buffer), nameBytes);
    offset += 30 + nameBytes.length + data.length;
  }
  const centralSize = central.reduce((a, c) => a + c.length, 0);
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true);
  end.setUint16(8, files.length, true); end.setUint16(10, files.length, true);
  end.setUint32(12, centralSize, true); end.setUint32(16, offset, true);
  return new Blob([...chunks, ...central, new Uint8Array(end.buffer)],
    { type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" });
}
const xmlEsc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
function downloadExcel() {
  if (!currentSummary) return;
  const lines = [[currentSummary.title], [], ["Inputs", "Value"],
    ...currentSummary.inputs, [], ["Item", "Per year", "Per paycheck"],
    ...currentSummary.rows, [], [currentSummary.note]];
  const sheetRows = lines.map((row, i) => {
    const cells = row.map((cell, j) => {
      const ref = String.fromCharCode(65 + j) + (i + 1);
      return typeof cell === "number"
        ? '<c r="' + ref + '"><v>' + cell.toFixed(2) + "</v></c>"
        : '<c r="' + ref + '" t="inlineStr"><is><t>' + xmlEsc(cell) + "</t></is></c>";
    }).join("");
    return '<row r="' + (i + 1) + '">' + cells + "</row>";
  }).join("");
  const blob = zipStore([
    ["[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>'],
    ["_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'],
    ["xl/workbook.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Paycheck estimate" sheetId="1" r:id="rId1"/></sheets></workbook>'],
    ["xl/_rels/workbook.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>'],
    ["xl/worksheets/sheet1.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>' + sheetRows + "</sheetData></worksheet>"]
  ]);
  saveBlob(blob, "paycheck-estimate.xlsx");
}
function downloadPDF() {
  if (!currentSummary) return;
  const lines = [currentSummary.title, "", "Inputs"];
  for (const [k, v] of currentSummary.inputs) lines.push(k + ": " + v);
  lines.push("", "Summary");
  for (const [label, annual, per] of currentSummary.rows)
    lines.push(label + ": " + money(annual) + " a year, " + money(per) + " per paycheck");
  lines.push("", currentSummary.note);
  const esc = s => s.replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)");
  let content = "BT /F1 16 Tf 56 770 Td (" + esc(lines[0]) + ") Tj /F1 11 Tf";
  let first = true;
  for (const line of lines.slice(1)) {
    content += " 0 " + (first ? -26 : -16) + " Td (" + esc(line) + ") Tj";
    first = false;
  }
  content += " ET";
  const objects = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
    "<< /Length " + content.length + " >>\nstream\n" + content + "\nendstream",
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
  ];
  let pdf = "%PDF-1.4\n";
  const offsets = [];
  objects.forEach((body, i) => {
    offsets.push(pdf.length);
    pdf += (i + 1) + " 0 obj\n" + body + "\nendobj\n";
  });
  const xref = pdf.length;
  pdf += "xref\n0 " + (objects.length + 1) + "\n0000000000 65535 f \n";
  for (const off of offsets) pdf += String(off).padStart(10, "0") + " 00000 n \n";
  pdf += "trailer\n<< /Size " + (objects.length + 1) + " /Root 1 0 R >>\nstartxref\n" + xref + "\n%%EOF";
  saveBlob(new Blob([pdf], { type: "application/pdf" }), "paycheck-estimate.pdf");
}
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
  const rate = num("rate"), hours = num("hours");
  const multEl = document.getElementById("mult");
  if (!multEl) return;
  const mult = parseFloat(multEl.value);
  const regular = Math.min(hours, 40), extra = Math.max(0, hours - 40);
  const regPay = regular * rate, otPay = extra * rate * mult;
  const premium = extra * rate * (mult - 1);
  document.getElementById("otTotal").textContent = money(regPay + otPay);
  document.getElementById("otRows").innerHTML =
    "<tr><td>Regular pay (" + regular + " hours)</td><td>" + money(regPay) + "</td></tr>" +
    "<tr><td>Overtime pay (" + extra + " hours at " + mult + "x)</td><td>" + money(otPay) + "</td></tr>" +
    "<tr><td>Overtime premium portion</td><td>" + money(premium) + "</td></tr>" +
    "<tr><td>Gross pay for the week</td><td>" + money(regPay + otPay) + "</td></tr>";
  currentSummary = { title: "Overtime pay estimate",
    inputs: [["Hourly rate", money(rate)], ["Total hours this week", hours], ["Multiplier", mult + "x"]],
    rows: [["Regular pay", regPay, regPay], ["Overtime pay", otPay, otPay],
      ["Overtime premium portion", premium, premium], ["Gross pay for the week", regPay + otPay, regPay + otPay]],
    note: "Gross pay before taxes and deductions. Estimate only." };
}
function ntcalc() {
  const rate = num("ntrate"), otHours = num("nthours"), weeks = num("ntweeks");
  const statusEl = document.getElementById("ntstatus");
  if (!statusEl) return;
  const joint = statusEl.value === "joint";
  const magi = num("ntmagi");
  const qualified = rate * 0.5 * otHours * weeks;
  const cap = joint ? 25000 : 12500;
  let deduction = Math.min(qualified, cap);
  const threshold = joint ? 300000 : 150000;
  if (magi > threshold) deduction = Math.max(0, deduction - Math.floor((magi - threshold) / 1000) * 100);
  document.getElementById("ntTotal").textContent = money(deduction);
  document.getElementById("ntRows").innerHTML =
    "<tr><td>Qualified overtime premium</td><td>" + money(qualified) + "</td></tr>" +
    "<tr><td>Deduction cap</td><td>" + money(cap) + "</td></tr>" +
    "<tr><td>Estimated deduction</td><td>" + money(deduction) + "</td></tr>";
  currentSummary = { title: "No tax on overtime deduction estimate 2026",
    inputs: [["Hourly rate", money(rate)], ["Overtime hours a week", otHours],
      ["Weeks with overtime", weeks], ["Filing status", joint ? "Married filing jointly" : "Single / head of household"],
      ["Modified adjusted gross income", money(magi)]],
    rows: [["Qualified overtime premium", qualified, qualified],
      ["Deduction cap", cap, cap], ["Estimated deduction", deduction, deduction]],
    note: "Deduction estimate only. Qualified overtime is the FLSA-required premium portion; see IRS FS-2026-13." };
}

/* State rail tabs on the hub */
document.addEventListener("DOMContentLoaded", () => {
  calc(); overtime(); ntcalc();
  const box = document.getElementById("calc");
  if (box) box.addEventListener("input", calc);
  const tabs = document.querySelector("[data-tabs]");
  if (tabs) {
    tabs.querySelectorAll(".rail-nav a").forEach(link => {
      link.addEventListener("click", event => {
        if (window.innerWidth > 900) event.preventDefault();
        tabs.querySelectorAll(".rail-nav a").forEach(a => a.classList.remove("on"));
        link.classList.add("on");
        const set = (sel, value) => { const el = tabs.querySelector(sel); if (el) el.textContent = value; };
        set(".rail-lab", link.dataset.name + " take-home · $75,000 salary");
        set(".rail-big", link.dataset.bi);
        set(".rail-keep", "every 2 weeks · " + link.dataset.keep + " keep");
        set(".rail-desc", link.dataset.name + ": " + link.dataset.desc + ".");
        set(".rail-month", link.dataset.month);
        set(".rail-tax", link.dataset.tax);
        const bar = tabs.querySelector(".rail-bar i");
        if (bar) bar.style.width = link.dataset.keep;
        const cta = tabs.querySelector(".rail-cta");
        if (cta) { cta.href = link.getAttribute("href"); cta.textContent = "Open " + link.dataset.name + " calculator →"; }
      });
    });
  }
  /* Premium arrows scrolling the homepage state photo tabs */
  const fan = document.querySelector(".photo-fan");
  const fanArrows = document.querySelectorAll("[data-fan-scroll]");
  if (fan && fanArrows.length) {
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
});

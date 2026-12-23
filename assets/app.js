"use strict";
(() => {
const PROVIDERS = {
  avalai: {
    name: "اول‌ای‌آی", latin: "AvalAI", url: "https://avalai.ir/", src: "https://docs.avalai.ir/fa/pricing",
    tag: "قیمت دلاری", billing: "پرداخت به ازای مصرف؛ قیمت دلاری برابر تعرفهٔ رسمی (کارمزد ۰٪، به‌جز چند مدل با ۱۵٪)",
    free: "تا ۲۰۰ هزار تومان اعتبار API هدیه با تأیید شمارهٔ موبایل",
    plan: "دستیار رایگان؛ اشتراک «پلاس» ۵۷۹٬۰۰۰ تومان در ماه",
    pros: ["بیشترین تعداد مدل (بیش از ۴۴۰ مدل از ۲۶ سازنده)", "بسته‌های اعتباری با ۲۰ تا ۴۰٪ اعتبار بیشتر", "فهرست قیمت عمومی و ماشین‌خوان"],
    note: "برای ادامهٔ سرویس، نگه‌داشتن حداقل ۱۰۰ هزار تومان موجودی توصیه شده است."
  },
  gapgpt: {
    name: "گپ‌جی‌پی‌تی", latin: "GapGPT", url: "https://gapgpt.ir/", src: "https://gapgpt.ir/platform-v2/pricing",
    tag: "قیمت دلاری", billing: "API به ازای مصرف با قیمت دلاری؛ اشتراک ماهانهٔ تومانی برای چت",
    free: "چت رایگان محدود با چند مدل سبک و تولید تصویر Flux Schnell",
    plan: "اکو ۲۱۹ هزار، پلاس ۵۳۹ هزار، پرو ۱٬۶۹۹ هزار تومان در ماه",
    pros: ["اشتراک چت ارزان برای استفادهٔ روزمره", "ضمانت بازگشت وجه", "تحقیق عمیق، تولید تصویر و صدا در اشتراک"],
    note: "قیمت چند مدل (مثل DeepSeek V4 Pro) بالاتر از تعرفهٔ رسمی است."
  },
  liara: {
    name: "لیارا", latin: "Liara", url: "https://liara.ir/products/ai/", src: "https://liara.ir/products/ai/",
    tag: "قیمت دلاری + اشتراک", billing: "قیمت دلاری برابر تعرفهٔ سازنده، به‌اضافهٔ یک اشتراک ثابت ماهانه که اجباری است",
    free: "اعتبار هدیه در صفحهٔ محصول ذکر نشده",
    plan: "اشتراک اجباری: پایه (به اسم «میرزاخانی») ۸۲۵ هزار و حرفه‌ای (به اسم «تورینگ») ۱٬۴۷۵ هزار تومان در ماه",
    pros: ["زیرساخت ابری شناخته‌شده با پشتیبانی تیکتی", "لاگ کامل درخواست‌ها و نمودار مصرف", "دسترسی تیمی با کلیدهای جدا"],
    note: "هزینهٔ اشتراک جدا از مصرف توکن است؛ برای مصرف کم، سهم اشتراک از کل هزینه زیاد می‌شود."
  },
  metis: {
    name: "متیس", latin: "Metis", url: "https://metisai.ir/", src: "https://docs.metisai.ir/pricing/",
    tag: "قیمت دلاری", billing: "پرداخت به ازای مصرف؛ قیمت‌ها حدود ۱۰٪ بالاتر از تعرفهٔ رسمی و بر پایهٔ دلار بازار آزاد",
    free: "در صفحه‌های عمومی ذکر نشده",
    plan: "بدون اشتراک",
    pros: ["چت‌بات با پایگاه دانش (RAG) و ورک‌فلو بدون کد", "اتصال به n8n و ابزارهای کدنویسی", "کش توکن"],
    note: ""
  },
  bananaai: {
    name: "بنانا", latin: "BananaAI", url: "https://api.bananaai.ir/", src: "https://api.bananaai.ir/pricing",
    tag: "قیمت تومانی", billing: "هر اعتبار ۱٬۰۰۰ تومان؛ پرداخت به ازای مصرف (به‌اضافهٔ ۰٫۶۷٪ مالیات هنگام خرید)",
    free: "ذکر نشده",
    plan: "بدون اشتراک؛ حداقل خرید ۵۰۰ اعتبار (۵۰۰ هزار تومان)",
    pros: ["قوی در تولید تصویر، ویدیو و موسیقی (Kling، Seedance، Suno و…)", "فقط خروجی موفق هزینه دارد", "سرور MCP برای ابزارهای کدنویسی"],
    note: "تعداد مدل‌های متنی کمتر از بقیه است؛ تمرکز اصلی روی تصویر و ویدیو است."
  },
  apx24: {
    name: "اپکس‌۲۴", latin: "APX24", url: "https://apx24.ir/", src: "https://apx24.ir/pricing",
    tag: "قیمت تومانی", billing: "پرداخت به ازای مصرف به تومان؛ حداقل شارژ ۱۰۰ هزار تومان",
    free: "مدل‌های فارسی «دیبا» رایگان",
    plan: "چت پایه ۱٫۷۵، پلاس ۶، پرو ۱۵ و پرومکس ۳۰ دلار در ماه (به تومان با نرخ خود سرویس)",
    pros: ["سازگار با فرمت OpenAI و Anthropic (مناسب Claude Code و Codex)", "درخواست ناموفق هزینه ندارد", "پرداخت با درگاه بانکی و کارت‌به‌کارت"],
    note: "برای بعضی مدل‌ها چند «مسیر» با قیمت متفاوت هست؛ در جدول ارزان‌ترین مسیر استاندارد آمده است."
  },
  hoosha: {
    name: "هوشا", latin: "Hoosha", url: "https://hoosha.ai/", src: "https://hoosha.ai/pricing",
    tag: "اعتبار تومانی", billing: "اپ مصرفی با اعتبار پیش‌خرید؛ هر اعتبار ۲٬۳۲۲ تا ۲٬۷۷۶ تومان بسته به بسته (جدول با بستهٔ پایه حساب شده)",
    free: "۱۰ اعتبار رایگان چت در روز",
    plan: "بسته‌های Basic ۱٬۱۸ میلیون تا Ultra ۹٬۲۹ میلیون تومان؛ اعتبار بدون انقضا",
    pros: ["چت، عکس، ویدیو، موسیقی و دوبله در یک اپ", "اعتبار خریداری‌شده منقضی نمی‌شود", "بسته‌های بزرگ‌تر تا ۲۱٪ تخفیف"],
    note: "سرویس مصرفی است، نه API برنامه‌نویسی."
  },
  arvan: {
    name: "آروان‌کلاد", latin: "ArvanCloud", url: "https://www.arvancloud.ir/fa/products/aiaas/api", src: "https://www.arvancloud.ir/fa/pricing/aiaas",
    tag: "قیمت تومانی", billing: "پرداخت به ازای مصرف با قیمت ثابت تومانی؛ ساخت Endpoint رایگان",
    free: "در صفحهٔ محصول ذکر نشده",
    plan: "بدون پلن ثابت؛ فروش سازمانی جدا",
    pros: ["Endpoint اختصاصی و ایزوله برای هر مدل", "گاردریل (فیلتر محتوا، Jailbreak، حذف اطلاعات شخصی)", "پایگاه دانش و زیرساخت ابری کامل"],
    note: "قیمت‌های تومانی ثابت‌اند؛ با بالا رفتن دلار ممکن است یک‌باره به‌روز شوند."
  },
  oxygen: {
    name: "اکسیژن", latin: "OXY AI", url: "https://oxy-gen.ir/", src: "https://oxy-gen.ir/pricing",
    tag: "قیمت دلاری با نرخ ثابت خودش", billing: "دو روش: کیف پول به ازای مصرف (قیمت جدول) با حداقل شارژ ۱۰۰ هزار تومان، یا اشتراک ماهانه با سهمیهٔ API",
    free: "سهمیهٔ رایگان API برای مدل‌های سبک، جدا برای هر مدل",
    plan: "Oxy Plus: ۴۹۰ هزار تومان یک‌ماهه، ۱٬۴۷۰ هزار تومان سه‌ماهه",
    pros: ["سازگار با فرمت OpenAI، Anthropic و Responses (مناسب Claude Code و Cursor)", "چت فارسی روی وب و تلگرام با یک حساب", "محیط کدنویسی ابری"],
    note: "سقف خروجی بعضی مدل‌های کیف پول محدود است (مثلاً ۱۶ هزار توکن)؛ پیش از خرید در داشبورد ببینید."
  }
};
const ORDER = Object.keys(PROVIDERS);
const FAMILIES = {openai:"OpenAI", anthropic:"Anthropic", google:"Google", xai:"xAI", deepseek:"DeepSeek", qwen:"Qwen", zai:"Zhipu (GLM)", moonshot:"Moonshot (Kimi)", meta:"Meta", xiaomi:"Xiaomi", minimax:"MiniMax", mistral:"Mistral", perplexity:"Perplexity", image:"تصویر", other:"سایر"};
const PLANS = [
  ["اول‌ای‌آی","رایگان","۰","GPT-6 Luna، GPT-5.6 Luna، DeepSeek V4.1 Flash","همیشه رایگان + ۲۰۰ هزار تومان اعتبار API"],
  ["اول‌ای‌آی","پلاس","۵۷۹٬۰۰۰","Claude 5.5، GPT 6.1 Sol، GPT 6 Astra، Grok 4.7، Gemini 3.1 Pro و…","۱۰۰ هزار تومان اعتبار API همراه اشتراک"],
  ["گپ‌جی‌پی‌تی","اکو","۲۱۹٬۰۰۰","مدل‌های ChatGPT با سقف محدود، GPT-Image-2","جست‌وجوی وب و بارگذاری فایل"],
  ["گپ‌جی‌پی‌تی","پلاس","۵۳۹٬۰۰۰","+ Claude Sonnet، Gemini Flash، Grok، Perplexity","تحقیق عمیق، صدای پیشرفته، بدون تبلیغ"],
  ["گپ‌جی‌پی‌تی","پرو","۱٬۶۹۹٬۰۰۰","+ Claude Opus، GPT-Astra، تولید موسیقی","سهمیهٔ پیام ۳ برابر پلاس"],
  ["اپکس‌۲۴","چت پایه",{usd:1.75},"DeepSeek، Gemini، GLM، GPT (مدل‌های اقتصادی)","۲۸ میلیون توکن مؤثر در ماه، با API"],
  ["اپکس‌۲۴","چت پلاس",{usd:6},"مدل‌های اقتصادی و میانه","۹۶ میلیون توکن مؤثر در ماه، با API"],
  ["اپکس‌۲۴","چت پرو",{usd:15},"Claude و مدل‌های پرچم‌دار","۳۲ میلیون توکن مؤثر در ماه، با API"],
  ["اپکس‌۲۴","چت پرومکس",{usd:30},"همهٔ مدل‌ها، شامل Fable، Opus و Astra","۶۳ میلیون توکن مؤثر در ماه، با API"],
  ["اکسیژن","رایگان","۰","مدل‌های سبک مثل GPT-6 Luna، Grok 4.7، Gemini 3.8 Flash","سهمیهٔ پایهٔ چت در هر ۲۴ ساعت و سهمیهٔ API"],
  ["اکسیژن","Oxy Plus","۴۹۰٬۰۰۰","+ Claude Opus 5.5، GPT-6 Astra، Kimi K3.1 Pro و…","۶ برابر سهمیهٔ چت و ۳ برابر سهمیهٔ API؛ سه‌ماهه ۱٬۴۷۰٬۰۰۰ تومان"],
  ["لیارا","پایه (میرزاخانی)","۸۲۵٬۰۰۰","اشتراک اجباری؛ مصرف توکن جدا حساب می‌شود","۱۰ درخواست در ثانیه، لاگ ۳۰ روزه"],
  ["لیارا","حرفه‌ای (تورینگ)","۱٬۴۷۵٬۰۰۰","اشتراک اجباری؛ مصرف توکن جدا حساب می‌شود","۱۰۰ درخواست در ثانیه، لاگ ۶۰ روزه"],
  ["هوشا","Basic","۱٬۱۸۰٬۰۰۰","۴۲۵ اعتبار؛ همهٔ مدل‌ها","اعتبار بدون انقضا"],
  ["هوشا","Plus","۲٬۲۹۰٬۰۰۰","۸۶۵ اعتبار؛ همهٔ مدل‌ها","۱۰٪ تخفیف نسبت به Basic"],
  ["هوشا","Pro","۴٬۵۹۰٬۰۰۰","۱٬۹۲۰ اعتبار؛ همهٔ مدل‌ها","۱۸٪ تخفیف"],
  ["هوشا","Ultra","۹٬۲۹۰٬۰۰۰","۴٬۰۰۰ اعتبار؛ همهٔ مدل‌ها","۲۱٪ تخفیف"],
  ["آروان‌کلاد","—","بدون اشتراک","پرداخت فقط به ازای مصرف",""],
  ["متیس","—","بدون اشتراک","پرداخت فقط به ازای مصرف",""],
  ["بنانا","—","بدون اشتراک","حداقل شارژ ۵۰۰ هزار تومان",""]
];
const LIARA_PLAN = 825000;
const DEFAULT_MODEL = "claude-opus-5-5";
const FLAGSHIP = ["claude-opus-5-5", "gpt-6-3-astra", "gemini-4-argon", "claude-sonnet-5-5", "gpt-6-2-sol", "grok-4-7", "deepseek-v4-pro", "gemini-3-8-flash"];
const DEFAULT_RATE = 287000;

const $ = s => document.querySelector(s);
// accept Persian/Arabic digits and separators in number boxes
const toNum = v => parseFloat(String(v).replace(/[۰-۹]/g, d => "۰۱۲۳۴۵۶۷۸۹".indexOf(d)).replace(/[٠-٩]/g, d => "٠١٢٣٤٥٦٧٨٩".indexOf(d)).replace(/[٬,\s]/g, "").replace(/[٫\/]/g, "."));
const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;
const fa = new Intl.NumberFormat("fa-IR");
const fa2 = new Intl.NumberFormat("fa-IR", {maximumFractionDigits: 2});
const fa4 = new Intl.NumberFormat("fa-IR", {maximumSignificantDigits: 3});
let REF = {};
const link = p => `go/${p}/`;
const ON = new Set(JSON.parse(localStorage.getItem("prov2") || "null") || ORDER.filter(p => p !== "hoosha"));
const act = () => ORDER.filter(p => ON.has(p));
const isSus = (m, p) => !!(m.s && m.s.includes(p));
const hasPage = m => Object.keys(m.p).length >= 2 && m.family !== "image";
const FLAG = `<span class="flag" title="این عدد با قیمت معمول همین سرویس جور نیست؛ احتمالاً در سایت سرویس اشتباه درج شده و در رتبه‌بندی حساب نمی‌شود">عدد مشکوک</span>`;
let LIVE = null;
const state = {view: localStorage.getItem("view") || "io", rate: DEFAULT_RATE, cur: localStorage.getItem("cur") || "toman", sort: null, data: null};

const BRAND = {gpt:"GPT", deepseek:"DeepSeek", glm:"GLM", mimo:"MiMo", minimax:"MiniMax", qwen:"Qwen", kimi:"Kimi", llama:"Llama", grok:"Grok", claude:"Claude", gemini:"Gemini", gemma:"Gemma", sonar:"Sonar", mistral:"Mistral", muse:"Muse"};
function prettyName(id) {
  const t = id.split("-"); const out = [];
  for (const w of t) {
    const prev = out[out.length - 1];
    if (/^\d+$/.test(w) && prev && /\d$/.test(prev) && w.length <= 2) { out[out.length - 1] = prev + "." + w; continue; }
    const m = w.match(/^([a-z]+)(\d.*)$/);
    if (m && BRAND[m[1]]) { out.push(BRAND[m[1]] + m[2]); continue; }
    out.push(BRAND[w] || (/^v\d/.test(w) ? w.toUpperCase() : w.charAt(0).toUpperCase() + w.slice(1)));
  }
  return out.join(" ");
}

// price in Toman per 1M tokens
function toman(m, prov, k) {
  const v = m.p[prov]; if (!v || v[k] == null) return null;
  return state.data.currency[prov] === "usd" ? v[k] * state.rate : v[k];
}
function official(m, k) { // USD official reference: AvalAI (0% fee) then Liara
  for (const p of ["avalai", "liara"]) if (m.p[p]) return m.p[p][k];
  return null;
}
function show(tomanVal, compact) {
  if (tomanVal == null) return "—";
  if (state.cur === "usd") { const u = tomanVal / state.rate; return "$" + (u >= 100 ? u.toFixed(0) : u >= 1 ? u.toFixed(2) : u.toPrecision(2)); }
  if (compact && tomanVal >= 1e6) return fa2.format(tomanVal / 1e6) + " میلیون";
  if (compact && tomanVal >= 1e4) return fa.format(Math.round(tomanVal / 1000)) + " هزار";
  return fa.format(Math.round(tomanVal));
}
function fmt(t) { // readable price with unit, for table cells
  if (t == null) return "—";
  if (state.cur === "usd") { const u = t / state.rate; return "$" + (u >= 100 ? u.toFixed(0) : u >= 1 ? u.toFixed(2) : u.toPrecision(2)); }
  if (t >= 1e6) return new Intl.NumberFormat("fa-IR", {maximumFractionDigits: t >= 1e7 ? 1 : 2}).format(t / 1e6) + " میلیون";
  if (t >= 1e3) return new Intl.NumberFormat("fa-IR", {maximumFractionDigits: t >= 1e4 ? 0 : 1}).format(t / 1e3) + " هزار";
  return fa.format(Math.round(t));
}
function priceHTML(m, p) {
  const i = toman(m, p, 0), o = toman(m, p, 1);
  if (state.view === "avg") return `<span class="kv one"><b>${fmt((i * 3 + o) / 4)}</b></span>`;
  return `<span class="kv"><i>ورودی</i><b>${fmt(i)}</b></span><span class="kv"><i>خروجی</i><b>${fmt(o)}</b></span>`;
}
function showK(t) { // (legacy) thousand toman, or USD
  if (t == null) return "—";
  if (state.cur === "usd") { const u = t / state.rate; return "$" + (u >= 100 ? u.toFixed(0) : u >= 1 ? u.toFixed(2) : u.toPrecision(2)); }
  const k = t / 1000;
  return k >= 10 ? fa.format(Math.round(k)) : fa.format(Math.round(k * 10) / 10);
}
function moneyLong(t) {
  if (state.cur === "usd") return "$" + (t / state.rate).toLocaleString("en-US", {maximumFractionDigits: 2});
  return fa.format(Math.round(t)) + " تومان";
}
const blended = (m, p) => { const i = toman(m, p, 0), o = toman(m, p, 1); return i == null || o == null ? null : i * 3 + o; };

function renderStats() {
  const ms = state.data.models;
  const shared = ms.filter(m => Object.keys(m.p).length >= 2).length;
  $("#stats").innerHTML = [
    [fa.format(ORDER.length), "سرویس ایرانی"],
    [fa.format(ms.length), "مدل قیمت‌گذاری‌شده"],
    [fa.format(shared), "مدل مشترک بین چند سرویس"]
  ].map(([b, s]) => `<div class="stat"><b>${b}</b><span>${s}</span></div>`).join("");
  $("#updated").textContent = state.data.updated.replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]).replace(/-/g, "/");
}

function renderHero() {
  const picks = ["claude-sonnet-5-5", "gpt-6-2-sol", "gemini-3-8-flash"];
  $("#pill-count").textContent = fa.format(ORDER.length);
  $("#hero-cards").innerHTML = picks.map(id => {
    const m = state.data.models.find(x => x.id === id); if (!m) return "";
    const rows = act().filter(p => !isSus(m, p)).map(p => ({p, b: blended(m, p), o: toman(m, p, 1)})).filter(r => r.b != null).sort((a, b) => a.b - b.b);
    if (rows.length < 2) return "";
    const best = rows[0], worst = rows[rows.length - 1];
    const save = Math.round((1 - best.b / worst.b) * 100);
    return `<a class="hcard" href="models/${id}/" data-model="${id}"><span class="k">ارزان‌ترین برای</span><span class="m">${prettyName(id)}</span>
      <span class="v">${show(best.o, true)} <small>${state.cur === "usd" ? "" : "تومان "}/ میلیون توکن خروجی</small></span>
      <span class="who">${PROVIDERS[best.p].name}</span><span class="save">${fa.format(save)}٪ ارزان‌تر از گران‌ترین سرویس</span></a>`;
  }).join("");
}

function renderCalc() {
  const sel = $("#c-model");
  if (!sel.options.length) {
    const ms = state.data.models.filter(m => Object.keys(m.p).length >= 3 && m.family !== "image")
      .sort((a, b) => a.family.localeCompare(b.family) || a.id.localeCompare(b.id, "en", {numeric: true}));
    const groups = {};
    ms.forEach(m => (groups[m.family] ||= []).push(m));
    sel.innerHTML = Object.entries(groups).map(([f, list]) =>
      `<optgroup label="${FAMILIES[f] || f}">${list.map(m => `<option value="${m.id}">${prettyName(m.id)}</option>`).join("")}</optgroup>`).join("");
    const want = new URLSearchParams(location.search).get("model");
    sel.value = (ms.find(m => m.id === want) || ms.find(m => m.id === DEFAULT_MODEL) || ms[0]).id;
  }
  const m = state.data.models.find(x => x.id === sel.value);
  const inM = Math.max(0, toNum($("#c-in").value) || 0), outM = Math.max(0, toNum($("#c-out").value) || 0);
  const addLiara = $("#c-liara").checked;
  const rows = act().map(p => {
    const i = toman(m, p, 0), o = toman(m, p, 1);
    if (i == null || o == null) return {p, cost: null};
    let cost = i * inM + o * outM;
    if (p === "liara" && addLiara) cost += LIARA_PLAN;
    return {p, cost, sus: isSus(m, p)};
  }).sort((a, b) => (a.cost == null) - (b.cost == null) || (!!a.sus - !!b.sus) || a.cost - b.cost);
  const max = Math.max(...rows.map(r => r.cost || 0)) || 1;
  const best = rows[0] && !rows[0].sus ? rows[0].cost : null;
  const list = $("#c-out-list");
  const before = {};
  list.querySelectorAll("li[data-p]").forEach(li => before[li.dataset.p] = li.getBoundingClientRect().top);
  list.innerHTML = rows.map((r, idx) => {
    const P = PROVIDERS[r.p];
    if (r.cost == null) return `<li class="na" data-p="${r.p}"><span class="rank">–</span><span class="name">${P.name}<small>این مدل را ارائه نمی‌دهد</small></span><span class="cost">—</span></li>`;
    const extra = r.sus ? "" : idx === 0 ? "ارزان‌ترین" : best > 0 ? `${fa.format(Math.round((r.cost / best - 1) * 100))}٪ گران‌تر از ارزان‌ترین` : "";
    return `<li class="${idx === 0 && !r.sus ? "first" : ""}${r.sus ? " na" : ""}" data-p="${r.p}"><span class="bar" style="width:${(r.cost / max * 100).toFixed(1)}%"></span><span class="rank">${fa.format(idx + 1)}</span><span class="name"><a href="${link(r.p)}" rel="noopener sponsored" target="_blank">${P.name}</a> <bdi>${P.latin}</bdi><small>${extra}${r.p === "liara" && addLiara ? " · با اشتراک ماهانهٔ ۸۲۵ هزار تومانی" : ""}${r.sus ? FLAG : ""}</small></span><span class="cost">${moneyLong(r.cost)}</span></li>`;
  }).join("");
  if (!REDUCED) list.querySelectorAll("li[data-p]").forEach(li => {
    const b = before[li.dataset.p]; if (b == null) return;
    const dy = b - li.getBoundingClientRect().top; if (Math.abs(dy) < 1) return;
    li.animate([{transform: `translateY(${dy}px)`}, {transform: "none"}], {duration: 320, easing: "cubic-bezier(.77,0,.175,1)"});
  });
}

function renderTable() {
  const q = $("#q").value.trim().toLowerCase().replace(/\./g, "-");
  const fam = $("#fam").value, onlyShared = $("#shared").checked;
  let ms = state.data.models.filter(m =>
    (!q || m.id.includes(q) || prettyName(m.id).toLowerCase().includes(q.replace(/-/g, " "))) &&
    (!fam || m.family === fam) && (!onlyShared || Object.keys(m.p).length >= 2));
  const cols = act();
  const info = m => {
    const r = cols.filter(p => !isSus(m, p)).map(p => ({p, b: blended(m, p)})).filter(x => x.b != null).sort((a, b) => a.b - b.b);
    return r.length ? {best: r[0], save: r.length > 1 ? 1 - r[0].b / r[r.length - 1].b : 0, n: r.length} : null;
  };
  const order = $("#order").value;
  if (state.sort) {
    const p = state.sort;
    ms = ms.slice().sort((a, b) => (blended(a, p) ?? Infinity) - (blended(b, p) ?? Infinity));
  } else if (order === "cheap") {
    ms = ms.slice().sort((a, b) => (info(a)?.best.b ?? Infinity) - (info(b)?.best.b ?? Infinity));
  } else if (order === "save") {
    ms = ms.slice().sort((a, b) => (info(b)?.save ?? -1) - (info(a)?.save ?? -1));
  } else if (order === "name") {
    ms = ms.slice().sort((a, b) => prettyName(a.id).localeCompare(prettyName(b.id), "en", {numeric: true}));
  }
  const pinned = !state.sort && !order;
  if (pinned) {
    const top = FLAGSHIP.map(id => ms.find(m => m.id === id)).filter(Boolean);
    ms = [...top, ...ms.filter(m => !FLAGSHIP.includes(m.id))];
  }
  const nTop = pinned ? ms.filter(m => FLAGSHIP.includes(m.id)).length : 0;
  $("#prices thead").innerHTML = `<tr><th data-sort="">مدل<small>شناسه</small></th><th class="cheap-h" data-sort="">ارزان‌ترین<small>بین سرویس‌های روشن</small></th>${cols.map(p =>
    `<th data-sort="${p}" title="مرتب‌سازی بر اساس ارزانی در ${PROVIDERS[p].name}">${PROVIDERS[p].name}${state.sort === p ? " ▾" : ""}</th>`).join("")}</tr>`;
  const html = ms.slice(0, 400).map((m, rowIdx) => {
    const sep = nTop && rowIdx === nTop && ms.length > nTop ? `<tr class="sep"><td colspan="${cols.length + 2}">سایر مدل‌ها</td></tr>` : "";
    const head = nTop && rowIdx === 0 ? `<tr class="sep"><td colspan="${cols.length + 2}">مدل‌های پرچم‌دار و پرمصرف</td></tr>` : "";
    const bl = cols.map(p => blended(m, p));
    const valid = bl.filter((v, i) => v != null && !isSus(m, cols[i]));
    const min = valid.length > 1 ? Math.min(...valid) : null;
    const offI = official(m, 0);
    const star = pinned && FLAGSHIP.includes(m.id) ? `<span class="pin">پرچم‌دار</span>` : "";
    const nm = (hasPage(m) ? `<a href="models/${m.id}/"><bdi>${prettyName(m.id)}</bdi></a>` : `<bdi>${prettyName(m.id)}</bdi>`) + star;
    const inf = info(m);
    const cheap = inf ? `<td class="cheap" data-label="ارزان‌ترین"><a href="${link(inf.best.p)}" rel="noopener sponsored" target="_blank">${PROVIDERS[inf.best.p].name}</a>${priceHTML(m, inf.best.p)}${inf.n > 1 && inf.save >= 0.01 ? `<span class="save">${fa.format(Math.round(inf.save * 100))}٪ ارزان‌تر از گران‌ترین</span>` : inf.n === 1 ? `<span class="save">فقط یک سرویس</span>` : ""}</td>` : `<td class="cheap na">—</td>`;
    return `${head}${sep}<tr${star ? ' class="flag-row"' : ""}><td class="model">${nm}<small>${m.id}</small></td>${cheap}${cols.map((p, i) => {
      const iv = toman(m, p, 0), ov = toman(m, p, 1);
      if (iv == null) return `<td class="na" data-label="${PROVIDERS[p].name}">—</td>`;
      let diff = "";
      if (offI && m.p[p]) {
        const usdIn = state.data.currency[p] === "usd" ? m.p[p][0] : m.p[p][0] / state.rate;
        const pct = Math.round((usdIn / offI - 1) * 100);
        if (Math.abs(pct) >= 3) diff = `${fa.format(Math.abs(pct))}٪ ${pct > 0 ? "گران‌تر" : "ارزان‌تر"} از قیمت رسمی`;
      }
      const sus = isSus(m, p);
      return `<td class="${!sus && bl[i] === min ? "best" : ""}${sus ? " sus" : ""}" data-label="${PROVIDERS[p].name}"${diff ? ` title="${diff}"` : ""}>${priceHTML(m, p)}${sus ? FLAG : ""}</td>`;
    }).join("")}</tr>`;
  }).join("");
  $("#prices tbody").innerHTML = html || `<tr><td colspan="${cols.length + 2}">مدلی پیدا نشد.</td></tr>`;
  $("#count").textContent = `${fa.format(ms.length)} مدل. ${state.view === "avg"
    ? "هر عدد هزینهٔ یک میلیون توکن است، با فرض اینکه سه‌چهارم آن ورودی و یک‌چهارم خروجی باشد (مصرف معمول چت و API)."
    : "قیمت ورودی (متنی که می‌فرستید) و خروجی (پاسخ مدل) برای هر یک میلیون توکن."} ${state.cur === "usd" ? "به دلار." : "به تومان."} برای دیدن اختلاف با قیمت رسمی، نشانگر را روی هر خانه نگه دارید.`;
}

function renderCards() {
  $("#cards").innerHTML = ORDER.map(p => {
    const P = PROVIDERS[p];
    const ratios = [];
    let count = 0;
    for (const m of state.data.models) {
      if (!m.p[p]) continue; count++;
      if (p === "avalai") continue;
      const off = official(m, 0), offO = official(m, 1);
      if (!off || !offO || p === "liara" && !m.p.avalai) continue;
      const v = m.p[p], k = state.data.currency[p] === "usd" ? 1 : 1 / state.rate;
      ratios.push((v[0] * k * 3 + v[1] * k) / (off * 3 + offO));
    }
    ratios.sort((a, b) => a - b);
    const med = ratios.length ? ratios[Math.floor(ratios.length / 2)] : 1;
    const pct = Math.round((med - 1) * 100);
    const ratioTxt = p === "avalai" ? "برابر رسمی" : pct === 0 ? "برابر رسمی" : `<span class="signed"><span class="sgn">${pct > 0 ? "+" : "−"}</span><span>${fa.format(Math.abs(pct))}٪</span></span>`;
    const cls = p !== "avalai" && pct <= -3 ? "low" : pct >= 3 ? "high" : "";
    return `<article class="card">
      <h3><span>${P.name} <bdi>${P.latin}</bdi></span><a href="${link(p)}" rel="noopener sponsored" target="_blank">ورود به سایت</a></h3>
      <span class="tag">${P.tag}</span>
      <div class="ratio ${cls}">${ratioTxt} <small>نسبت به تعرفهٔ رسمی (میانه)</small></div>
      <dl>
        <dt>مدل در جدول</dt><dd>${fa.format(count)}</dd>
        <dt>آخرین بررسی</dt><dd>${state.data.checked && state.data.checked[p] ? state.data.checked[p].replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]).replace(/-/g, "/") + " (خودکار)" : "دستی"}</dd>
        <dt>صورت‌حساب</dt><dd>${P.billing}</dd>
        <dt>اشتراک</dt><dd>${P.plan}</dd>
        <dt>هدیه</dt><dd>${P.free}</dd>
      </dl>
      <ul>${P.pros.map(x => `<li>${x}</li>`).join("")}</ul>
      ${P.note ? `<p class="note">${P.note}</p>` : ""}
      <a class="tiny" href="${P.src}" rel="noopener" target="_blank">منبع قیمت‌ها</a>
    </article>`;
  }).join("");
}

function renderPlans() {
  const apxRate = (state.data.fx && state.data.fx.apx24) || state.rate;
  $("#plans-table").innerHTML = `<thead><tr><th>سرویس</th><th>پلن</th><th>قیمت ماهانه (تومان)</th><th>مدل‌ها / پوشش</th><th>توضیح</th></tr></thead><tbody>${
    PLANS.map(r => `<tr><td data-label="سرویس">${r[0]}</td><td data-label="پلن">${r[1]}</td><td class="pv" data-label="قیمت ماهانه (تومان)">${typeof r[2] === "object" ? `${fa.format(Math.round(r[2].usd * apxRate))}<small class="usd"> (${fa2.format(r[2].usd)} دلار، با نرخ خود سرویس)</small>` : r[2]}</td><td data-label="مدل‌ها / پوشش">${r[3]}</td><td data-label="توضیح">${r[4] || "—"}</td></tr>`).join("")}</tbody>`;
}

function renderFilter() {
  $("#prov-filter").innerHTML = `<span>سرویس‌ها در مقایسه:</span>` + ORDER.map(p =>
    `<button type="button" class="chip" data-p="${p}" aria-pressed="${ON.has(p)}"><span class="dot"></span>${PROVIDERS[p].name}${p === "hoosha" ? " (اپ مصرفی)" : ""}</button>`).join("");
}

function renderAll() { renderHero(); renderCalc(); renderTable(); renderCards(); }

function renderRateSrc() {
  const el = $("#rate-src");
  const base = "قیمت‌های دلاری با این نرخ به تومان تبدیل می‌شوند؛ نرخ شارژ هر سرویس را در پنل خودش ببینید.";
  if (!LIVE) { el.textContent = base; return; }
  const when = new Date(LIVE.at).toLocaleString("fa-IR", {dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Tehran"});
  const manual = localStorage.getItem("rateManual") === "1";
  el.innerHTML = manual
    ? `نرخ دستی شماست. نرخ روز بازار آزاد ${fa.format(LIVE.usd)} تومان است. <button type="button" class="linkish" id="rate-reset">برگرد به نرخ روز</button>`
    : `نرخ روز بازار آزاد از <a href="${LIVE.url}" target="_blank" rel="noopener">ارزبین</a> (میانگین خرید و فروش، ${when}). ${base}`;
  const r = $("#rate-reset");
  if (r) r.addEventListener("click", () => {
    localStorage.removeItem("rateManual"); localStorage.removeItem("rate");
    state.rate = LIVE.usd; $("#rate").value = fa.format(state.rate); renderRateSrc(); renderAll();
  });
}

function init(data, live) {
  state.data = data;
  LIVE = live && live.usd > 50000 ? live : null;
  const saved = +localStorage.getItem("rate");
  state.rate = localStorage.getItem("rateManual") === "1" && saved >= 1000 ? saved : (LIVE ? LIVE.usd : DEFAULT_RATE);
  renderRateSrc();
  $("#rate").value = fa.format(state.rate);
  document.querySelectorAll("#cur-seg button").forEach(b => b.classList.toggle("on", b.dataset.cur === state.cur));
  const fams = [...new Set(data.models.map(m => m.family))];
  $("#fam").innerHTML += fams.map(f => `<option value="${f}">${FAMILIES[f] || f}</option>`).join("");
  renderStats(); renderPlans(); renderFilter();
  localStorage.removeItem("cModel");
  renderAll();
  $("#prov-filter").addEventListener("click", e => {
    const b = e.target.closest("button[data-p]"); if (!b) return;
    const p = b.dataset.p;
    if (ON.has(p)) { if (ON.size > 2) ON.delete(p); } else ON.add(p);
    localStorage.setItem("prov2", JSON.stringify([...ON]));
    renderFilter(); renderAll();
  });
  const seg = $("#cur-seg"); const setSeg = () => seg.dataset.active = state.cur === "usd" ? "1" : "0"; setSeg();
  document.querySelectorAll("#cur-seg button").forEach(b => b.addEventListener("click", () => queueMicrotask(setSeg)));
  $("#hero-cards").addEventListener("click", e => {
    const c = e.target.closest(".hcard"); if (!c) return;
    $("#c-model").value = c.dataset.model; renderCalc();
  });
  const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } }), {rootMargin: "0px 0px -8% 0px"});
  document.querySelectorAll(".reveal").forEach(el => io.observe(el));

  $("#rate").addEventListener("input", e => { const v = toNum(e.target.value); if (v >= 1000) { state.rate = v; localStorage.setItem("rate", v); localStorage.setItem("rateManual", "1"); renderRateSrc(); renderAll(); } });
  document.querySelectorAll("#cur-seg button").forEach(b => b.addEventListener("click", () => {
    state.cur = b.dataset.cur; localStorage.setItem("cur", state.cur);
    document.querySelectorAll("#cur-seg button").forEach(x => x.classList.toggle("on", x === b)); renderAll();
  }));
  ["#c-model", "#c-in", "#c-out", "#c-liara"].forEach(s => $(s).addEventListener("input", renderCalc));
  ["#q", "#fam", "#shared"].forEach(s => $(s).addEventListener("input", renderTable));
  const vseg = $("#view-seg"); const setV = () => { vseg.dataset.active = state.view === "avg" ? "1" : "0"; vseg.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.view === state.view)); };
  setV();
  vseg.addEventListener("click", e => { const b = e.target.closest("button[data-view]"); if (!b) return; state.view = b.dataset.view; localStorage.setItem("view", state.view); setV(); renderTable(); });
  $("#order").addEventListener("input", () => { state.sort = null; renderTable(); });
  $("#prices thead").addEventListener("click", e => {
    const th = e.target.closest("th"); if (!th) return;
    if (th.classList.contains("cheap-h")) { state.sort = null; $("#order").value = "cheap"; }
    else { state.sort = th.dataset.sort || null; $("#order").value = ""; }
    renderTable();
  });
}

$("#theme").addEventListener("click", () => {
  const cur = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  const next = cur === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next; localStorage.setItem("theme", next);
});

Promise.all([
  fetch("data/prices.json", {cache: "no-cache"}).then(r => r.json()),
  fetch("data/referrals.json", {cache: "no-cache"}).then(r => r.ok ? r.json() : {}).catch(() => ({})),
  fetch("data/rate.json", {cache: "no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null)
]).then(([d, ref, live]) => { for (const [k, v] of Object.entries(ref)) if (typeof v === "string" && /^https:\/\//.test(v)) REF[k] = v; init(d, live); }).catch(() => {
  $("#c-out-list").innerHTML = "<li>بارگذاری داده‌ها ناموفق بود. صفحه را دوباره باز کنید.</li>";
});
})();

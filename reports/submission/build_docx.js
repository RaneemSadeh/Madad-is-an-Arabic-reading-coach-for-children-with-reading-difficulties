// Build the ADC26 participation file (Arabic, RTL):  node reports/submission/build_docx.js
// Reads measured numbers from reports/submission/numbers.json and the experiment metrics.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, ImageRun, LevelFormat, PageBreak, Footer, PageNumber, BorderStyle,
} = require("docx");

const ROOT = path.resolve(__dirname, "../..");
const N = JSON.parse(fs.readFileSync(path.join(__dirname, "numbers.json"), "utf8"));
const ring = JSON.parse(fs.readFileSync(path.join(ROOT, "experiments/2026-11-29_e11_ring_sim/metrics.json"), "utf8")).results;
const FONT = { ascii: "Arial", hAnsi: "Arial", cs: "Arial", eastAsia: "Arial" };

const run = (text, o = {}) => new TextRun({ text, rightToLeft: true, font: FONT, size: o.size || 23,
  sizeComplexScript: o.size || 23, bold: o.bold, boldComplexScript: o.bold, color: o.color, italics: o.italic });
const P = (content, o = {}) => new Paragraph({
  bidirectional: true, alignment: o.align || AlignmentType.BOTH, spacing: { after: o.after ?? 120, line: 300 },
  children: (Array.isArray(content) ? content : [content]).map(c => typeof c === "string" ? run(c, o) : c),
  ...(o.numbering ? { numbering: o.numbering } : {}),
});
const B = (content, o = {}) => P(content, { ...o, numbering: { reference: "bul", level: 0 }, after: 60 });
const H1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, bidirectional: true, alignment: AlignmentType.START,
  children: [run(t, { size: 32, bold: true, color: "1F4E79" })] });
const H2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, bidirectional: true, alignment: AlignmentType.START,
  children: [run(t, { size: 26, bold: true, color: "2E75B6" })] });
const IMG = (file, w, h, caption) => [
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png",
    data: fs.readFileSync(path.join(ROOT, file)), transformation: { width: w, height: h } })] }),
  P(caption, { align: AlignmentType.CENTER, size: 19, italic: true, color: "555555" }),
];

const TABLE_W = 9000;
function T(header, rows, widths) {
  const sum = widths.reduce((a, b) => a + b, 0);
  const ws = widths.map(w => Math.round(w * TABLE_W / sum));
  ws[ws.length - 1] += TABLE_W - ws.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB" };
  const cell = (t, i, head) => new TableCell({
    width: { size: ws[i], type: WidthType.DXA },
    borders: { top: border, bottom: border, left: border, right: border },
    shading: head ? { type: ShadingType.CLEAR, fill: "DDEBF7", color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 80, right: 80 },
    children: [P(String(t), { size: 20, bold: head, align: AlignmentType.CENTER, after: 0 })],
  });
  return new Table({
    width: { size: TABLE_W, type: WidthType.DXA }, columnWidths: ws, visuallyRightToLeft: true,
    rows: [new TableRow({ tableHeader: true, children: header.map((h, i) => cell(h, i, true)) }),
      ...rows.map(r => new TableRow({ children: r.map((c, i) => cell(c, i, false)) }))],
  });
}
const gap = () => P("", { after: 60 });
const pct = x => (x == null ? "—" : `${(100 * x).toFixed(1)}%`);

// ---------------------------------------------------------------- content
const c = [];
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 2200, after: 300 },
  children: [run("مَدَد", { size: 72, bold: true, color: "1F4E79" })] }));
c.push(P("مدرّب قراءة عربي ذكي يستمع إلى الطفل ويرى الكلمة تحت إصبعه، ويقترح على المختص مسودة خطة",
  { align: AlignmentType.CENTER, size: 30, bold: true }));
c.push(P("مشاركة في المؤتمر السنوي الثاني «الدسلكسيا والذكاء الاصطناعي» ADC26 — الجمعية الكويتية للدسلكسيا",
  { align: AlignmentType.CENTER, size: 22, color: "555555" }));
c.push(P("الباحثة: Raneem Sa'deh (رنيم)   ·   الجهة: جامعة الحسين التقنية (HTU)، عمّان، الأردن",
  { align: AlignmentType.CENTER, size: 22, color: "555555" }));
c.push(P("الشيفرة: github.com/RaneemSadeh/MADAD-an-Arabic-reading-coach-for-children-with-reading-difficulties",
  { align: AlignmentType.CENTER, size: 18, color: "555555" }));
c.push(P("«مَدَد» أداة تدريب وفرز، لا تشخيص. نتائجها مؤشرات قراءة تساعد المعلّم والمختص، وليست حكمًا على الطفل.",
  { align: AlignmentType.CENTER, size: 22, bold: true, color: "C00000" }));
c.push(new Paragraph({ children: [new PageBreak()] }));

// 1 abstract
const form = fs.readFileSync(path.join(__dirname, "FORM_AR.md"), "utf8");
const sec = (h, next) => form.split(h)[1].split("\n").slice(1).join("\n").split(next)[0].replace(/\n---\s*$/,"").trim();
const abstract = sec("## 3. الملخص", "## 4.")
  .replace("[PER]", N.e1_per != null ? pct(N.e1_per) : "(قيد القياس)")
  .replace("[عدد]", N.e1_best ? String(N.e1_best.fa100) : "(قيد القياس)");
c.push(H1("1. الملخص"));
const md = t => t.split("**").map((x, i) => run(x, { bold: i % 2 === 1 }));
abstract.split(/\n\s*\n/).forEach(par => c.push(P(md(par.trim()))));

// 2 problem
c.push(H1("2. المشكلة"));
const prob = sec("## 4. وصف المشكلة التي يعالجها التطبيق", "## 5.").split("\n");
prob.filter(l => /^\d\.\s/.test(l)).forEach(l => {
  const m = l.replace(/^\d\.\s*/, "").match(/^\*\*(.+?)\*\*\s*(.*)$/);
  c.push(B(m ? [run(m[1] + " ", { bold: true }), run(m[2])] : l.slice(2)));
});

// 3 solution
c.push(H1("3. الحل: كيف يعمل «مَدَد»"));
c.push(P("يعمل النظام في حلقة يومية قصيرة (10–15 دقيقة): يشير الطفل بإصبعه، وهو يلبس الخاتم، إلى الكلمة ويقرؤها بصوت عالٍ. يعرف النظام الكلمة المقصودة من الكاميرا، ويعرف شكلها الصحيح المشكول من نص الصفحة، فيقارن نطق الطفل بالأصوات المتوقعة. ثم يحدّث سُلّم التشكيل لكل مهارة، ويجدول المراجعة، ويلخّص التقدّم للمعلّم والمختص."));
IMG("docs/figures/journey.png", 600, 407, "شكل 1: لحظة قراءة واحدة: الطفل يشير ويقرأ، ومَدَد يرى الكلمة ويسمع كل صوت، ثم يتكيّف المدرّب ويتلقى المختص مسودة خطة.").forEach(x => c.push(x));
const role = sec("## 5. دور الذكاء الاصطناعي في الحل", "**مكوّنات مخطط لها").split("\n");
const planned = form.split("**مكوّنات مخطط لها")[1].split("\n").filter(l => l.startsWith("- "));
c.push(H2("مكوّنات الذكاء الاصطناعي"));
const rich = t => { const m = t.match(/^\*\*(.+?)\*\*\s*(.*)$/); return m ? [run(m[1] + " ", { bold: true }), run(m[2])] : [run(t.replace(/\*\*/g, ""))]; };
role.forEach(l => {
  if (/^\d\./.test(l)) c.push(B(rich(l.replace(/^\d\.\s*/, ""))));
  else if (/^\s+- /.test(l)) c.push(P(md(l.trim().slice(2)), { size: 21, after: 40 }));
});
c.push(H2("مكوّنات مخطط لها (لم تُبنَ بعد ولا تدخل في الأرقام المنشورة)"));
planned.forEach(l => c.push(B(rich(l.slice(2)))));
IMG("docs/figures/listener.png", 600, 386, "شكل 2: نموذج الاستماع: الصوت ← XLS-R المجمّد ← طبقة TCN ← احتمالات 68 صوتًا ← محاذاة قسرية مع كلمة الصفحة ← تقييم جودة النطق (GOP).").forEach(x => c.push(x));
IMG("reports/figures/ring_demo_example.png", 420, 322, "شكل 3: العرض الحي لخاتم الكاميرا. الإطار الأخضر حول الكلمة فوق طرف الإصبع (النقطة الحمراء)، وتظهر تحته الكلمة المشكولة من نص الصفحة والأصوات التي يتوقع نموذج الاستماع سماعها.").forEach(x => c.push(x));
if (fs.existsSync(path.join(ROOT, "reports/figures/e1_result_card.png")))
  IMG("reports/figures/e1_result_card.png", 560, 170, "شكل 4: بطاقة نتيجة الاستماع: الكلمة الخضراء قُرئت كما كُتبت، والحمراء تحتاج إلى مراجعة مع نوع الخطأ.").forEach(x => c.push(x));

// 4 data, ethics, licences
c.push(H1("4. البيانات والأخلاقيات والتراخيص"));
[
  ["لا بيانات أطفال في التدريب: ", "دُرّب نموذج الاستماع على أصوات بالغين متطوعين فقط، واستُبعدت فئة «المراهقين» احتياطًا. تجربة الأطفال تحتاج إلى موافقة وليّ الأمر ولجنة أخلاقيات."],
  ["فصل المتحدثين: ", "لا يظهر أي متحدث في التدريب والاختبار معًا، ويتحقق برنامج التدريب من ذلك تلقائيًا."],
  ["أرقام صادقة: ", "لا يُنشر أي رقم مقيس على صوت مُصطنع. وتُوسم كل نتيجة محاكاة بأنها محاكاة."],
  ["تراخيص مفتوحة فقط: ", "Common Voice العربية (CC0)، XLS-R (Apache-2.0)، CATT (مفتوح المصدر)، RapidOCR وPaddleOCR (Apache-2.0)، خط Noto (OFL). أما بيانات IqraEval فترخيصها غير تجاري (CC-BY-NC)، فاستُخدمت للمقارنة المرجعية فقط، لا للتدريب."],
  ["خصوصية: ", "يعمل النظام على جهاز عادي دون إرسال صوت الطفل أو صورته إلى الإنترنت."],
].forEach(([a, b]) => c.push(B([run(a, { bold: true }), run(b)])));
c.push(gap());
c.push(T(["المجموعة", "المقاطع", "الساعات", "المتحدثون"],
  [["التدريب", "44,099", "50.96", "476"], ["التطوير", "9,986", "12.31", "58"], ["الاختبار", "10,021", "12.13", "956"]],
  [3, 2, 2, 2]));
c.push(P("جدول 1: بيانات Common Voice العربية بعد الفصل بين المتحدثين واستبعاد فئة المراهقين.", { size: 19, italic: true, align: AlignmentType.CENTER }));

// 5 measurement
c.push(H1("5. منهجية القياس"));
[
  "بُني أداة القياس قبل النماذج. ثم تُقارن كل النماذج والطرق بالأداة نفسها والمقاييس نفسها، ويُحتفظ بالأفضل مع الدليل.",
  "مقاييس IqraEval المعتمدة (الدقة، الاستدعاء، F1، معدل الرفض الخاطئ). أعدنا كتابتها وتحققنا من تطابقها التام مع المقيّم الرسمي على 400 جملة.",
  "مقياس يهمّ المعلّم: عدد الإنذارات الخاطئة لكل 100 كلمة مقروءة صحيحًا، لكل لهجة، والحد الأقصى المقبول 5. فمعدل خطأ صغير على مستوى الصوت (2%) يعني نحو 11 إنذارًا خاطئًا لكل 100 كلمة، لأن الكلمة تضم ستة أصوات تقريبًا.",
  "فترات ثقة 95% بإعادة المعاينة على مستوى المتحدث، لا على مستوى الجملة.",
  "اختبار «الأخطاء المضبوطة»: على تسجيلات حقيقية قُرئت صحيحًا، نغيّر صوتًا واحدًا في النص المتوقع، فيصبح الصوت مخالفًا للنص في ذلك الموضع تمامًا كما يحدث عند خطأ القراءة. هكذا نقيس قدرة كل طريقة على كشف الأخطاء بأصوات حقيقية، إلى جانب عدد إنذاراتها الخاطئة.",
].forEach(t => c.push(B(t)));

// 6 results
c.push(H1("6. النتائج المقيسة"));
c.push(H2("6.1 البنية التحتية والتشكيل"));
c.push(T(["المكوّن", "النتيجة", "طريقة القياس"], [
  ["محوّل النص إلى أصوات", "99.83%", "تطابق مع مرجع IqraEval على 1,813 جملة"],
  ["مقاييس التقييم", "تطابق تام", "مقارنة بالمقيّم الرسمي على 400 جملة"],
  ["التشكيل الآلي (CATT)", "خطأ 3.05%", "جمل شكّلها بشر من Common Voice"],
  ["حارس الحروف في التشكيل", "0 إصلاحات", "لم يغيّر النموذج أي حرف"],
], [3, 2, 4]));
c.push(gap());
c.push(H2("6.2 نموذج الاستماع (كشف أخطاء النطق)"));
if (N.e1_status === "done") {
  c.push(P(`النموذج: ${N.e1_model}، مدرّب على ${N.e1_train_hours} ساعة من ${N.e1_train_speakers} متحدثًا. الاختبار على ${N.e1_test_utts} مقطعًا من ${N.e1_test_speakers} متحدثًا لم يسمعهم النموذج قط.`));
  c.push(T(["المقياس", "القيمة"], [
    ["معدل خطأ التعرّف على الأصوات (PER)", `${pct(N.e1_per)} (فترة ثقة 95%: ${pct(N.e1_per_ci[0])}–${pct(N.e1_per_ci[1])})`],
    ["سرعة المعالجة على معالج عادي", `${N.e1_rtf}× من زمن التسجيل`],
  ], [5, 4]));
  if (N.e1_b1) { const b = N.e1_b1; c.push(gap());
    c.push(T(["الإصدار", "بيانات التدريب", "الاختبار", "معدل خطأ الأصوات", "إنذارات خاطئة / 100 كلمة (S2، τ=4)"], [
      ["v0 (معالج عادي)", `${N.e1_train_hours} ساعة · ${N.e1_train_speakers} متحدثًا`, `${N.e1_test_utts} مقطعًا · ${N.e1_test_speakers} متحدثًا`, `${pct(N.e1_per)} (${pct(N.e1_per_ci[0])}–${pct(N.e1_per_ci[1])})`, String(N.e1_best.fa100)],
      ["b1 (بطاقة رسوميات حاسوب محمول)", "50.9 ساعة · 476 متحدثًا", `${b.test_utts} مقطعًا · ${b.test_speakers} متحدثًا`, `${pct(b.per)} (${pct(b.per_ci[0])}–${pct(b.per_ci[1])})`, String(b.fa100.S2_tau4)],
    ], [3, 3, 3, 3, 3]));
    c.push(P("جدول: توسيع التدريب إلى 50.9 ساعة خفّض معدل خطأ الأصوات من 16.9% إلى 13.1% والإنذارات الخاطئة من 2.8 إلى 1.5 لكل 100 كلمة، على متحدثين لم يسمعهم النموذج قط. جدول طرق التقييم أدناه مقيس على الإصدار v0، واختبار الأخطاء المضبوطة للإصدار b1 هو الخطوة التالية.", { size: 19, italic: true, align: AlignmentType.CENTER })); }
  c.push(gap());
  c.push(T(["طريقة التقييم", "F1 (أخطاء مضبوطة)", "الاستدعاء", "الدقة", "إنذارات خاطئة / 100 كلمة"],
    N.e1_scorers.map(s => [s.name, pct(s.f1), pct(s.recall), pct(s.precision), String(s.fa100)]), [3, 2, 2, 2, 3]));
  c.push(P("جدول: مقارنة طرق التقييم الأربع بالأداة نفسها. الإنذارات الخاطئة مقيسة على جمل مشكّلة بشريًا قُرئت كما كُتبت، وهي حدّ أعلى لأن القارئ قد يخطئ فعلًا.", { size: 19, italic: true, align: AlignmentType.CENTER }));
  if (N.e1_best) c.push(P(N.e1_best.text, { bold: true }));
} else {
  c.push(P("(قيد القياس: تُستكمل اليوم من reports/RESULTS.md)"));
}
c.push(H2("6.3 خاتم الكاميرا (صور محاكاة)"));
c.push(T(["درجة التشكيل في الصفحة", "التعرّف على الكلمة الصحيحة", "لا كلمة مكتشفة", "زمن المعالجة"],
  [["1: تشكيل كامل", 1], ["2: المواضع الصعبة", 2], ["3: الشدّة فقط", 3], ["4: بلا تشكيل", 4]].map(([n, k]) => {
    const r = ring[`level_${k}`];
    return [n, `${r.word_identified_pct}%`, `${r.no_word_found_pct}%`, `${r.latency_s_median} ث`];
  }), [3, 3, 2, 2]));
c.push(P("جدول: 50 صورة محاكاة لكل درجة: جمل حقيقية مع ميلان وضبابية وإضاءة غير متساوية، واقتصاص بحجم ما تراه كاميرا الخاتم. هذه نتائج محاكاة هندسية، لا نتائج ميدانية. التشكيل الكامل أصعب حالة لأن التعرّف الضوئي يتعثّر في الحركات، والحل المخطط له هو الاستعانة بترتيب القراءة وبما يسمعه نموذج الاستماع.", { size: 19, italic: true, align: AlignmentType.CENTER }));
c.push(H2("6.4 المحرّك التكيّفي (محاكاة)"));
c.push(T(["قاعدة الإحالة للمختص", "متوسط القرارات الصحيحة", "حالة «ليان»"], [
  ["قياس واحد (الأصلية)", "91.4%", "70%"], ["قياسان متتاليان (و)", "88.0%", "49%"], ["متوسط آخر قياسين (المختارة)", "93.3%", "76%"],
], [4, 3, 2]));
c.push(P("جدول: 300 دورة محاكاة لخمسة أطفال افتراضيين بمواصفات مختلفة. «ليان» هي الحالة التي تحتاج فعلًا إلى إحالة.", { size: 19, italic: true, align: AlignmentType.CENTER }));

// 7 limits
c.push(H1("7. الحدود والخطوات القادمة"));
[
  "لم يُختبر النظام على أطفال حتى الآن. المرحلة التالية: تسجيلات متطوعين بالغين بأخطاء حقيقية (الدليل ونموذج الموافقة جاهزان)، ثم تجربة مع أطفال بموافقة وليّ الأمر ولجنة أخلاقيات.",
  "نتائج الخاتم من صور محاكاة. نحتاج إلى تصوير حقيقي بالخاتم في إضاءة الصفوف.",
  "أصوات البالغين تختلف عن أصوات الأطفال. سنضيف تعديلًا صوتيًا يحاكي صوت الطفل ونقيس أثره.",
  "نموذج حركات متخصص، وتقدير مستوى النص (BAREC)، ومعايرة درجات الثقة، كلها مخطط لها ولم تُبنَ بعد.",
].forEach(t => c.push(B(t)));

// 8 references
c.push(H1("8. المراجع والمصادر"));
[
  "IqraEval: Interspeech 2025/2026 shared task on Arabic mispronunciation detection (QuranMB, Iqra_Extra).",
  "Babu et al., XLS-R: Self-supervised Cross-lingual Speech Representation Learning at Scale, 2021.",
  "Mozilla Common Voice, Arabic, version 19 (CC0).",
  "CATT: Character-based Arabic Tashkeel Transformer (Abjad AI).",
  "PaddleOCR PP-OCRv5 / RapidOCR (Apache-2.0).",
  "Sedmidubsky et al., ETDD70: Eye-Tracking Dataset for Classification of Dyslexia Using AI-Based Methods, 2024.",
  "Rello et al., Predicting risk of dyslexia with an online gamified test, PLOS ONE, 2020.",
  "Corbett & Anderson, Knowledge tracing (BKT), 1994; Leitner / spaced repetition intervals.",
].forEach(t => c.push(new Paragraph({ numbering: { reference: "bul", level: 0 }, alignment: AlignmentType.LEFT,
  children: [new TextRun({ text: t, font: FONT, size: 20 })] })));

// 9 AI declaration
c.push(H1("9. إعلان استخدام أدوات الذكاء الاصطناعي"));
c.push(P("استُخدم مساعد برمجة بالذكاء الاصطناعي (Claude Code) في كتابة الشيفرة وإجراء التجارب وصياغة هذا التقرير، تحت إشراف الباحث ومراجعته. كل رقم في التقرير ناتج عن تشغيل فعلي للشيفرة، وموثّق في مجلدات التجارب ويمكن إعادة إنتاجه."));

const doc = new Document({
  creator: "Raneem Sa'deh", title: "Madad — ADC26",
  styles: {
    default: { document: { run: { font: "Arial", size: 23 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Arial", size: 32, bold: true }, paragraph: { spacing: { before: 300, after: 140 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Arial", size: 26, bold: true }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
    alignment: AlignmentType.START, style: { paragraph: { indent: { left: 500, hanging: 280 } } } }] }] },
  sections: [{
    properties: { page: { margin: { top: 1200, bottom: 1200, left: 1200, right: 1200 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18 })] })] }) },
    children: c,
  }],
});
const out = path.join(__dirname, "Madad_ADC26_participation.docx");
Packer.toBuffer(doc).then(b => { fs.writeFileSync(out, b); console.log("wrote", out); });

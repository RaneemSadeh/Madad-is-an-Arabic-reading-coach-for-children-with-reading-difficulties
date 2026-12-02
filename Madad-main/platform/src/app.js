/* مَدَد · Madad platform prototype — student · teacher · specialist
   All data is illustrative demo data, shaped like the real system's outputs
   (six error types, four-level tashkeel ladder, 1-3-7-14 day review, draft plan). */
'use strict';
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const IMG = window.__IMG || {};

// ------------------------------------------------------------------ icons
const P = {
  home: 'M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z',
  users: 'M16 19v-1.5a3.5 3.5 0 0 0-3.5-3.5h-5A3.5 3.5 0 0 0 4 17.5V19M10 10.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7M20 19v-1.5a3.5 3.5 0 0 0-2.6-3.4M15.5 3.6a3.5 3.5 0 0 1 0 6.8',
  book: 'M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5',
  chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  plan: 'M9 4h6a1 1 0 0 1 1 1v1H8V5a1 1 0 0 1 1-1zM8 5H6a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2M8 12l2 2 4-4M8 17h8',
  gear: 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z',
  mic: 'M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM19 11a7 7 0 0 1-14 0M12 18v3',
  cam: 'M4 7h3l2-3h6l2 3h3a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1zM12 17a4 4 0 1 0 0-8 4 4 0 0 0 0 8z',
  star: 'M12 2.8l2.8 5.7 6.3.9-4.6 4.4 1.1 6.3L12 17.1l-5.6 3 1.1-6.3L2.9 9.4l6.3-.9z',
  check: 'M4 12.5 9.5 18 20 6.5', x: 'M6 6l12 12M18 6 6 18', plus: 'M12 5v14M5 12h14',
  arrowL: 'M19 12H5M11 6l-6 6 6 6', arrowR: 'M5 12h14M13 6l6 6-6 6', chevD: 'M6 9l6 6 6-6',
  play: 'M7 4.5v15l12-7.5z', pause: 'M7 5h3v14H7zM14 5h3v14h-3z', bell: 'M6 8a6 6 0 1 1 12 0c0 7 3 8 3 8H3s3-1 3-8M10.3 21a1.9 1.9 0 0 0 3.4 0',
  search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM21 21l-4.3-4.3', spark: 'M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8',
  shield: 'M12 3 4 6v6c0 5 3.4 8.3 8 9 4.6-.7 8-4 8-9V6z M9 12l2 2 4-4', clock: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2',
  edit: 'M4 20h4L19 9l-4-4L4 16zM14 6l4 4', flag: 'M5 21V4M5 4h11l-2 4 2 4H5', cal: 'M4 6h16v15H4zM4 10h16M9 3v4M15 3v4',
  wave: 'M2 12h2M6 8v8M10 5v14M14 8v8M18 10v4M22 12h0', ring: 'M12 21a6 6 0 1 0 0-12 6 6 0 0 0 0 12zM9 9V6h6v3',
  heart: 'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z', send: 'M21 3 10 14M21 3l-7 18-4-7-7-4z',
  wand: 'M15 4V2M15 10V8M12 5h-2M20 5h-2M17.8 7.8 19 9M17.8 2.2 19 1M3 21l9-9M12.2 6.2 11 5', layers: 'M12 3 2 8l10 5 10-5zM2 13l10 5 10-5M2 18l10 5 10-5',
  lock: 'M6 11h12v10H6zM8 11V7a4 4 0 0 1 8 0v4', info: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v6M12 7.5v.5', down: 'M12 4v12M6 10l6 6 6-6M4 20h16',
  logout: 'M15 4h4a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1h-4M10 17l-5-5 5-5M5 12h11', ear: 'M7 9a5 5 0 0 1 10 0c0 3-3 4-3 7a3 3 0 0 1-6 0M10 9a2 2 0 0 1 4 0',
  grid: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z', trend: 'M3 17l6-6 4 4 8-8M15 7h6v6', target: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 12h.01',
};
const ic = (n, cls = '') => `<svg class="ic ${cls}" viewBox="0 0 24 24"><path d="${P[n]}"/></svg>`;
const starSvg = (on) => `<svg class="star ${on ? 'on' : ''}" viewBox="0 0 24 24"><path d="${P.star}" fill="currentColor"/></svg>`;

// ------------------------------------------------------------------ demo data
const ERR = [
  {k: 'haraka', ar: 'الحركات', c: '#4C5BFF'}, {k: 'sukun', ar: 'السكون', c: '#8B6CFF'}, {k: 'shadda', ar: 'الشدّة', c: '#FF7657'},
  {k: 'long', ar: 'المدّ', c: '#FFC34D'}, {k: 'dots', ar: 'النقاط', c: '#1FC794'}, {k: 'similar', ar: 'الأصوات المتقاربة', c: '#3CD5FF'},
];
const AVC = ['#4C5BFF', '#FF7657', '#1FC794', '#8B6CFF', '#E8A317', '#3CB8E6', '#E2557A', '#2E9C7A', '#6C63FF', '#F08A4B', '#5B7BFF', '#C25AE0'];
const CLASS = [
  {n: 'ليان', g: 'ل', e: [24, 38, 42, 18, 9, 14], s: 4, m: 9, w: 12, st: 'live', tr: [40, 44, 47, 52, 58]},
  {n: 'آدم', g: 'آ', e: [31, 22, 18, 26, 12, 20], s: 3, m: 8, w: 8, st: 'done', tr: [50, 49, 53, 55, 57]},
  {n: 'سارة', g: 'س', e: [12, 10, 9, 8, 6, 7], s: 5, m: 11, w: 16, st: 'done', tr: [70, 74, 76, 79, 82]},
  {n: 'يوسف', g: 'ي', e: [36, 41, 28, 30, 22, 33], s: 2, m: 6, w: 5, st: 'none', tr: [38, 37, 39, 38, 40]},
  {n: 'مريم', g: 'م', e: [15, 19, 33, 12, 8, 10], s: 4, m: 10, w: 11, st: 'live', tr: [55, 58, 60, 63, 66]},
  {n: 'عمر', g: 'ع', e: [20, 15, 12, 22, 26, 18], s: 4, m: 9, w: 10, st: 'done', tr: [58, 60, 59, 63, 65]},
  {n: 'جود', g: 'ج', e: [9, 12, 10, 6, 5, 8], s: 5, m: 12, w: 18, st: 'done', tr: [72, 75, 78, 80, 84]},
  {n: 'حمزة', g: 'ح', e: [27, 33, 24, 19, 15, 29], s: 3, m: 7, w: 7, st: 'none', tr: [45, 47, 46, 49, 51]},
  {n: 'نور', g: 'ن', e: [14, 16, 20, 11, 9, 12], s: 4, m: 10, w: 13, st: 'live', tr: [60, 62, 66, 69, 71]},
  {n: 'تميم', g: 'ت', e: [22, 28, 15, 17, 30, 24], s: 3, m: 8, w: 9, st: 'done', tr: [52, 53, 56, 58, 60]},
  {n: 'ريم', g: 'ر', e: [11, 9, 13, 7, 6, 9], s: 5, m: 11, w: 15, st: 'done', tr: [68, 71, 73, 77, 80]},
  {n: 'سلمى', g: 'س', e: [18, 24, 21, 14, 10, 16], s: 4, m: 9, w: 11, st: 'none', tr: [57, 59, 62, 64, 67]},
];
const STORY = {
  title: 'سَلْمَى وَالْقِطَّةُ', page: 3,
  // [shown form (after the ladder), ladder level 1..4, phones]
  words: [
    ['ذهبت', 4, 'dh a h a b a t'], ['سلمى', 4, 's a l m aa'], ['إلى', 4, "' i l aa"], ['الحَدِيقةِ', 2, 'a l H a d ii q a t i'],
    ['رأتْ', 3, "r a ' a t"], ['قِطَّةً', 1, 'q i T T a t a n'], ['صَغِيرَةً', 1, 'S a gh ii r a t a n'],
    ['قالت', 4, 'q aa l a t'], ['مَرْحَبًا', 1, 'm a r H a b a n'], ['يا', 4, 'y aa'], ['قِطَّةُ', 1, 'q i T T a t u'],
  ],
  breaks: {3: '.', 6: '.', 7: ':', 10: '!'},
  miss: 5, missPhone: 3,
};
const MYWORDS = [
  ['ذهبت', 4, 'أتقنتها'], ['سلمى', 4, 'أتقنتها'], ['قالت', 4, 'أتقنتها'], ['إلى', 4, 'أتقنتها'], ['رأتْ', 3, 'بعد 3 أيام'], ['الحَدِيقةِ', 2, 'بعد يوم'],
  ['شَجَرَةٌ', 2, 'اليوم'], ['قِطَّةٌ', 1, 'اليوم'], ['صَغِيرَةٌ', 1, 'اليوم'], ['مَدْرَسَةٌ', 1, 'بعد يوم'], ['كِتَابٌ', 3, 'بعد 7 أيام'], ['بَابٌ', 3, 'بعد 7 أيام'],
  ['جَمِيلَةٌ', 2, 'بعد 3 أيام'], ['حَلِيبٌ', 2, 'بعد 3 أيام'], ['نامتْ', 3, 'بعد 14 يومًا'], ['مَرْحَبًا', 1, 'اليوم'],
];
const LIYAN = {
  weeks: ['أسبوع 1', 'أسبوع 2', 'أسبوع 3', 'أسبوع 4', 'أسبوع 5', 'أسبوع 6', 'أسبوع 7', 'أسبوع 8'],
  shadda: [62, 60, 57, 55, 50, 47, 44, 42], sukun: [48, 47, 45, 46, 43, 41, 40, 38], haraka: [35, 33, 32, 30, 28, 27, 25, 24],
  expected: [62, 58, 54, 50, 46, 42, 38, 34], ladder: [34, 21, 15, 12],
};
const FLAGS = [
  {w: 'قِطَّةً', said: 'قِطَةً', type: 'الشدّة', ph: ['q', 'i', 'T', 'T', 'a', 't', 'a', 'n'], ev: [.7, 1.1, 1.4, 6.2, .9, 1.2, .6, 1.3], bad: 3, alt: 'T ← (لا شيء)'},
  {w: 'مَدْرَسَةٌ', said: 'مَدَرَسَةٌ', type: 'السكون', ph: ['m', 'a', 'd', '∅', 'r', 'a', 's', 'a', 't', 'u', 'n'], ev: [.5, .8, 1.0, 5.1, .9, .7, 1.2, .6, .8, .5, .9], bad: 3, alt: 'سكون ← a'},
  {w: 'ذَهَبَ', said: 'ذَهِبَ', type: 'الحركات', ph: ['dh', 'a', 'h', 'a', 'b', 'a'], ev: [.6, .9, 1.1, 4.7, .8, 1.0], bad: 3, alt: 'a ← i'},
  {w: 'كِتَابٌ', said: 'كِتَبٌ', type: 'المدّ', ph: ['k', 'i', 't', 'aa', 'b', 'u', 'n'], ev: [.6, .7, 1.0, 4.4, .9, .8, .6], bad: 3, alt: 'aa ← a'},
];
const GOALS0 = [
  {t: 'تقليل أخطاء الشدّة في الكلمات المشكولة من 42% إلى 25% خلال 4 أسابيع', ev: 'الشدّة هي أعلى نوع خطأ في آخر 14 جلسة (126 محاولة)', ex: ['كلمات قصيرة بالشدّة: قِطَّة، جَدَّة، سُكَّر', 'تقطيع صوتي: قِطْ · طَة', '3 جلسات أسبوعيًا × 10 دقائق']},
  {t: 'الحفاظ على السكون في وسط الكلمة بدقة 80% (مَدْرَسَة، مَكْتَب)', ev: 'أضافت حركة على الساكن في 38% من المواضع', ex: ['قراءة أزواج: مَدْرَسَة / مَدَرَسَة', 'تلوين الساكن في النص', 'مراجعة متباعدة 1·3·7 أيام']},
  {t: 'نقل 10 كلمات من الدرجة 2 إلى الدرجة 3 على سلّم التشكيل', ev: '21 كلمة في الدرجة 2، منها 10 صحيحة في يومين على الأقل', ex: ['قصص قصيرة بتشكيل جزئي', 'كلمة اليوم في البيت', 'مكافأة عند كل ترقية']},
];

// ------------------------------------------------------------------ charts (SVG, LTR)
function lineChart({series, labels, w = 640, h = 230, max = 70, min = 0, unit = '%', dashed = []}) {
  const pl = 14, pr = 40, pt = 14, pb = 28, iw = w - pl - pr, ih = h - pt - pb;
  const X = i => w - pr - i * iw / (labels.length - 1), Y = v => pt + ih - (v - min) / (max - min) * ih;
  let g = '';
  for (let k = 0; k <= 4; k++) { const v = min + (max - min) * k / 4; g += `<line x1="${pl}" x2="${w - pr}" y1="${Y(v)}" y2="${Y(v)}" stroke="#E9EBF4"/><text x="${w - pr + 8}" y="${Y(v) + 4}" text-anchor="start" font-size="11" fill="#9AA0C0" font-family="Readex Pro">${Math.round(v)}${unit}</text>`; }
  labels.forEach((l, i) => g += `<text x="${X(i)}" y="${h - 6}" text-anchor="middle" direction="rtl" font-size="11" fill="#9AA0C0" font-family="IBM Plex Sans Arabic">${l}</text>`);
  series.forEach((s, si) => {
    const pts = s.v.map((v, i) => [X(i), Y(v)]);
    const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' ');
    if (s.area) g += `<path d="${d} L${X(s.v.length - 1)} ${pt + ih} L${X(0)} ${pt + ih} Z" fill="url(#ga${si})" opacity=".9"/><defs><linearGradient id="ga${si}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s.c}" stop-opacity=".22"/><stop offset="1" stop-color="${s.c}" stop-opacity="0"/></linearGradient></defs>`;
    g += `<path d="${d}" fill="none" stroke="${s.c}" stroke-width="${s.dash ? 2 : 3}" ${s.dash ? 'stroke-dasharray="6 6"' : ''} stroke-linecap="round" stroke-linejoin="round" class="draw"/>`;
    if (!s.dash) { const [lx, ly] = pts[pts.length - 1]; g += `<circle cx="${lx}" cy="${ly}" r="6" fill="#fff" stroke="${s.c}" stroke-width="3"/>`; }
  });
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;direction:ltr">${g}</svg>`;
}
function bars({vals, labels, w = 640, h = 200, colors, max}) {
  const pl = 10, pb = 26, pt = 10, iw = w - pl * 2, ih = h - pb - pt, n = vals.length, bw = iw / n * .56;
  max = max || Math.max(...vals.flat()) * 1.15; let g = '';
  vals.forEach((v, i) => {
    const vs = Array.isArray(v) ? v : [v]; const cx = w - pl - iw / n * (i + .5);
    vs.forEach((x, j) => { const bh = x / max * ih, bx = cx - bw / 2 + j * bw / vs.length; g += `<rect x="${bx + 2}" y="${pt + ih - bh}" width="${bw / vs.length - 4}" height="${bh}" rx="7" fill="${colors[j]}"/>`; });
    g += `<text x="${cx}" y="${h - 6}" text-anchor="middle" direction="rtl" font-size="11.5" fill="#9AA0C0" font-family="IBM Plex Sans Arabic">${labels[i]}</text>`;
  });
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;direction:ltr">${g}</svg>`;
}
function donut(parts, size = 170, th = 22) {
  const r = (size - th) / 2, c = size / 2, C = 2 * Math.PI * r, tot = parts.reduce((a, p) => a + p.v, 0); let off = 0, g = '';
  parts.forEach(p => { const L = p.v / tot * C; g += `<circle cx="${c}" cy="${c}" r="${r}" fill="none" stroke="${p.c}" stroke-width="${th}" stroke-dasharray="${L - 3} ${C - L + 3}" stroke-dashoffset="${-off}" transform="rotate(-90 ${c} ${c})" stroke-linecap="round"/>`; off += L; });
  return `<svg viewBox="0 0 ${size} ${size}" width="${size}" height="${size}">${g}</svg>`;
}
function gauge(v, max, size = 210, color = '#4C5BFF') {
  const r = size / 2 - 16, c = size / 2, a0 = Math.PI, a1 = a0 + Math.PI * Math.min(1, v / max);
  const pt = a => [c + r * Math.cos(a), c + r * Math.sin(a)];
  const [x0, y0] = pt(Math.PI), [x1, y1] = pt(2 * Math.PI), [xv, yv] = pt(a1);
  const seg = (from, to, col, w) => { const [a, b] = pt(from), [d, e] = pt(to); return `<path d="M${a} ${b} A${r} ${r} 0 0 1 ${d} ${e}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`; };
  return `<svg viewBox="0 0 ${size} ${size / 2 + 26}" width="100%" style="max-width:${size}px">${seg(Math.PI, 2 * Math.PI, '#E9EBF6', 18)}${seg(Math.PI, a1, color, 18)}
    <line x1="${c}" y1="${c}" x2="${xv}" y2="${yv}" stroke="#0F1330" stroke-width="4" stroke-linecap="round"/><circle cx="${c}" cy="${c}" r="12" fill="#0F1330"/><circle cx="${c}" cy="${c}" r="5" fill="#fff"/></svg>`;
}
const spark = (v, c = '#4C5BFF', w = 110, h = 34) => { const mn = Math.min(...v), mx = Math.max(...v); const d = v.map((x, i) => (i ? 'L' : 'M') + (w - i * w / (v.length - 1)).toFixed(1) + ' ' + (h - 4 - (x - mn) / (mx - mn || 1) * (h - 8)).toFixed(1)).join(' '); return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" style="direction:ltr"><path d="${d}" fill="none" stroke="${c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`; };
const heatColor = v => { const t = Math.min(1, v / 45); const a = [234, 247, 241], b = [255, 205, 160], cc = [255, 118, 87]; const m = t < .5 ? a.map((x, i) => x + (b[i] - x) * t * 2) : b.map((x, i) => x + (cc[i] - x) * (t - .5) * 2); return `rgb(${m.map(Math.round).join(',')})`; };

// ------------------------------------------------------------------ state + router
const S = {role: 'gate', view: 'home', goals: GOALS0.map(g => ({...g, state: 'open'})), approved: false, lvl: 1, assigned: false, sel: null};
function go(role, view) { S.role = role; S.view = view || {student: 'home', teacher: 'overview', specialist: 'caseload'}[role] || 'home'; try { history.replaceState(null, '', '#' + S.role + (S.view ? '-' + S.view : '')); } catch (e) {} render(); window.scrollTo(0, 0); }
function toast(msg, icon = 'check') { let t = $('.toast'); if (!t) { t = document.createElement('div'); t.className = 'toast'; document.body.appendChild(t); } t.innerHTML = ic(icon) + msg; t.classList.add('show'); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), 2600); }
function roleSwitch() {
  return `<div class="roleswitch"><span class="lbl">DEMO</span>${[['gate', 'البداية', 'grid'], ['student', 'الطالب', 'star'], ['teacher', 'المعلّم', 'users'], ['specialist', 'المختص', 'plan']].map(([r, l, i]) => `<button class="${S.role === r ? 'on' : ''}" onclick="go('${r}')">${ic(i, 'sm')}${l}</button>`).join('')}</div>`;
}
function render() {
  stopSession();
  const app = $('#app');
  app.innerHTML = ({gate: vGate, student: vStudent, teacher: vTeacher, specialist: vSpecialist})[S.role]() + roleSwitch();
  after();
}
let afterFns = []; const later = f => afterFns.push(f); function after() { const fs = afterFns; afterFns = []; fs.forEach(f => f()); }

// ================================================================== GATE
function vGate() {
  return `<div class="gate">
  <div class="scene"><div class="bgimg" style="background-image:url(${IMG.xray})"></div>
  <span class="beamglow" style="left:calc(29.7vw - 70px);top:calc(30.7vw - 50px)"></span>
  <span class="node pulse" style="color:#8B6CFF;left:calc(40.2vw - 7px);top:calc(22.6vw - 7px)"></span>
  <svg style="position:absolute;left:0;top:0;width:100vw;height:60vw;pointer-events:none" viewBox="0 0 1000 600" preserveAspectRatio="none"><path d="M402 226 C 380 170, 330 140, 262 132" stroke="#9CA8FF" stroke-width="1.2" fill="none" vector-effect="non-scaling-stroke" class="flow"/><path d="M330 270 C 300 330, 260 360, 205 372" stroke="#3CD5FF" stroke-width="1.2" fill="none" stroke-dasharray="4 6" vector-effect="non-scaling-stroke" class="flow2"/></svg>
  <div class="callout" style="left:calc(26.2vw - 210px);top:calc(13.2vw - 18px)"><i style="background:#8B6CFF"></i>كاميرا + ميكروفون في خاتم</div>
  <div class="callout" style="left:calc(20.5vw - 190px);top:calc(37.2vw - 18px)"><i style="background:#3CD5FF"></i>الكاميرا ترى «قِطَّةً»</div>
  </div><div class="shade"></div>
  <div class="dust"><i style="left:12%;top:30%;animation-delay:-2s;animation-duration:16s"></i><i style="left:22%;top:55%;animation-delay:-7s;animation-duration:20s"></i><i style="left:35%;top:20%;animation-delay:-4s;animation-duration:18s"></i><i style="left:44%;top:62%;animation-delay:-11s;animation-duration:22s"></i><i style="left:8%;top:70%;animation-delay:-5s;animation-duration:19s"></i><i style="left:28%;top:40%;animation-delay:-9s;animation-duration:17s"></i><i style="left:50%;top:35%;animation-delay:-13s;animation-duration:21s"></i><i style="left:18%;top:15%;animation-delay:-1s;animation-duration:23s"></i></div>
  <div class="gtop"><div class="brand"><div class="mk"><span>م</span></div><div><b>مَدَد</b><small>MADAD</small></div></div>
    <div class="links"><span>كيف يعمل</span><span>للأهل</span><span>للمدارس والمراكز</span><span>الخصوصية</span></div>
    <button class="btn ghost sm" style="background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.2);color:#fff">${ic('lock', 'sm')}دخول آمن</button></div>
  <div class="hero">
    <div>
      <div class="eyebrow" style="color:#9CA8FF">ARABIC READING COACH · ADC26</div>
      <h1 style="margin-top:14px"><em>مَدَد</em></h1>
      <p class="lead">خاتم صغير <b>يرى الكلمة</b> تحت إصبع الطفل، وذكاء اصطناعي <b>يسمع كل حركة</b>، ومدرّب يرفع التشكيل كلمةً كلمة. والقرار يبقى للمختص.</p>
      <div style="display:flex;gap:10px;margin-top:26px;flex-wrap:wrap">
        <span class="chip" style="background:rgba(255,255,255,.08);color:#D6DAFF">${ic('shield', 'sm')}لا بيانات أطفال في التدريب</span>
        <span class="chip" style="background:rgba(255,255,255,.08);color:#D6DAFF">${ic('lock', 'sm')}يعمل دون إنترنت</span>
        <span class="chip" style="background:rgba(255,255,255,.08);color:#D6DAFF">${ic('info', 'sm')}أداة تدريب، لا تشخيص</span></div>
    </div>
    <div></div>
  </div>
  <div class="doors">
    ${[['student', 'أنا أقرأ', 'الطالب', 'قصة اليوم، وخاتمك، وكلماتك التي أتقنتها.', 'linear-gradient(140deg,#FF9B7D,#FF6A4A)', 'star'],
      ['teacher', 'مساحة الصف', 'المعلّم', 'من يقرأ الآن، وخريطة أخطاء الصف، وإسناد نص مشكول بضغطة.', 'linear-gradient(140deg,#8C99FF,#4C5BFF)', 'users'],
      ['specialist', 'مساحة الحالة', 'المختص', 'مؤشرات كل طفل، وأدلة كل خطأ، ومسودة خطة تراجعها وتعتمدها.', 'linear-gradient(140deg,#A88CFF,#6A4BE8)', 'plan']].map(([r, e, t, d, bg, i]) => `
      <button class="door" onclick="go('${r}')"><div class="di" style="background:${bg}">${ic(i, 'lg')}</div><div class="eyebrow" style="color:#9CA8FF">${e}</div><h3 style="margin-top:4px">${t}</h3><p>${d}</p><span class="go">${ic('arrowL', 'sm')}</span></button>`).join('')}
  </div>
  <div class="foot"><span>${ic('shield', 'sm')}الصوت والصورة لا يغادران الجهاز</span><span>${ic('info', 'sm')}مؤشرات قراءة للمراجعة المهنية، لا تشخيص آلي</span><span class="latin">ADC26 · Kuwait Dyslexia Association</span></div>
</div>`;
}

// ================================================================== STUDENT
function kidTop() {
  return `<div class="ktop"><div class="brand" style="padding:0"><div class="mk"><span>م</span></div><div><b style="color:var(--ink)">مَدَد</b></div></div>
    <div class="sp"></div>
    <div class="knav">${[['home', 'رحلتي', 'home'], ['read', 'اقرأ', 'book'], ['words', 'كلماتي', 'star']].map(([v, l, i]) => `<button class="${S.view === v ? 'on' : ''}" onclick="go('student','${v}')">${ic(i, 'sm')}${l}</button>`).join('')}</div>
    <div class="sp"></div>
    <div style="display:flex;align-items:center;gap:10px;background:#fff;padding:6px 14px 6px 6px;border-radius:18px;box-shadow:var(--sh-1)"><div class="av" style="background:${AVC[0]}">ل</div><b style="font-size:14px">ليان</b><span class="chip sun" style="height:26px">${ic('star', 'sm')}<span class="num">128</span></span></div></div>`;
}
function vStudent() { return `<div class="kid">${kidTop()}<div class="kwrap">${({home: kHome, read: kRead, words: kWords})[S.view]()}</div></div>`; }
function kHome() {
  const days = [['السبت', 'done'], ['الأحد', 'done'], ['الاثنين', 'done'], ['الثلاثاء', 'today'], ['الأربعاء', ''], ['الخميس', '']];
  return `<div class="khello fadein">
    <div class="mission">
      <img class="ringimg" src="${IMG.ringA}" alt="">
      <div class="eyebrow" style="color:#9CA8FF">مهمّة اليوم</div>
      <h2>أهلًا ليان!<br>هيا نكمل القصة</h2>
      <p style="color:#C9CEF5;font-size:17px;margin-top:10px;max-width:330px;line-height:1.7">ضعي الخاتم في إصبعك، وأشيري إلى الكلمة، واقرئيها بصوتك. أنا أسمعك.</p>
      <div class="story">
        <div class="cover" style="background:linear-gradient(160deg,#FFE3A3,#FFB37A)">${miniIllus()}</div>
        <div style="flex:1"><div style="font-family:var(--f-kid);font-weight:700;font-size:28px">${STORY.title}</div>
          <div style="color:#A9B0E6;font-size:14px;margin-top:2px">الصفحة 3 من 6 · 11 كلمة · 5 دقائق تقريبًا</div>
          <div class="prog" style="margin-top:12px;max-width:260px"><i style="width:40%"></i></div></div>
        <button class="bigstart" onclick="go('student','read')">${ic('play')}ابدئي</button>
      </div>
    </div>
    <div style="display:grid;gap:22px">
      <div class="card" style="border-radius:30px;padding:26px">
        <div class="hd"><h3>${ic('cal')}رحلة هذا الأسبوع</h3><span class="chip mint">3 أيام متتالية</span></div>
        <div class="path">${days.map(([d, s]) => `<div class="step ${s}"><div class="s">${s === 'done' ? ic('check') : s === 'today' ? ic('book') : ic('star', 'sm')}</div>${d}</div>`).join('')}</div>
      </div>
      <div class="grid g2" style="gap:22px">
        <div class="card kpi" style="border-radius:30px"><div class="v num">12</div><div class="l">كلمة أتقنتِها هذا الأسبوع</div><div class="tr up">${ic('trend', 'sm')}4 كلمات أكثر من الأسبوع الماضي</div></div>
        <div class="card" style="border-radius:30px">
          <div class="ringcard"><img src="${IMG.ringA}" alt="" style="width:92px"><div><b style="font-size:15px">الخاتم متصل</b><div class="batt" style="margin-top:6px"><span class="b"><i style="width:82%"></i></span>82%</div><div style="display:flex;gap:6px;margin-top:10px"><span class="chip mint" style="height:24px">${ic('cam', 'sm')}الكاميرا</span><span class="chip mint" style="height:24px">${ic('mic', 'sm')}الميكروفون</span></div></div></div>
        </div>
      </div>
      <div class="card" style="border-radius:30px">
        <div class="hd"><h3>${ic('star')}كلمات صارت سهلة</h3><button class="btn ghost sm" onclick="go('student','words')">كل كلماتي</button></div>
        <div style="display:flex;gap:10px;flex-wrap:wrap">${MYWORDS.slice(0, 4).map(([w, l]) => wordChip(w, l)).join('')}</div>
        <p class="muted" style="font-size:13px;margin-top:14px">كلما أتقنتِ كلمة، تخفّ حركاتها، لأنك صرتِ تقرئينها وحدك.</p>
      </div>
    </div>
  </div>`;
}
const lvlBars = l => `<span class="lvl" title="درجة التشكيل ${l} من 4">${[1, 2, 3, 4].map(i => `<i class="${i <= l ? 'on' : ''}"></i>`).join('')}</span>`;
const wordChip = (w, l) => `<span class="wordchip">${w}${lvlBars(l)}</span>`;
function miniIllus() { return `<svg viewBox="0 0 92 116" width="92" height="116"><circle cx="70" cy="22" r="11" fill="#FFD84D"/><rect x="0" y="80" width="92" height="36" fill="#9BD98F"/><circle cx="24" cy="62" r="18" fill="#58C27D"/><rect x="21" y="70" width="6" height="16" fill="#8A5A36"/><ellipse cx="62" cy="86" rx="14" ry="9" fill="#F2A65A"/><circle cx="73" cy="78" r="7" fill="#F2A65A"/><path d="M69 72l2-5 3 4zM75 72l3-4 1 5z" fill="#F2A65A"/></svg>`; }

// ---------------- reading session
function kRead() {
  const ws = STORY.words.map((w, i) => `<span class="w" data-i="${i}" onclick="sessionStep(${i})">${w[0]}${STORY.breaks[i] || ''}</span>`).join(' ');
  return `<div class="read fadein">
    <div class="page" id="page">
      <div class="ptitle"><span style="font-family:var(--f-kid);font-size:22px;color:#7A5A2E">${STORY.title}</span><span style="display:flex;gap:10px;align-items:center"><label style="display:flex;gap:6px;align-items:center;font-size:13px;cursor:pointer"><input type="checkbox" id="showLadder" onchange="toggleLadder(this.checked)">أظهر درجة التشكيل لكل كلمة</label><span class="chip line">الصفحة ${STORY.page}</span></span></div>
      <div class="illus">${bigIllus()}</div>
      <div class="ptext" id="ptext">${ws}</div>
      <svg class="finger" id="finger" viewBox="0 0 46 120" style="opacity:0;left:50%;top:80%"><defs><linearGradient id="fg" x1="0" x2="1"><stop offset="0" stop-color="#F3C0A0"/><stop offset="1" stop-color="#DE9E7C"/></linearGradient></defs><rect x="3" y="6" width="40" height="130" rx="20" fill="url(#fg)"/><ellipse cx="23" cy="18" rx="12" ry="9" fill="#FFE1D6"/><rect x="0" y="52" width="46" height="18" rx="7" fill="#8E7BFF"/><rect x="15" y="44" width="16" height="10" rx="3" fill="#fff"/><circle cx="23" cy="49" r="3" fill="#20242C"/></svg>
    </div>
    <div style="display:flex;flex-direction:column;gap:16px">
      <div class="listen">
        <div style="display:flex;align-items:center;justify-content:space-between"><span class="chip" style="background:rgba(31,199,148,.18);color:#7DF0C8"><span class="dot pulse" style="color:#1FC794"></span>الخاتم متصل</span><span style="font-size:13px;color:#A9B0E6" id="cnt">0 / ${STORY.words.length}</span></div>
        <div class="prog" style="margin-top:14px"><i id="pbar" style="width:0%"></i></div>
        <div class="wave" id="wave">${'<i></i>'.repeat(28)}</div>
        <div style="text-align:center;font-size:13px;color:#A9B0E6" id="status">أشيري إلى أول كلمة واقرئي</div>
        <div class="wordnow" id="wordnow">&nbsp;</div>
        <div class="phones" id="phones"></div>
      </div>
      <div class="feedback" id="fb"></div>
      <div class="card" style="border-radius:26px;padding:18px">
        <div style="display:flex;gap:10px">
          <button class="btn coral" style="flex:1;height:54px;font-size:16px" id="playBtn" onclick="sessionAuto()">${ic('play')}عرض الجلسة تلقائيًا</button>
          <button class="btn ghost icon" style="height:54px;width:54px" title="استراحة" onclick="stopSession(true)">${ic('pause')}</button></div>
        <p class="note" style="margin-top:12px">${ic('info', 'sm')}أو اضغطي على الكلمات بالترتيب لتجربة القراءة خطوة خطوة. الكلمات التي أتقنتها ليان تظهر بتشكيل أقل.</p>
      </div>
      <div class="card" style="border-radius:26px;padding:18px;display:flex;align-items:center;justify-content:space-between"><div><b style="font-size:14px">نجوم الجلسة</b><div class="muted" style="font-size:12px">نجمة لكل 4 كلمات</div></div><div class="stars" id="stars">${starSvg(0)}${starSvg(0)}${starSvg(0)}</div></div>
    </div>
  </div>`;
}
function bigIllus() { return `<svg viewBox="0 0 800 140" preserveAspectRatio="xMidYMid slice" style="width:100%;height:100%"><circle cx="690" cy="40" r="24" fill="#FFD84D"/><g stroke="#FFD84D" stroke-width="4" stroke-linecap="round">${[0, 1, 2, 3, 4, 5, 6, 7].map(i => { const a = i * Math.PI / 4; return `<line x1="${690 + Math.cos(a) * 32}" y1="${40 + Math.sin(a) * 32}" x2="${690 + Math.cos(a) * 42}" y2="${40 + Math.sin(a) * 42}"/>`; }).join('')}</g><ellipse cx="160" cy="34" rx="44" ry="13" fill="#fff" opacity=".9"/><ellipse cx="420" cy="26" rx="36" ry="11" fill="#fff" opacity=".8"/><circle cx="130" cy="70" r="40" fill="#58C27D"/><circle cx="96" cy="84" r="28" fill="#4FB672"/><rect x="124" y="92" width="12" height="40" fill="#8A5A36"/><ellipse cx="520" cy="112" rx="40" ry="20" fill="#F2A65A"/><circle cx="552" cy="96" r="18" fill="#F2A65A"/><path d="M542 82l5-12 7 9zM556 81l8-10 2 12z" fill="#F2A65A"/><circle cx="557" cy="94" r="2.5" fill="#3B2B20"/><path d="M482 108c-14-4-18-18-10-26" stroke="#F2A65A" stroke-width="7" fill="none" stroke-linecap="round"/><g transform="translate(330 70)"><circle r="14" fill="#6B4A3A"/><rect x="-16" y="12" width="32" height="44" rx="12" fill="#FF7FA8"/><circle cx="0" cy="0" r="12" fill="#F3C0A0"/></g></svg>`; }
function toggleLadder(on) { $$('.w').forEach((el, i) => { el.querySelector('.lv')?.remove(); if (on) { const s = document.createElement('span'); s.className = 'lv'; s.style.cssText = 'position:absolute;left:50%;bottom:-6px;transform:translateX(-50%)'; s.innerHTML = lvlBars(STORY.words[i][1]); el.appendChild(s); } }); }
let SES = null;
function stopSession(user) { if (SES) { SES.timers.forEach(clearTimeout); cancelAnimationFrame(SES.raf); SES.stop = true; if (user) toast('استراحة قصيرة — نكمل متى شئتِ', 'pause'); } SES = null; }
function ensureSes() { if (!SES) SES = {i: 0, tried: false, timers: [], raf: 0, level: 0, auto: false, ok: 0}; return SES; }
function waveLoop() { const bars = $$('#wave i'); const t0 = performance.now(); const loop = () => { if (!SES) return; const t = (performance.now() - t0) / 1000; bars.forEach((b, i) => { const amp = SES.level; b.style.height = (8 + amp * (30 + 60 * Math.abs(Math.sin(t * 7 + i * .6) * Math.sin(t * 2.3 + i * .23)))) + '%'; }); SES.raf = requestAnimationFrame(loop); }; loop(); }
function moveFinger(el) { const f = $('#finger'), pg = $('#page'); if (!f || !el) return; const r = el.getBoundingClientRect(), pr = pg.getBoundingClientRect(); f.style.opacity = 1; f.style.left = (r.left - pr.left + r.width / 2 - 23) + 'px'; f.style.top = (r.bottom - pr.top - 6) + 'px'; }
function sessionAuto() { const s = ensureSes(); if (s.auto) return; s.auto = true; $('#playBtn').innerHTML = ic('wave') + 'الجلسة جارية…'; waveLoop(); sessionStep(s.i); }
function sessionStep(i) {
  const s = ensureSes(); if (s.busy || i !== s.i) { if (i !== s.i) toast('اقرئي الكلمات بالترتيب', 'info'); return; }
  if (!s.raf) waveLoop();
  s.busy = true; const W = STORY.words[i], el = $(`.w[data-i="${i}"]`);
  $$('.w').forEach(x => x.classList.remove('cur')); el.classList.add('cur'); moveFinger(el);
  $('#fb').className = 'feedback'; $('#status').textContent = 'الكاميرا وجدت الكلمة — أنا أسمعك…';
  $('#wordnow').textContent = W[0]; const ph = W[2].split(' ');
  $('#phones').innerHTML = ph.map(p => `<span>${p}</span>`).join('');
  const T = (f, ms) => s.timers.push(setTimeout(f, ms));
  T(() => { s.level = 1; }, 250);
  const miss = i === STORY.miss && !s.tried;
  ph.forEach((p, k) => T(() => { const sp = $$('#phones span')[k]; if (!sp) return; if (miss && k === STORY.missPhone) sp.className = 'bad'; else sp.className = 'ok'; }, 600 + k * 110));
  T(() => {
    s.level = .12; s.busy = false;
    if (miss) {
      s.tried = true; el.classList.remove('cur'); el.classList.add('bad');
      $('#status').textContent = 'قريبة جدًا!';
      const fb = $('#fb'); fb.className = 'feedback try show';
      fb.innerHTML = `<div style="display:flex;gap:14px;align-items:flex-start"><div style="width:46px;height:46px;border-radius:15px;background:var(--coral-soft);color:var(--coral);display:grid;place-items:center;flex:none">${ic('ear')}</div><div><b style="font-size:17px">اسمعي الشدّة على الطاء</b><div style="font-family:var(--f-kid);font-weight:700;font-size:34px;margin-top:4px;color:#2B2433">قِطْ · طَةً</div><div class="muted" style="font-size:13px">الطاء تُقرأ مرتين: قِطْ ثم طَةً. خذي وقتك.</div>
        <button class="btn coral sm" style="margin-top:12px" onclick="retry()">${ic('mic', 'sm')}أحاول مرة أخرى</button></div></div>`;
      if (s.auto) T(retry, 2600);
      return;
    }
    el.classList.remove('cur', 'bad'); el.classList.add(i === STORY.miss ? 'fixed' : 'ok'); s.ok++;
    burst(el, i === STORY.miss);
    $('#status').textContent = i === STORY.miss ? 'أحسنتِ! هكذا تمامًا' : ['ممتاز!', 'رائع!', 'أحسنتِ!', 'صحيحة!'][i % 4];
    if (i === STORY.miss) { const fb = $('#fb'); fb.className = 'feedback good show'; fb.innerHTML = `<div style="display:flex;gap:12px;align-items:center"><div style="width:42px;height:42px;border-radius:14px;background:var(--mint);color:#fff;display:grid;place-items:center">${ic('check')}</div><div><b style="font-size:16px">أحسنتِ! سمعتُ الشدّة واضحة</b><div style="font-size:13px">ستعود «قِطَّةً» للمراجعة غدًا</div></div></div>`; }
    s.i++; $('#cnt').textContent = `${s.i} / ${STORY.words.length}`; $('#pbar').style.width = (s.i / STORY.words.length * 100) + '%';
    $$('#stars .star').forEach((st, k) => st.classList.toggle('on', s.ok >= (k + 1) * 4 - 1));
    if (s.i >= STORY.words.length) { T(celebrate, 900); return; }
    if (s.auto) T(() => sessionStep(s.i), i === STORY.miss ? 1500 : 650);
  }, 600 + ph.length * 110 + 350);
}
function retry() { const s = ensureSes(); if (s.busy) return; $(`.w[data-i="${STORY.miss}"]`).classList.remove('bad'); $('#fb').className = 'feedback'; sessionStep(STORY.miss); }
function burst(el, big) { const pg = $('#page'), r = el.getBoundingClientRect(), pr = pg.getBoundingClientRect(); const b = document.createElement('div'); b.className = 'burst'; b.style.left = (r.left - pr.left + r.width / 2) + 'px'; b.style.top = (r.top - pr.top + 10) + 'px'; const cols = ['#FFC34D', '#1FC794', '#4C5BFF', '#FF7657', '#8B6CFF']; for (let k = 0; k < (big ? 22 : 9); k++) { const i = document.createElement('i'); const a = Math.random() * Math.PI * 2, d = 40 + Math.random() * (big ? 110 : 50); i.style.cssText = `background:${cols[k % 5]};--x:${Math.cos(a) * d}px;--y:${Math.sin(a) * d - 30}px`; b.appendChild(i); } pg.appendChild(b); setTimeout(() => b.remove(), 1000); }
function celebrate() {
  const s = SES; if (s) { s.auto = false; s.level = 0; }
  const d = document.createElement('div'); d.className = 'celebrate';
  d.innerHTML = `<div class="box"><div style="display:flex;justify-content:center;gap:10px">${starSvg(1)}${starSvg(1)}${starSvg(1)}</div>
    <div style="font-family:var(--f-kid);font-weight:700;font-size:56px;line-height:1.1;margin-top:10px">أحسنتِ يا ليان!</div>
    <p class="muted" style="font-size:16px;margin-top:6px">قرأتِ الصفحة كلها، وصحّحتِ كلمة واحدة بنفسك.</p>
    <div class="grid g3" style="margin-top:22px;gap:12px">
      <div class="card flat"><div class="num" style="font-size:34px;font-weight:300">11</div><div class="muted" style="font-size:12.5px">كلمة قرأتِها</div></div>
      <div class="card flat"><div class="num" style="font-size:34px;font-weight:300">1</div><div class="muted" style="font-size:12.5px">تصحيح ذاتي</div></div>
      <div class="card flat"><div class="num" style="font-size:34px;font-weight:300">4<small style="font-size:14px"> د</small></div><div class="muted" style="font-size:12.5px">مدة القراءة</div></div></div>
    <div style="margin-top:18px;padding:16px;border-radius:20px;background:var(--indigo-soft);display:flex;align-items:center;gap:14px;text-align:start">
      <div style="width:44px;height:44px;border-radius:14px;background:var(--indigo);color:#fff;display:grid;place-items:center">${ic('layers')}</div>
      <div style="flex:1"><b>كلمة صعدت درجة!</b><div class="muted" style="font-size:13px">ستظهر بتشكيل أقل في المرة القادمة</div></div>
      <div style="font-family:var(--f-kid);font-weight:700;font-size:26px;direction:rtl">الحَدِيقةِ <span style="color:var(--indigo)">←</span> الحديقةِ</div></div>
    <div style="display:flex;gap:10px;justify-content:center;margin-top:24px"><button class="btn primary" onclick="this.closest('.celebrate').remove();go('student','home')">${ic('home', 'sm')}العودة لرحلتي</button><button class="btn ghost" onclick="this.closest('.celebrate').remove();go('student','read')">اقرئي مرة أخرى</button></div></div>`;
  document.body.appendChild(d);
}
function kWords() {
  const groups = [['للمراجعة اليوم', w => w[2] === 'اليوم', 'coral'], ['أتدرّب عليها', w => w[2] !== 'اليوم' && w[2] !== 'أتقنتها', 'sun'], ['أتقنتها', w => w[2] === 'أتقنتها', 'mint']];
  return `<div class="fadein">
    <div style="display:flex;align-items:flex-end;justify-content:space-between;margin-bottom:22px"><div><div class="eyebrow">MY WORDS</div><h1 style="font-family:var(--f-kid);font-size:52px;line-height:1.1">حديقة كلماتي</h1><p class="muted">كل كلمة تكبر مثل نبتة: تبدأ بكل حركاتها، وتخفّ حركاتها كلما أتقنتِها.</p></div>
      <div class="card" style="border-radius:24px;padding:16px 20px;display:flex;gap:22px;align-items:center">${[1, 2, 3, 4].map(l => `<div style="text-align:center">${lvlBars(l)}<div style="font-size:11.5px;color:var(--muted);margin-top:6px">${['كل الحركات', 'المواضع الصعبة', 'ما يميّز المعنى', 'بلا حركات'][l - 1]}</div></div>`).join('')}</div></div>
    <div class="grid g3" style="gap:22px">${groups.map(([t, f, c]) => `<div class="card" style="border-radius:30px;padding:24px"><div class="hd"><h3><span class="chip ${c}">${MYWORDS.filter(f).length}</span>${t}</h3></div>
      <div style="display:flex;flex-direction:column;gap:10px">${MYWORDS.filter(f).map(([w, l, d]) => `<div style="display:flex;align-items:center;justify-content:space-between;padding:12px 16px;border-radius:18px;background:#FAFAFE"><span style="font-family:var(--f-kid);font-weight:700;font-size:28px">${w}</span><span style="display:flex;align-items:center;gap:12px">${d !== 'أتقنتها' ? `<span class="muted" style="font-size:12px">${d}</span>` : ''}${lvlBars(l)}</span></div>`).join('')}</div></div>`).join('')}</div></div>`;
}

// ================================================================== STAFF SHELL
function shell(role, items, body, me) {
  return `<div class="shell"><aside class="side"><div class="brand"><div class="mk"><span>م</span></div><div><b>مَدَد</b><small>${role === 'teacher' ? 'TEACHER' : 'SPECIALIST'}</small></div></div>
    <div class="nav-l">${role === 'teacher' ? 'مساحة الصف' : 'مساحة المختص'}</div>
    <nav class="nav">${items.map(([v, l, i, b]) => `<a class="${S.view === v ? 'on' : ''}" onclick="go('${role}','${v}')">${ic(i)}<span>${l}</span>${b ? `<i class="badge">${b}</i>` : ''}</a>`).join('')}</nav>
    <div class="nav-l">عام</div><nav class="nav"><a>${ic('gear')}<span>الإعدادات</span></a><a onclick="go('gate')">${ic('logout')}<span>خروج</span></a></nav>
    <div class="me"><div class="av" style="background:linear-gradient(140deg,#8C99FF,#4C5BFF)">${me[0]}</div><div><b>${me[1]}</b><small>${me[2]}</small></div></div></aside>
    <main class="main">${body}</main></div>`;
}
const topbar = (h, sub, extra = '') => `<div class="top"><div><h1>${h}</h1><div class="sub">${sub}</div></div><div class="sp"></div>${extra}<div class="search">${ic('search', 'sm')}ابحث عن طالب أو نص…</div><button class="iconbtn">${ic('bell')}<span class="n"></span></button></div>`;

// ================================================================== TEACHER
function vTeacher() {
  const items = [['overview', 'نظرة عامة', 'home'], ['class', 'طلاب الصف', 'users'], ['assign', 'إسناد نص', 'book', ''], ['reports', 'التقارير', 'chart']];
  return shell('teacher', items, ({overview: tOverview, class: tClass, assign: tAssign, reports: tReports})[S.view](), ['ن', 'أ. نورة الكندري', 'الصف الثالث (أ)']);
}
function tOverview() {
  const live = CLASS.filter(c => c.st === 'live');
  later(() => { $$('.heat .c').forEach(c => c.onclick = () => { const s = CLASS[+c.dataset.s], e = ERR[+c.dataset.e]; toast(`${s.n} · ${e.ar}: ${s.e[+c.dataset.e]}% من المواضع تحتاج مراجعة`, 'info'); }); });
  return topbar('صباح الخير، أ. نورة', 'الثلاثاء · مجموعة القراءة · الصف الثالث (أ)', `<div class="tabs"><button class="on">هذا الأسبوع</button><button>الشهر</button></div>`) + `
  <div class="grid g4">
    ${[['14', '/ 18', 'طالبًا قرأ اليوم', '3 يقرؤون الآن', 'up', 'trend'], ['64', '', 'جلسة قراءة هذا الأسبوع', '+12 عن الأسبوع الماضي', 'up', 'trend'], ['9', 'د', 'متوسط مدة الجلسة', 'الهدف 10 دقائق', '', 'clock'], ['126', '', 'كلمة أتقنها الصف', '38 كلمة صعدت درجة', 'up', 'layers']].map(([v, s, l, t, c, i], k) => `
      <div class="card kpi fadein"><div style="display:flex;justify-content:space-between;align-items:flex-start"><div class="v num">${v}<small>${s}</small></div><div style="width:42px;height:42px;border-radius:14px;background:var(--indigo-soft);color:var(--indigo);display:grid;place-items:center">${ic(i)}</div></div><div class="l">${l}</div><div class="tr ${c}">${c ? ic('trend', 'sm') : ''}${t}</div></div>`).join('')}
  </div>
  <div class="grid g-main" style="margin-top:18px">
    <div class="card fadein">
      <div class="hd"><h3>${ic('grid')}خريطة أخطاء الصف</h3><div class="legend"><span><i style="background:${heatColor(4)}"></i>نادرة</span><span><i style="background:${heatColor(22)}"></i>متوسطة</span><span><i style="background:${heatColor(42)}"></i>متكررة</span></div></div>
      <div class="heat" style="grid-template-columns:110px repeat(6,1fr)"><div></div>${ERR.map(e => `<div class="h">${e.ar}</div>`).join('')}
        ${CLASS.slice(0, 9).map((s, si) => `<div class="r"><span class="av" style="width:28px;height:28px;border-radius:9px;font-size:12px;background:${AVC[si]}">${s.g}</span>${s.n}</div>${s.e.map((v, ei) => `<div class="c" data-s="${si}" data-e="${ei}" style="background:${heatColor(v)};color:${v > 30 ? '#7A2412' : '#3D4366'}">${v}%</div>`).join('')}`).join('')}</div>
      <div style="display:flex;gap:12px;align-items:center;margin-top:16px;padding:14px 16px;border-radius:16px;background:var(--indigo-soft)"><div style="width:38px;height:38px;border-radius:12px;background:var(--indigo);color:#fff;display:grid;place-items:center">${ic('spark', 'sm')}</div><div style="flex:1;font-size:13.5px"><b>اقتراح للصف:</b> السكون والشدّة أكثر أخطاء المجموعة هذا الأسبوع. قصة «في المَدْرَسَةِ» تجمع الاثنين.</div><button class="btn primary sm" onclick="go('teacher','assign')">إسناد القصة</button></div>
    </div>
    <div style="display:grid;gap:18px;align-content:start">
      <div class="card fadein"><div class="hd"><h3><span class="dot pulse" style="color:var(--mint)"></span>يقرؤون الآن</h3><span class="chip mint">${live.length}</span></div>
        ${live.map(s => { const i = CLASS.indexOf(s); return `<div class="live"><div class="av" style="background:${AVC[i]}">${s.g}</div><div style="flex:1"><b style="font-size:14px">${s.n}</b><div class="muted" style="font-size:12px">سَلْمَى وَالْقِطَّةُ · ص 3</div></div><div style="display:flex;align-items:center;gap:4px;height:24px">${[6, 14, 9, 18, 11, 7, 15].map((h, k) => `<i style="display:block;width:3px;height:${h}px;border-radius:2px;background:var(--indigo);opacity:${.4 + k * .08}"></i>`).join('')}</div></div>`; }).join('')}</div>
      <div class="card fadein"><div class="hd"><h3>${ic('flag')}تحتاج متابعتك</h3><span class="chip coral">3</span></div>
        ${[['يوسف', 'جلستان فقط هذا الأسبوع', 3], ['ليان', 'الشدّة: 42% · تحسّن بطيء', 0], ['حمزة', 'لم يقرأ منذ يومين', 7]].map(([n, d, i]) => `<div style="display:flex;align-items:center;gap:12px;padding:10px 0;border-top:1px solid var(--line)"><div class="av" style="background:${AVC[i]};width:34px;height:34px;font-size:13px">${CLASS[i].g}</div><div style="flex:1"><b style="font-size:13.5px">${n}</b><div class="muted" style="font-size:12px">${d}</div></div><button class="btn ghost sm">${ic('send', 'sm')}تذكير</button></div>`).join('')}</div>
    </div>
  </div>
  <div class="card fadein" style="margin-top:18px"><div class="hd"><h3>${ic('chart')}نشاط القراءة اليومي</h3><div class="legend"><span><i style="background:#4C5BFF"></i>جلسات</span><span><i style="background:#C9CEFF"></i>كلمات أُتقنت (÷3)</span></div></div>
    ${bars({vals: [[10, 7], [12, 9], [14, 12], [9, 6], [13, 11], [6, 4]], labels: ['السبت', 'الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس'], colors: ['#4C5BFF', '#C9CEFF'], w: 1100, h: 170})}</div>`;
}
function tClass() {
  return topbar('طلاب الصف', '18 طالبًا · 12 معروضون هنا', `<button class="btn primary">${ic('plus', 'sm')}إضافة طالب</button>`) + `<div class="card fadein"><table class="tbl"><thead><tr><th>الطالب</th><th>اليوم</th><th>جلسات الأسبوع</th><th>كلمات أُتقنت</th><th>أكثر خطأ</th><th>الدقة خلال 5 أسابيع</th><th></th></tr></thead><tbody>
    ${CLASS.map((s, i) => { const mx = s.e.indexOf(Math.max(...s.e)); return `<tr><td><div class="who"><div class="av" style="background:${AVC[i]}">${s.g}</div><div><b>${s.n}</b><small>الصف الثالث (أ)</small></div></div></td>
      <td>${s.st === 'live' ? '<span class="chip mint"><span class="dot pulse"></span>يقرأ الآن</span>' : s.st === 'done' ? '<span class="chip line">قرأ اليوم</span>' : '<span class="chip sun">لم يقرأ بعد</span>'}</td>
      <td class="num">${s.s}</td><td class="num">${s.w}</td><td><span class="chip" style="background:${ERR[mx].c}22;color:${ERR[mx].c === '#FFC34D' ? '#9A6A00' : ERR[mx].c}">${ERR[mx].ar} · ${s.e[mx]}%</span></td>
      <td><div style="display:flex;align-items:center;gap:10px">${spark(s.tr, s.tr[4] - s.tr[0] > 8 ? '#1FC794' : '#4C5BFF')}<span class="num" style="font-size:13px">${s.tr[4]}%</span></div></td>
      <td><button class="btn ghost sm" onclick="go('specialist','profile')">الملف</button></td></tr>`; }).join('')}</tbody></table></div>`;
}
const SRC = 'ذهبت سلمى إلى الحديقة فرأت قطة صغيرة تحت الشجرة';
const LV = [
  'ذَهَبَتْ سَلْمَى إِلَى الْحَدِيقَةِ <span class="flag">فَرَأَتْ</span> قِطَّةً صَغِيرَةً تَحْتَ الشَّجَرَةِ',
  'ذهبَتْ سلمى إلى الحَدِيقةِ <span class="flag">فرأتْ</span> قِطَّةً صغيرةً تحتَ الشَّجَرةِ',
  'ذهبتْ سلمى إلى الحديقةِ <span class="flag">فرأتْ</span> قطّةً صغيرةً تحت الشّجرة',
  'ذهبت سلمى إلى الحديقة <span class="flag">فرأت</span> قطة صغيرة تحت الشجرة'];
function tAssign() {
  return topbar('إسناد نص للصف', 'الصق أي نص، ومَدَد يشكّله ويقسّمه إلى درجات', '') + `
  <div class="grid g-main2">
    <div style="display:grid;gap:18px;align-content:start">
      <div class="card fadein"><div class="hd"><h3>${ic('book')}النص الأصلي</h3><span class="chip line">بلا تشكيل</span></div>
        <textarea class="src" id="src">${SRC}</textarea>
        <button class="btn primary" style="margin-top:14px;width:100%" onclick="diacritize()">${ic('wand', 'sm')}تشكيل آلي (CATT)</button>
        <p class="note" style="margin-top:12px">${ic('shield', 'sm')}حارس الحروف يمنع النموذج من تغيير أي حرف، والكلمات التي يختلف عليها نموذجان تُعلَّم لمراجعتك.</p></div>
      <div class="card fadein"><div class="hd"><h3>${ic('users')}إلى من؟</h3></div>
        <div style="display:flex;flex-wrap:wrap;gap:8px">${['الصف كله (18)', 'مجموعة الشدّة (5)', 'مجموعة السكون (4)', 'ليان', 'يوسف'].map((x, i) => `<span class="chip ${i === 1 ? '' : 'line'}" style="height:34px;padding:0 14px;cursor:pointer" onclick="this.classList.toggle('line')">${x}</span>`).join('')}</div>
        <button class="btn dark" style="margin-top:16px;width:100%" onclick="S.assigned=true;toast('أُسند النص إلى مجموعة الشدّة · يظهر لكل طالب بدرجته', 'send')">${ic('send', 'sm')}إسناد النص</button></div>
    </div>
    <div class="card fadein" id="out" style="opacity:.45;transition:opacity .4s">
      <div class="hd"><h3>${ic('layers')}كيف سيراه كل طالب</h3><span class="chip sun">${ic('flag', 'sm')}كلمة واحدة للمراجعة</span></div>
      <div class="seg" id="seg">${[1, 2, 3, 4].map(l => `<button class="${l === S.lvl ? 'on' : ''}" onclick="setLvl(${l})"><b>${l}</b>${['تشكيل كامل', 'المواضع الصعبة', 'ما يميّز المعنى', 'بلا تشكيل'][l - 1]}</button>`).join('')}</div>
      <div class="preview" id="prev" style="margin-top:16px">${LV[S.lvl - 1]}</div>
      <div style="display:flex;gap:14px;align-items:flex-start;margin-top:16px;padding:16px;border-radius:18px;background:var(--sun-soft)">
        <div style="font-family:var(--f-kid);font-weight:700;font-size:28px">فَرَأَتْ</div><div style="flex:1;font-size:13.5px;color:#7A5300">اختلف نموذجا التشكيل هنا: «فَرَأَتْ» أم «فَرُئِيَتْ»؟ السياق يرجّح الأولى.</div>
        <button class="btn mint sm" onclick="this.closest('div').style.background='var(--mint-soft)';this.outerHTML='<span class=\\'chip mint\\'>اعتُمدت</span>'">${ic('check', 'sm')}اعتماد</button></div>
      <div class="grid g3" style="margin-top:16px;gap:12px">
        <div class="card flat"><div class="num" style="font-size:28px;font-weight:300">9</div><div class="muted" style="font-size:12px">كلمات</div></div>
        <div class="card flat"><div class="num" style="font-size:28px;font-weight:300">3</div><div class="muted" style="font-size:12px">كلمات بالشدّة</div></div>
        <div class="card flat"><div class="num" style="font-size:28px;font-weight:300">0</div><div class="muted" style="font-size:12px">حروف غيّرها النموذج</div></div></div>
      <p class="note" style="margin-top:14px">${ic('info', 'sm')}كل طالب يرى الكلمة بالدرجة التي وصل إليها هو: الكلمة التي أتقنها تظهر بتشكيل أقل.</p>
    </div>
  </div>`;
}
function diacritize() { const o = $('#out'); o.style.opacity = 1; setLvl(1); toast('شُكّل النص · خطأ التشكيل الآلي المقيس 3.05%', 'wand'); }
function setLvl(l) { S.lvl = l; $$('#seg button').forEach((b, i) => b.classList.toggle('on', i === l - 1)); const p = $('#prev'); p.style.opacity = 0; setTimeout(() => { p.innerHTML = LV[l - 1]; p.style.transition = 'opacity .3s'; p.style.opacity = 1; }, 150); }
function tReports() {
  return topbar('التقارير', 'ملخص أسبوعي للصف يُرسل للأهل والمختص', `<button class="btn primary">${ic('down', 'sm')}تنزيل PDF</button>`) + `<div class="grid g2">
    <div class="card fadein"><div class="hd"><h3>${ic('chart')}أنواع الأخطاء في الصف</h3></div><div style="display:flex;align-items:center;gap:28px">${donut(ERR.map((e, i) => ({v: CLASS.reduce((a, s) => a + s.e[i], 0), c: e.c})), 190, 26)}<div style="display:grid;gap:10px;flex:1">${ERR.map((e, i) => { const v = CLASS.reduce((a, s) => a + s.e[i], 0); return `<div style="display:flex;align-items:center;gap:10px;font-size:13.5px"><i style="width:10px;height:10px;border-radius:3px;background:${e.c}"></i><span style="flex:1">${e.ar}</span><b class="num">${Math.round(v / CLASS.length)}%</b></div>`; }).join('')}</div></div></div>
    <div class="card fadein"><div class="hd"><h3>${ic('layers')}كلمات الصف على سلّم التشكيل</h3></div>${bars({vals: [212, 164, 118, 126], labels: ['1 · كامل', '2 · الصعب', '3 · المعنى', '4 · بلا'], colors: ['#4C5BFF'], w: 560, h: 210})}</div></div>`;
}

// ================================================================== SPECIALIST
function vSpecialist() {
  const items = [['caseload', 'الحالات', 'users', '2'], ['profile', 'ملف ليان', 'target'], ['plan', 'مسودة الخطة', 'plan', S.approved ? '' : '1']];
  return shell('specialist', items, ({caseload: sCaseload, profile: sProfile, plan: sPlan})[S.view](), ['ر', 'أ. ريم العتيبي', 'أخصائية صعوبات تعلّم']);
}
function sCaseload() {
  const cases = [[0, 'ليان', 'الشدّة والسكون', 'متوسط آخر قياسين أبطأ من المتوقع', 'coral', [40, 44, 47, 52, 58], 'مراجعة الخطة'], [4, 'مريم', 'الشدّة', 'تقدّم ضمن المتوقع', 'mint', [55, 58, 60, 63, 66], 'مستقر'], [3, 'يوسف', 'السكون والأصوات المتقاربة', 'جلسات قليلة — البيانات غير كافية', 'sun', [38, 37, 39, 38, 40], 'بيانات قليلة'], [7, 'حمزة', 'الأصوات المتقاربة', 'تحسّن بعد تغيير الخطة', 'mint', [45, 47, 46, 49, 51], 'تحسّن']];
  return topbar('صباح الخير، أ. ريم', '4 حالات نشطة · مسودة واحدة بانتظار مراجعتك') + `
  <div class="grid g-main">
    <div class="grid g2" style="align-content:start">${cases.map(([ai, n, f, d, c, tr, st]) => `
      <div class="card case fadein" onclick="go('specialist','profile')"><div style="display:flex;align-items:center;gap:14px"><div class="av lg" style="background:${AVC[ai]}">${CLASS[ai].g}</div><div style="flex:1"><b style="font-size:18px">${n}</b><div class="muted" style="font-size:13px">التركيز: ${f}</div></div><span class="chip ${c}">${st}</span></div>
        <div style="display:flex;align-items:flex-end;justify-content:space-between;margin-top:18px"><div><div class="muted" style="font-size:12px">دقة القراءة · 5 أسابيع</div><div class="num" style="font-size:34px;font-weight:300">${tr[4]}%</div></div>${spark(tr, c === 'coral' ? '#FF7657' : '#4C5BFF', 150, 50)}</div>
        <div class="note" style="margin-top:12px">${ic(c === 'coral' ? 'flag' : 'info', 'sm')}${d}</div></div>`).join('')}</div>
    <div style="display:grid;gap:18px;align-content:start">
      <div class="card dark ai fadein"><div class="t">${ic('spark', 'sm')}ملخص الذكاء الاصطناعي · هذا الأسبوع</div><h2>ليان تتحسّن في الشدّة، لكن متوسط آخر قياسين أبطأ من المتوقع. المسودة تقترح التركيز على الشدّة والسكون.</h2>
        <div class="row"><div><b>42%</b><small>أخطاء الشدّة</small></div><div><b>14</b><small>جلسة</small></div><div><b>126</b><small>محاولة</small></div></div>
        <button class="btn" style="margin-top:20px;background:#fff;color:var(--ink);position:relative;z-index:1" onclick="go('specialist','plan')">${ic('plan', 'sm')}مراجعة المسودة</button></div>
      <div class="card fadein"><div class="hd"><h3>${ic('shield')}موثوقية التنبيهات</h3><span class="chip line">قياس على متحدثين جدد</span></div>
        <div style="display:flex;align-items:center;gap:18px">${gauge(1.5, 5, 190, '#1FC794')}<div><div class="num latin" style="font-size:44px;font-weight:300;line-height:1;text-align:right">1.5<small style="font-size:16px;color:var(--muted)"> / 5</small></div><div class="muted" style="font-size:12.5px;margin-top:6px">إنذار خاطئ لكل 100 كلمة مقروءة صحيحًا. الحدّ المسموح 5.</div></div></div></div>
    </div>
  </div>
  <div class="card fadein" style="margin-top:18px"><div class="hd"><h3>${ic('cal')}أسبوعك</h3><span class="chip line">الأسبوع 8</span></div>
    <div class="grid" style="grid-template-columns:repeat(5,1fr);gap:12px">${[['الأحد', [['9:00', 'مراجعة مسودة ليان', 'coral'], ['12:30', 'جلسة مع مريم', 'indigo']]], ['الاثنين', [['10:00', 'لقاء أهل يوسف', 'sun']]], ['الثلاثاء', [['9:30', 'قياس دوري: حمزة', 'mint'], ['11:00', 'تنسيق مع أ. نورة', 'indigo']]], ['الأربعاء', [['13:00', 'قياس دوري: ليان', 'mint']]], ['الخميس', [['10:30', 'تقرير شهري للمركز', 'line']]]].map(([d, it], k) => `<div style="padding:14px;border-radius:18px;background:${k === 0 ? 'var(--indigo-soft)' : '#FAFAFE'}"><div style="font-weight:600;font-size:13.5px;margin-bottom:10px">${d}${k === 0 ? ' · اليوم' : ''}</div>${it.map(([t, l, c]) => `<div style="background:#fff;border-radius:12px;padding:10px 12px;margin-top:8px;box-shadow:var(--sh-1);border-inline-start:3px solid var(--${c === 'line' ? 'line-2' : c})"><div class="num muted" style="font-size:11.5px">${t}</div><div style="font-size:13px;font-weight:500">${l}</div></div>`).join('')}</div>`).join('')}</div></div>`;
}
function sProfile() {
  later(() => { $$('.flagw').forEach(f => f.onclick = () => openEvidence(+f.dataset.k)); });
  return `<div class="top"><div class="caseh"><div class="av xl" style="background:${AVC[0]}">ل</div><div><h1>ليان · 8 سنوات</h1><div class="meta"><span class="chip line">الصف الثالث (أ)</span><span class="chip line">14 جلسة · 8 أسابيع</span><span class="chip coral">${ic('flag', 'sm')}متابعة: تحسّن أبطأ من المتوقع</span></div></div></div><div class="sp"></div><button class="btn ghost">${ic('down', 'sm')}ملخص للأهل</button><button class="btn primary" onclick="go('specialist','plan')">${ic('plan', 'sm')}مسودة الخطة</button></div>
  <div class="grid g-main">
    <div class="card fadein"><div class="hd"><h3>${ic('trend')}نسبة الأخطاء حسب النوع · 8 أسابيع</h3><div class="legend"><span><i style="background:#FF7657"></i>الشدّة</span><span><i style="background:#8B6CFF"></i>السكون</span><span><i style="background:#4C5BFF"></i>الحركات</span><span><i style="background:#B9BED9"></i>المتوقع للشدّة</span></div></div>
      ${lineChart({labels: LIYAN.weeks, series: [{v: LIYAN.expected, c: '#B9BED9', dash: 1}, {v: LIYAN.haraka, c: '#4C5BFF'}, {v: LIYAN.sukun, c: '#8B6CFF'}, {v: LIYAN.shadda, c: '#FF7657', area: 1}], w: 760, h: 260})}
      <div class="note" style="margin-top:8px">${ic('info', 'sm')}قاعدة الإحالة: لا يقترح النظام تقييمًا متخصصًا إلا إذا كان متوسط آخر قياسين أبطأ من المتوقع، فلا تُبنى إحالة على يوم سيئ واحد.</div></div>
    <div class="card dark ai fadein"><div class="t">${ic('spark', 'sm')}ما لاحظه مَدَد</div><h2>تُسقط ليان الشدّة في الكلمات القصيرة، وتضيف حركة على الساكن في وسط الكلمة. الحركات القصيرة تتحسّن بثبات.</h2>
      <div class="row"><div><b>−20</b><small>نقطة في الشدّة</small></div><div><b>−11</b><small>في الحركات</small></div><div><b>12</b><small>كلمة بلا تشكيل</small></div></div>
      <div style="margin-top:22px;position:relative;z-index:1"><div class="muted" style="font-size:12px;margin-bottom:8px">كلمات ليان على سلّم التشكيل</div><div style="display:flex;height:14px;border-radius:7px;overflow:hidden;gap:3px">${LIYAN.ladder.map((v, i) => `<i style="flex:${v};background:${['#FF7657', '#FFC34D', '#8B6CFF', '#1FC794'][i]}"></i>`).join('')}</div>
        <div style="display:flex;justify-content:space-between;font-size:11.5px;color:#C9CEF5;margin-top:8px">${LIYAN.ladder.map((v, i) => `<span>${i + 1} · ${v}</span>`).join('')}</div></div></div>
  </div>
  <div class="grid g-main2" style="margin-top:18px">
    <div class="card fadein"><div class="hd"><h3>${ic('chart')}أنواع الأخطاء · آخر أسبوعين</h3></div>
      ${ERR.map((e, i) => { const v = [24, 38, 42, 18, 9, 14][i]; return `<div style="display:flex;align-items:center;gap:12px;margin:12px 0"><span style="width:120px;font-size:13.5px">${e.ar}</span><div class="bar" style="flex:1;height:10px"><i style="width:${v / 50 * 100}%;background:${e.c}"></i></div><b class="num" style="width:44px;text-align:end">${v}%</b></div>`; }).join('')}
      <p class="note">${ic('info', 'sm')}النسبة = المواضع التي نُبّه فيها ÷ كل مواضع هذا النوع في النصوص المقروءة.</p></div>
    <div class="card fadein"><div class="hd"><h3>${ic('clock')}الجلسات الأخيرة · اضغط على كلمة لرؤية الدليل</h3></div>
      <div class="timeline">
        <div class="tl c"><div class="when">اليوم · 9:12 ص · 4 دقائق</div><b>سَلْمَى وَالْقِطَّةُ · ص 3</b><div>${[0, 2].map(k => `<span class="flagw" data-k="${k}">${FLAGS[k].w}<small>${FLAGS[k].type}</small></span>`).join('')}</div></div>
        <div class="tl c"><div class="when">أمس · 8:55 ص · 9 دقائق</div><b>في المَدْرَسَةِ · ص 1–2</b><div>${[1, 3].map(k => `<span class="flagw" data-k="${k}">${FLAGS[k].w}<small>${FLAGS[k].type}</small></span>`).join('')}</div></div>
        <div class="tl"><div class="when">الأحد · 9:05 ص · 10 دقائق</div><b>القِطَّةُ والحَلِيبُ</b><div class="muted" style="font-size:13px;margin-top:4px">قراءة دون تنبيهات · كلمتان صعدتا درجة</div></div>
      </div></div>
  </div>`;
}
function openEvidence(k) {
  const F = FLAGS[k]; const d = document.createElement('div'); d.className = 'modal'; d.onclick = e => { if (e.target === d) d.remove(); };
  const base = 230, sc = 30, tau = 4, n = F.ph.length, bw = 640 / n;
  let svg = `<line x1="0" x2="660" y1="${base - tau * sc}" y2="${base - tau * sc}" stroke="#E8A317" stroke-width="2" stroke-dasharray="7 7"/><text x="4" y="${base - tau * sc - 8}" fill="#B07A00" font-size="13" font-family="Readex Pro" font-weight="600">τ = 4</text><line x1="0" x2="660" y1="${base}" y2="${base}" stroke="#E4E6F1"/>`;
  F.ph.forEach((p, i) => { const v = F.ev[i], bad = i === F.bad, x = 10 + i * bw; svg += `<rect x="${x + bw * .18}" y="${base - v * sc}" width="${bw * .64}" height="${v * sc}" rx="8" fill="${bad ? '#FF7657' : '#C9CEFF'}"/><rect x="${x + bw * .12}" y="${base + 10}" width="${bw * .76}" height="34" rx="9" fill="${bad ? '#FF7657' : '#ECEEFF'}"/><text x="${x + bw / 2}" y="${base + 32}" text-anchor="middle" font-family="Readex Pro" font-size="15" fill="${bad ? '#fff' : '#3341E6'}">${p}</text>`; });
  d.innerHTML = `<div class="box"><div style="display:flex;align-items:center;gap:14px"><div><div class="eyebrow">EVIDENCE · GOP</div><h2 style="font-size:24px;margin-top:4px">لماذا نبّه مَدَد على «${F.w}»؟</h2></div><div class="sp" style="flex:1"></div><button class="btn ghost icon" onclick="this.closest('.modal').remove()">${ic('x')}</button></div>
    <div style="display:flex;gap:12px;margin-top:16px;flex-wrap:wrap"><div class="card flat" style="flex:1;min-width:150px"><div class="muted" style="font-size:12px">المكتوب في الصفحة</div><div style="font-family:var(--f-kid);font-weight:700;font-size:34px">${F.w}</div></div><div class="card flat" style="flex:1;min-width:150px;border-color:var(--coral)"><div class="muted" style="font-size:12px">ما سمعه النموذج غالبًا</div><div style="font-family:var(--f-kid);font-weight:700;font-size:34px;color:#B33A20">${F.said}</div></div><div class="card flat" style="flex:1;min-width:150px"><div class="muted" style="font-size:12px">نوع الخطأ</div><div style="font-size:22px;font-weight:600;margin-top:8px">${F.type}</div><div class="muted latin" style="font-size:12px">${F.alt}</div></div></div>
    <div style="margin-top:18px"><div class="muted" style="font-size:12.5px;margin-bottom:6px">لكل صوت متوقع: كم يتفوّق صوت بديل عليه في التسجيل. التنبيه يحدث فقط إذا تجاوز الحدّ τ.</div><svg viewBox="0 0 660 290" style="width:100%;direction:ltr">${svg}</svg></div>
    <div style="display:flex;gap:10px;margin-top:6px;flex-wrap:wrap"><button class="btn ghost sm">${ic('play', 'sm')}استمع للمقطع</button><button class="btn ghost sm" onclick="toast('سُجّل: التنبيه صحيح')">${ic('check', 'sm')}التنبيه صحيح</button><button class="btn ghost sm" onclick="toast('سُجّل كإنذار خاطئ · يُحتسب في موثوقية النظام')">${ic('x', 'sm')}إنذار خاطئ</button></div>
    <p class="note" style="margin-top:14px">${ic('shield', 'sm')}النطق اللهجي المعروف (مثل القاف والجيم) لا يُحتسب خطأً. الحركات لا تسامح فيها.</p></div>`;
  document.body.appendChild(d);
}
function sPlan() {
  const G = S.goals; const kept = G.filter(g => g.state === 'kept').length, rem = G.filter(g => g.state === 'removed').length;
  return `<div class="top"><div><div class="eyebrow">DRAFT PLAN · ليان</div><h1 style="margin-top:4px">مسودة خطة الأسابيع الأربعة القادمة</h1><div class="sub">مبنية على 14 جلسة و126 محاولة · راجعي كل هدف: أبقيه، أو عدّليه، أو احذفيه</div></div><div class="sp"></div></div>
  <div class="grid g-main">
    <div style="display:grid;gap:14px;align-content:start">
      <div class="draftband ${S.approved ? 'approved' : ''}">${ic(S.approved ? 'check' : 'info')}${S.approved ? 'اعتمدتِ الخطة اليوم 10:24 ص · تظهر الآن لمعلّمة الصف وللأهل' : 'مسودة خطة — ليست خطة. لا يصل شيء للطفل أو الأهل قبل اعتمادك.'}</div>
      ${G.map((g, i) => `<div class="goal ${g.state} fadein"><div style="display:flex;gap:14px;align-items:flex-start"><div class="gn">${i + 1}</div><div style="flex:1"><div class="gt" ${g.edit ? 'contenteditable="true" style="outline:2px solid var(--indigo);border-radius:8px;padding:4px"' : ''} id="gt${i}">${g.t}</div><div class="note" style="margin-top:6px">${ic('chart', 'sm')}الدليل: ${g.ev}</div>
        <div class="ex">${g.ex.map(x => `<span class="chip line">${x}</span>`).join('')}</div></div>
        <div class="acts"><button class="k ${g.state === 'kept' ? 'on' : ''}" title="أبقِ" onclick="goal(${i},'kept')">${ic('check', 'sm')}</button><button title="عدّل" onclick="goalEdit(${i})">${ic('edit', 'sm')}</button><button class="x ${g.state === 'removed' ? 'on' : ''}" title="احذف" onclick="goal(${i},'removed')">${ic('x', 'sm')}</button></div></div></div>`).join('')}
      <button class="btn ghost" style="border-style:dashed;height:56px" onclick="addGoal()">${ic('plus', 'sm')}إضافة هدف من عندك</button>
    </div>
    <div style="display:grid;gap:18px;align-content:start">
      <div class="card fadein"><div class="hd"><h3>${ic('plan')}قبل الاعتماد</h3></div>
        <div class="grid g3" style="gap:10px">${[['أُبقي', kept, 'mint'], ['حُذف', rem, 'coral'], ['بانتظارك', G.length - kept - rem, 'line']].map(([l, v, c]) => `<div style="text-align:center;padding:14px 6px;border-radius:16px;background:${c === 'mint' ? 'var(--mint-soft)' : c === 'coral' ? 'var(--coral-soft)' : '#F4F5FA'}"><div class="num" style="font-size:30px;font-weight:300">${v}</div><div style="font-size:12px;color:var(--text-2)">${l}</div></div>`).join('')}</div>
        <button class="btn primary" style="width:100%;margin-top:16px;height:52px" ${S.approved ? 'disabled style="width:100%;margin-top:16px;height:52px;opacity:.5"' : ''} onclick="approve()">${ic('check', 'sm')}${S.approved ? 'معتمدة' : 'اعتماد الخطة'}</button>
        <div class="log">${(S.log || []).map(l => `<div>${ic('clock', 'sm')}${l}</div>`).join('')}</div>
        <p class="note" style="margin-top:12px">${ic('info', 'sm')}يُسجّل النظام ما أبقيتِه وما حذفتِه، ليقيس المركز فائدة المسودات مع الوقت.</p></div>
      <div class="card fadein"><div class="hd"><h3>${ic('target')}أين ستُقاس الأهداف</h3></div>
        ${[['الشدّة', 42, 25, '#FF7657'], ['السكون', 38, 20, '#8B6CFF'], ['كلمات في الدرجة 3+', 27, 37, '#1FC794']].map(([l, a, b, c]) => `<div style="margin:14px 0"><div style="display:flex;justify-content:space-between;font-size:13px"><span>${l}</span><span class="num">${a}${l.includes('كلمات') ? '' : '%'} ← <b>${b}${l.includes('كلمات') ? '' : '%'}</b></span></div><div class="bar" style="height:10px;margin-top:8px;position:relative"><i style="width:${Math.min(100, a / 50 * 100)}%;background:${c};opacity:.35"></i><span style="position:absolute;top:-4px;height:18px;width:3px;border-radius:2px;background:${c};right:${Math.min(100, b / 50 * 100)}%"></span></div></div>`).join('')}</div>
    </div>
  </div>`;
}
function goal(i, st) { const g = S.goals[i]; g.state = g.state === st ? 'open' : st; g.edit = false; (S.log = S.log || []).push(`${st === 'kept' ? 'أُبقي' : 'حُذف'} الهدف ${i + 1}`); render(); }
function goalEdit(i) { const g = S.goals[i]; if (g.edit) { g.t = $('#gt' + i).textContent; g.edit = false; (S.log = S.log || []).push(`عُدّل الهدف ${i + 1}`); g.state = 'kept'; } else g.edit = true; render(); if (g.edit) setTimeout(() => $('#gt' + i)?.focus(), 30); }
function addGoal() { S.goals.push({t: 'هدف جديد: اكتبي الهدف هنا', ev: 'أضافته المختصة', ex: ['تمرين من اختيارك'], state: 'open', edit: true}); render(); setTimeout(() => $('#gt' + (S.goals.length - 1))?.focus(), 30); }
function approve() { if (S.goals.some(g => g.state === 'open')) { toast('راجعي كل الأهداف أولًا: أبقِ أو احذف', 'info'); return; } S.approved = true; (S.log = S.log || []).push('اعتُمدت الخطة · أ. ريم العتيبي'); render(); toast('اعتُمدت الخطة · أُرسلت لمعلّمة الصف'); }

// ------------------------------------------------------------------ boot
window.go = go; window.sessionStep = sessionStep; window.sessionAuto = sessionAuto; window.retry = retry; window.stopSession = stopSession; window.toggleLadder = toggleLadder;
window.diacritize = diacritize; window.setLvl = setLvl; window.goal = goal; window.goalEdit = goalEdit; window.addGoal = addGoal; window.approve = approve; window.toast = toast; window.S = S;
(function boot() { const h = (location.hash || '').slice(1).split('-'); if (['student', 'teacher', 'specialist'].includes(h[0])) { S.role = h[0]; S.view = h[1] || ({student: 'home', teacher: 'overview', specialist: 'caseload'})[h[0]]; } render(); })();

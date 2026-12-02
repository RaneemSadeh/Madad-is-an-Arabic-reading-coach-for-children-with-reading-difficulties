// Arabic children's book pages drawn on canvas (3328x2200 spreads, left half = left page).
export const W = 3328, H = 2200, HALF = 1664;
const INK = '#3b2440', PAPER = '#fffaf0';

function paper(x) {
  x.fillStyle = PAPER; x.fillRect(0, 0, W, H);
  const g = x.createLinearGradient(HALF - 140, 0, HALF + 140, 0);
  g.addColorStop(0, 'rgba(120,90,60,0)'); g.addColorStop(.5, 'rgba(120,90,60,.22)'); g.addColorStop(1, 'rgba(120,90,60,0)');
  x.fillStyle = g; x.fillRect(HALF - 140, 0, 280, H);
}
function pageNum(x, n, cx) { x.font = '600 70px "Baloo Bhaijaan 2"'; x.fillStyle = '#b08a6a'; x.textAlign = 'center'; x.direction = 'rtl'; x.fillText(n, cx, H - 90); }

// ---- illustrations ----
function sun(x, cx, cy, r) {
  x.save(); x.fillStyle = '#ffc93c'; x.strokeStyle = '#ffb000'; x.lineWidth = 14; x.lineCap = 'round';
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; x.beginPath(); x.moveTo(cx + Math.cos(a) * r * 1.25, cy + Math.sin(a) * r * 1.25); x.lineTo(cx + Math.cos(a) * r * 1.6, cy + Math.sin(a) * r * 1.6); x.stroke(); }
  x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill();
  x.fillStyle = INK; x.beginPath(); x.arc(cx - r * .32, cy - r * .1, r * .08, 0, 7); x.arc(cx + r * .32, cy - r * .1, r * .08, 0, 7); x.fill();
  x.strokeStyle = INK; x.lineWidth = 9; x.beginPath(); x.arc(cx, cy + r * .1, r * .35, .2 * Math.PI, .8 * Math.PI); x.stroke(); x.restore();
}
function tree(x, cx, by, s) {
  x.save(); x.fillStyle = '#9a6b47'; x.fillRect(cx - 28 * s, by - 260 * s, 56 * s, 260 * s);
  x.fillStyle = '#6cc070'; [[0, -360, 170], [-120, -290, 120], [120, -290, 120], [0, -480, 120]].forEach(([dx, dy, r]) => { x.beginPath(); x.arc(cx + dx * s, by + dy * s, r * s, 0, 7); x.fill(); });
  x.fillStyle = '#ff6f61'; [[-60, -380], [70, -330], [10, -470], [-130, -280], [130, -260]].forEach(([dx, dy]) => { x.beginPath(); x.arc(cx + dx * s, by + dy * s, 16 * s, 0, 7); x.fill(); });
  x.restore();
}
function flower(x, cx, cy, s, c) {
  x.save(); x.strokeStyle = '#4f9a52'; x.lineWidth = 10 * s; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx, cy + 90 * s); x.stroke();
  x.fillStyle = c; for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; x.beginPath(); x.arc(cx + Math.cos(a) * 22 * s, cy + Math.sin(a) * 22 * s, 18 * s, 0, 7); x.fill(); }
  x.fillStyle = '#ffd34d'; x.beginPath(); x.arc(cx, cy, 15 * s, 0, 7); x.fill(); x.restore();
}
function cat(x, cx, cy, s, sleeping) {
  x.save(); x.translate(cx, cy); x.scale(s, s); x.fillStyle = '#ff9f43'; x.strokeStyle = INK; x.lineWidth = 9;
  // tail
  x.beginPath(); x.moveTo(110, 40); x.bezierCurveTo(230, 20, 230, -120, 160, -130); x.lineWidth = 34; x.strokeStyle = '#ff9f43'; x.stroke(); x.lineWidth = 9; x.strokeStyle = INK;
  // body
  x.beginPath(); x.ellipse(40, 40, 140, 90, 0, 0, 7); x.fill(); x.stroke();
  // head
  x.beginPath(); x.moveTo(-170, -20); x.lineTo(-150, -150); x.lineTo(-95, -95); x.lineTo(-45, -150); x.lineTo(-25, -20); x.closePath(); x.fill();
  x.beginPath(); x.arc(-97, -30, 82, 0, 7); x.fill(); x.stroke();
  x.fillStyle = '#ffd7b0'; x.beginPath(); x.ellipse(-97, -5, 40, 26, 0, 0, 7); x.fill();
  x.fillStyle = INK;
  if (sleeping) { x.beginPath(); x.arc(-125, -40, 14, 0, Math.PI); x.stroke(); x.beginPath(); x.arc(-70, -40, 14, 0, Math.PI); x.stroke(); }
  else { x.beginPath(); x.arc(-125, -42, 12, 0, 7); x.arc(-70, -42, 12, 0, 7); x.fill(); }
  x.beginPath(); x.moveTo(-104, -14); x.lineTo(-90, -14); x.lineTo(-97, -4); x.fill();
  x.lineWidth = 5; [[-150, -8, -200, -20], [-150, 2, -200, 6], [-44, -8, 6, -20], [-44, 2, 6, 6]].forEach(([a, b, c, d]) => { x.beginPath(); x.moveTo(a, b); x.lineTo(c, d); x.stroke(); });
  // stripes
  x.strokeStyle = '#e07b1f'; x.lineWidth = 14; x.lineCap = 'round'; [0, 50, 100].forEach(d => { x.beginPath(); x.moveTo(d, -40); x.lineTo(d + 15, 0); x.stroke(); });
  x.restore();
}
function girl(x, cx, by, s) {
  x.save(); x.translate(cx, by); x.scale(s, s); x.lineWidth = 9; x.strokeStyle = INK;
  x.fillStyle = '#7b4fa0'; x.beginPath(); x.moveTo(-110, 0); x.lineTo(-60, -260); x.lineTo(60, -260); x.lineTo(110, 0); x.closePath(); x.fill(); x.stroke();
  x.fillStyle = '#f2b98a'; x.fillRect(-60, 0, 30, 70); x.fillRect(30, 0, 30, 70);
  x.fillStyle = '#4a2c2a'; x.beginPath(); x.arc(0, -330, 95, 0, 7); x.fill();
  x.fillStyle = '#f2b98a'; x.beginPath(); x.arc(0, -320, 78, 0, 7); x.fill(); x.stroke();
  x.fillStyle = '#4a2c2a'; x.beginPath(); x.arc(0, -365, 82, Math.PI, 0); x.fill();
  x.fillStyle = INK; x.beginPath(); x.arc(-28, -320, 9, 0, 7); x.arc(28, -320, 9, 0, 7); x.fill();
  x.beginPath(); x.arc(0, -300, 26, .15 * Math.PI, .85 * Math.PI); x.stroke();
  x.fillStyle = '#ff7fa0'; x.beginPath(); x.arc(-50, -295, 13, 0, 7); x.arc(50, -295, 13, 0, 7); x.fill();
  x.restore();
}
function milk(x, cx, by, s) { x.save(); x.fillStyle = '#9ed2ff'; x.strokeStyle = INK; x.lineWidth = 8; x.beginPath(); x.ellipse(cx, by, 90 * s, 28 * s, 0, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#fff'; x.beginPath(); x.ellipse(cx, by - 4 * s, 64 * s, 15 * s, 0, 0, 7); x.fill(); x.restore(); }
function moon(x, cx, cy, r) { x.save(); x.fillStyle = '#ffe680'; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill(); x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.arc(cx + r * .45, cy - r * .2, r * .85, 0, 7); x.fill(); x.restore(); }

// ---- text ----
// lines: array of word arrays (logical order). Draws RTL from right edge xr; returns word rects.
function textBlock(x, lines, xr, y0, lh, size, rects, tag, maxW = HALF - 520) {
  x.font = `700 ${size}px "Baloo Bhaijaan 2"`; const wid = Math.max(...lines.map(ws => x.measureText(ws.join(' ')).width)); if (wid > maxW) { size = Math.floor(size * maxW / wid); lh = lh * 0.95; }
  x.font = `700 ${size}px "Baloo Bhaijaan 2"`; x.fillStyle = INK; x.direction = 'rtl'; x.textAlign = 'right'; x.textBaseline = 'alphabetic';
  lines.forEach((ws, li) => {
    const y = y0 + li * lh; const line = ws.join(' '); x.fillText(line, xr, y);
    let pre = '';
    ws.forEach((w, wi) => {
      const a = x.measureText(pre).width, b = x.measureText(pre + w).width;
      if (rects) rects.push({ tag, line: li, idx: wi, word: w, x0: xr - b, x1: xr - a, y0: y - size * 0.95, y1: y + size * 0.35 });
      pre += w + ' ';
    });
  });
}

export function drawFront(c) {
  const x = c.getContext('2d'); x.fillStyle = '#ffb347'; x.fillRect(0, 0, W, H);
  for (const half of [0, HALF]) {
    x.fillStyle = '#ffd27a'; x.beginPath(); x.arc(half + 832, 1250, 620, 0, 7); x.fill();
    cat(x, half + 900, 1500, 1.8, false); sun(x, half + 1300, 420, 140);
    x.font = '700 210px "Baloo Bhaijaan 2"'; x.fillStyle = INK; x.textAlign = 'center'; x.direction = 'rtl'; x.fillText('سَلْمَى وَالْقِطَّةُ', half + 832, 760);
  }
  return c;
}

// Spread A (before the page turn): right page = title page, left page = garden picture
export function drawSpreadA(c) {
  const x = c.getContext('2d'); paper(x);
  // right page (title)
  x.fillStyle = '#fff1d6'; x.beginPath(); x.roundRect(HALF + 170, 170, HALF - 340, H - 420, 80); x.fill();
  x.font = '700 200px "Baloo Bhaijaan 2"'; x.fillStyle = INK; x.textAlign = 'center'; x.direction = 'rtl'; x.fillText('سَلْمَى وَالْقِطَّةُ', HALF + 832, 520);
  x.font = '500 90px "Baloo Bhaijaan 2"'; x.fillStyle = '#8a5a86'; x.fillText('قِصَّةٌ قَصِيرَةٌ لِلصِّغَارِ', HALF + 832, 680);
  girl(x, HALF + 620, 1700, 1.9); cat(x, HALF + 1130, 1600, 1.3, false);
  pageNum(x, '١', HALF + 832);
  // left page (picture)
  x.fillStyle = '#dff3ff'; x.fillRect(160, 160, HALF - 320, 1250); x.fillStyle = '#bfe6a8'; x.fillRect(160, 1180, HALF - 320, 230);
  sun(x, 1250, 430, 130); tree(x, 520, 1320, 1.6); [[900, 1180, '#ff7fa0'], [1050, 1220, '#b28cff'], [1200, 1170, '#ff9f43'], [1350, 1215, '#ff7fa0']].forEach(f => flower(x, f[0], f[1], 1.2, f[2]));
  x.font = '700 120px "Baloo Bhaijaan 2"'; x.fillStyle = INK; x.textAlign = 'center'; x.direction = 'rtl'; x.fillText('فِي الْحَدِيقَةِ', 832, 1680);
  pageNum(x, '٢', 832);
  return c;
}

// Spread B (after the turn): right page = story text (target word), left page = picture + text.
// The coach has lifted tashkeel from mastered words (~30% of marks kept); the target word keeps full marks.
export const TARGET = { tag: 'R', line: 1, idx: 1 };
export function drawSpreadB(c) {
  const x = c.getContext('2d'); paper(x); const rects = [];
  // right page
  x.fillStyle = '#e9f7ff'; x.beginPath(); x.roundRect(HALF + 200, 170, HALF - 400, 640, 60); x.fill();
  sun(x, HALF + 1240, 400, 105); tree(x, HALF + 520, 790, .95); cat(x, HALF + 980, 700, .95, false);
  textBlock(x, [
    ['ذهبت', 'سلمى', 'إلى', 'الحديقة.'],
    ['رأت', 'قِطَّةً', 'صغيرةً.'],
    ['قالت:', 'مَرْحَبًا', 'يا', 'قطةُ!'],
  ], W - 230, 1080, 270, 150, rects, 'R');
  pageNum(x, '٣', HALF + 832);
  // left page
  x.fillStyle = '#efe6ff'; x.beginPath(); x.roundRect(200, 170, HALF - 400, 640, 60); x.fill();
  moon(x, 1260, 360, 90); cat(x, 700, 690, 1.0, true); milk(x, 1120, 760, 1.2);
  textBlock(x, [
    ['شربت', 'القطة', 'الحليبَ،'],
    ['ثُمَّ', 'نامت', 'تحت', 'الشَّجَرَةِ.'],
  ], HALF - 230, 1080, 270, 150, rects, 'L');
  pageNum(x, '٤', 832);
  return rects;
}

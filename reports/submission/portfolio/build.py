import math
s=open('portfolio.html',encoding='utf-8').read()
qr=open('qr.svg').read().replace('<svg ','<svg style="width:100%;height:100%;display:block" ')
s=s.replace('%%QR%%',qr)
for n in range(2,15):
    s=s.replace(f'%%FT{n}%%',f'<div class="ft"><div class="br"><b>مَدَد</b>مدرّب قراءة عربي ذكي</div><span class="latin">ADC26 · Dyslexia &amp; AI</span><span class="pg">{n:02d}</span></div>')
toc=[('01','الملخّص','03'),('02','المشكلة: لماذا يحتاج الطفل العربي إلى مَدَد','04'),('03','الحل: حلقة القراءة اليومية','05'),('04','مكوّنات الذكاء الاصطناعي','06'),('05','داخل النظام: الاستماع والخاتم','07'),('06','البيانات والأخلاقيات والتراخيص','09'),('07','منهجية القياس','10'),('08','النتائج المقيسة','11'),('09','الحدود والخطوات القادمة','14'),('10','المراجع وإعلان الأدوات','15')]
s=s.replace('%%TOC%%',''.join(f'<div style="display:flex;align-items:center;gap:4mm;padding:3.1mm 0;border-bottom:1px solid var(--line)"><span class="num" style="font-size:16pt;font-weight:200;color:var(--indigo);width:11mm">{a}</span><span style="font-size:10.8pt;font-weight:600;flex:1">{b}</span><span class="num muted" style="font-size:9pt">{c}</span></div>' for a,b,c in toc))
# gauge
def gauge(v,mx,w=34,col='#1FC794'):
    r=w/2-3; c=w/2; a1=math.pi+math.pi*v/mx
    p=lambda a:(c+r*math.cos(a),c+r*math.sin(a))
    x0,y0=p(math.pi); x1,y1=p(2*math.pi); xv,yv=p(a1)
    return f'<svg viewBox="0 0 {w} {w/2+4}" style="width:30mm;flex:none"><path d="M{x0} {y0} A{r} {r} 0 0 1 {x1} {y1}" fill="none" stroke="#E9EBF6" stroke-width="3.4" stroke-linecap="round"/><path d="M{x0} {y0} A{r} {r} 0 0 1 {xv} {yv}" fill="none" stroke="{col}" stroke-width="3.4" stroke-linecap="round"/><line x1="{c}" y1="{c}" x2="{xv}" y2="{yv}" stroke="#0F1330" stroke-width=".9" stroke-linecap="round"/><circle cx="{c}" cy="{c}" r="2" fill="#0F1330"/></svg>'
s=s.replace('%%GAUGE%%',gauge(1.5,5))
gaps=[('01','الحركات تحمل المعنى','في العربية تُغيّر الفتحة والكسرة والضمة والسكون والشدّة معنى الكلمة (دَرَسَ / دَرَّسَ / دُرِسَ). الطفل ذو صعوبات القراءة يتعثّر فيها أكثر من غيرها.','#4C5BFF'),
('02','التشكيل يختفي فجأة','تُكتب كتب الصفوف الأولى مشكولة بالكامل، ثم يُحذف التشكيل خلال سنة أو سنتين. ينتقل الطفل من نص مشكول إلى نص بلا تشكيل دون تدرّج يناسب مستواه.','#8B6CFF'),
('03','لا أحد يسمعه كل يوم','التدريب على القراءة الجهرية يحتاج إلى مستمع يصحّح في اللحظة نفسها. المعلّم لا يستطيع الاستماع لكل طفل يوميًا، والأهل غالبًا لا يعرفون موضع الخطأ.','#3CD5FF'),
('04','اللهجة ليست خطأ','أدوات التعرّف على الكلام تعدّ النطق اللهجي خطأً، فتُكثر الإنذارات الخاطئة وتُحبط الطفل وتُضلّل المختص.','#1FC794'),
('05','المختص يبدأ من صفحة بيضاء','بعد كل تقييم يكتب المختص الخطة من الصفر، دون قياس يومي دقيق لما يتقنه الطفل وما لا يتقنه.','#FF7657')]
s=s.replace('%%GAPS%%',''.join(f'<div style="display:grid;grid-template-columns:16mm 52mm 1fr;gap:4mm;align-items:start;padding:4.2mm 0;border-bottom:1px solid var(--line)"><span class="num" style="font-size:24pt;font-weight:200;color:{c};line-height:1">{n}</span><span style="font-size:12.5pt;font-weight:700;line-height:1.4">{t}</span><span style="font-size:9.4pt;line-height:1.8;color:var(--t2)">{d}</span></div>' for n,t,d,c in gaps))
loop=[('1','يشير ويقرأ','الخاتم على إصبع القراءة، والكاميرا ترى الكلمة'),('2','يُقارن كل صوت','نطق الطفل مقابل الأصوات المتوقعة من الصفحة'),('3','يُسمّي الخطأ','حركة، سكون، شدّة، مدّ، أو حرف متشابه'),('4','يتكيّف ويخطّط','سلّم التشكيل، ومسودة خطة للمختص')]
s=s.replace('%%LOOP%%',''.join(f'<div style="text-align:center;position:relative"><div style="width:14mm;height:14mm;border-radius:50%;margin:0 auto;display:grid;place-items:center;font-family:var(--disp);font-weight:600;font-size:12pt;{"background:var(--ink);color:#fff;box-shadow:0 0 0 4px var(--isoft)" if i==0 else "background:#fff;color:var(--indigo);border:1.5px solid var(--indigo)"}">{n}</div><div style="font-size:11pt;font-weight:700;margin-top:2.5mm">{t}</div><div style="font-size:8.6pt;color:var(--muted);line-height:1.6;margin-top:1mm">{d}</div></div>' for i,(n,t,d) in enumerate(loop)))
comp=[('01','الرؤية — خاتم الكاميرا','التعرّف الضوئي (PP-OCRv5 عبر RapidOCR) يحدّد الكلمة فوق طرف الإصبع، ثم تُطابَق مع نص الصفحة لاستخراج شكلها الصحيح المشكول. يعمل على معالج عادي دون إنترنت.','M4 7h3l2-3h6l2 3h3v13H4zM12 17a4 4 0 1 0 0-8 4 4 0 0 0 0 8z','i'),
('02','الاستماع — كشف أخطاء النطق','نموذج كلام متعدد اللغات مدرّب مسبقًا (XLS-R) مع طبقة TCN دُرّبت بدالة CTC على 68 صوتًا عربيًا، ثم محاذاة قسرية وجودة نطق (GOP) لكل صوت. قورنت أربع طرق تقييم واختيرت الأفضل بالأدلة.','M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM19 11a7 7 0 0 1-14 0M12 18v3','c'),
('03','حارس اللهجة','قائمة متغيرات لهجية مقبولة (مثل نطق القاف والجيم) لا تُحتسب أخطاء في وضع الطلاقة، مع عدم التسامح في الحركات أبدًا.','M12 3 4 6v6c0 5 3.4 8.3 8 9 4.6-.7 8-4 8-9V6z','m'),
('04','التشكيل الآلي','نموذج تشكيل (CATT) يشكّل أي نص جديد، مع حارس يمنع تغيير أي حرف. وتُرسل الكلمات التي يختلف عليها نموذجان إلى المعلّم للمراجعة.','M15 4V2M15 10V8M12 5h-2M20 5h-2M3 21l9-9','i'),
('05','التكيّف','تتبّع المعرفة البايزي (BKT) يقدّر إتقان كل مهارة. ترتفع الكلمة درجة بعد إتقانها في ثلاثة أيام، وتعود الصعبة بعد 1 ثم 3 ثم 7 ثم 14 يومًا، ولا إحالة إلا إذا أبطأ متوسط آخر قياسين.','M12 3 2 8l10 5 10-5zM2 13l10 5 10-5M2 18l10 5 10-5','m'),
]
col={'i':'background:var(--isoft);color:var(--indigo)','c':'background:var(--csoft);color:var(--coral)','m':'background:var(--msoft);color:var(--mint)'}
cards=''.join(f'<div class="card"><span class="k">{n}</span><div class="ico" style="{col[k]}"><svg viewBox="0 0 24 24"><path d="{ic}"/></svg></div><h3>{t}</h3><p>{d}</p></div>' for n,t,d,ic,k in comp)
cards+='<div class="card" style="background:var(--isoft);box-shadow:none;display:flex;flex-direction:column;justify-content:center"><div class="eb">ONE RULE</div><div style="font-size:12pt;font-weight:700;margin-top:2mm;line-height:1.5">كل مكوّن يُقاس وحده قبل أن يُوصل بالبقية</div></div>'
s=s.replace('%%COMP%%',cards)
_x=('%%STACK%%',''.join(f'<span class="chip latin">{x}</span>' for x in ['XLS-R 300M','TCN head','CATT','PaddleOCR / RapidOCR','Noto (OFL)'])+'<span class="chip c">قرار المختص لا النموذج</span>')
s=s.replace('%%LIC%%',''.join(f'<span class="chip" style="background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.18);color:#fff"><span class="latin">{a}</span> · <b class="latin">{b}</b></span>' for a,b in [('Common Voice','CC0'),('XLS-R','Apache-2.0'),('PaddleOCR / RapidOCR','Apache-2.0'),('Noto','OFL')])+'<span class="chip" style="background:rgba(255,118,87,.2);border-color:rgba(255,118,87,.5);color:#FFD2C6"><span class="latin">IqraEval · CC-BY-NC</span> — مقارنة فقط</span>')
sc=[('S1 فك حر',42.7,98.5,27.3,39.3,0),('S2 محاذاة قسرية τ=2',63.6,65.7,61.7,7.88,0),('S2 محاذاة قسرية τ=4 ✓',59.8,48.6,77.8,2.8,1),('S3 بلا محاذاة τ=4',59.8,59.0,60.6,6.38,0),('S4 شبكة الأخطاء ×1',64.3,65.3,63.3,7.04,0),('S4 شبكة الأخطاء ×2',45.6,31.5,82.8,1.17,0)]
rows=''
for n,f,r,p,fa,h in sc:
    ok=fa<=5
    rows+=f'<tr class="{"hl" if h else ""}"><td><b>{n}</b></td><td class="n">{f}%</td><td style="width:22mm"><div class="bar"><i style="width:{f/70*100}%;background:var(--indigo)"></i></div></td><td class="n">{r}%</td><td class="n">{p}%</td><td class="n" style="color:{"#0B8A63" if ok else "#C7462A"};font-weight:600">{fa}</td><td><div class="bar"><i style="width:{min(fa,10)/10*100}%;background:{"var(--mint)" if ok else "var(--coral)"}"></i></div></td></tr>'
s=s.replace('%%SCORERS%%',rows)
det=[('الشدّة المحذوفة',95),('النقاط',91),('الأصوات المتقاربة',88),('إضافة حركة على الساكن',0)]
s=s.replace('%%DETECT%%',''.join(f'<div style="display:flex;align-items:center;gap:3mm;margin:3mm 0"><span style="width:36mm;font-size:9pt">{a}</span><div class="bar" style="flex:1;height:2.6mm"><i style="width:{max(v,2)}%;background:{"var(--coral)" if v<10 else "var(--indigo)"}"></i></div><b class="num" style="width:10mm;text-align:left;font-size:9.5pt">{v}%</b></div>' for a,v in det))
# scatter (LTR svg)
W,H=300,150; pl,pb,pt,pr=26,20,10,10
X=lambda fa:pl+min(fa,10)/10*(W-pl-pr); Y=lambda f:pt+(1-(f-40)/30)*(H-pt-pb)
g=f'<line x1="{X(5)}" x2="{X(5)}" y1="{pt}" y2="{H-pb}" stroke="#FF7657" stroke-dasharray="3 3"/><text x="{X(5)+3}" y="{pt+8}" font-size="8" fill="#C7462A" font-family="Readex Pro">5</text>'
for v in [40,50,60,70]: g+=f'<line x1="{pl}" x2="{W-pr}" y1="{Y(v)}" y2="{Y(v)}" stroke="#ECEEF6"/><text x="{pl-4}" y="{Y(v)+3}" text-anchor="end" font-size="7.5" fill="#9AA0C0" font-family="Readex Pro">{v}</text>'
for v in [0,5,10]: g+=f'<text x="{X(v)}" y="{H-6}" text-anchor="middle" font-size="7.5" fill="#9AA0C0" font-family="Readex Pro">{v}{"+" if v==10 else ""}</text>'
labs={'S1 فك حر':'S1','S2 محاذاة قسرية τ=2':'S2 τ2','S2 محاذاة قسرية τ=4 ✓':'S2 τ4','S3 بلا محاذاة τ=4':'S3','S4 شبكة الأخطاء ×1':'S4×1','S4 شبكة الأخطاء ×2':'S4×2'}
for n,f,r,p,fa,h in sc:
    x,y=X(fa),Y(f); c='#FF7657' if h else ('#4C5BFF' if fa<=5 else '#B9BED9')
    g+=f'<circle cx="{x}" cy="{y}" r="{6 if h else 4.2}" fill="{c}" stroke="#fff" stroke-width="1.5"/><text x="{x}" y="{y-8}" text-anchor="middle" font-size="7.5" fill="#3D4366" font-family="Readex Pro">{labs[n]}</text>'
s=s.replace('%%SCATTER%%',f'<svg viewBox="0 0 {W} {H}" style="width:100%;direction:ltr;margin-top:2mm">{g}</svg>')
ring=[('1: تشكيل كامل',28,36,1.59),('2: المواضع الصعبة',78,6,1.51),('3: الشدّة فقط',74,16,1.6),('4: بلا تشكيل',78,18,1.53)]
s=s.replace('%%RING%%',''.join(f'<tr><td><b>{a}</b></td><td class="n" style="color:{"#C7462A" if b<50 else "#0B8A63"};font-weight:600">{b}%</td><td style="width:34mm"><div class="bar"><i style="width:{b}%;background:{"var(--coral)" if b<50 else "var(--mint)"}"></i></div></td><td class="n">{c}%</td><td class="n">{d} ث</td></tr>' for a,b,c,d in ring))
ad=[('قياس واحد (الأصلية)',91.4,70,0),('قياسان متتاليان',88.0,49,0),('متوسط آخر قياسين ✓',93.3,76,1)]
s=s.replace('%%ADAPT%%','<table style="margin-top:2mm"><thead><tr><th>القاعدة</th><th>القرارات الصحيحة</th><th>ليان</th></tr></thead><tbody>'+''.join(f'<tr class="{"hl" if h else ""}"><td><b>{a}</b></td><td><div style="display:flex;align-items:center;gap:2mm"><div class="bar" style="flex:1"><i style="width:{(b-80)/15*100}%;background:var(--indigo)"></i></div><span class="num" style="font-size:9pt">{b}%</span></div></td><td class="n">{c}%</td></tr>' for a,b,c,h in ad)+'</tbody></table>')
crit=[('01','ألا تتجاوز الإنذارات الخاطئة 5 لكل 100 كلمة','على أصوات أطفال حقيقية، لا على البالغين.'),('02','أن يبقى الطفل في الحلقة عشرة أيام','الاستمرار مؤشر فائدة لا يظهر في أي جدول دقة.'),('03','أن يعتمد المختص جزءًا من المسودة','ما يبقيه المختص هو المقياس الحقيقي لفائدة المسودة.')]
s=s.replace('%%CRIT%%',''.join(f'<div><span class="num" style="font-size:18pt;font-weight:200;color:var(--indigo)">{a}</span><div style="font-size:10pt;font-weight:700;margin-top:1mm;line-height:1.5">{b}</div><div class="muted" style="font-size:8.5pt;margin-top:1mm;line-height:1.6">{c}</div></div>' for a,b,c in crit))
refs=['IqraEval: Interspeech 2025/2026 shared task on Arabic mispronunciation detection (QuranMB, Iqra_Extra).','Babu et al., XLS-R: Self-supervised Cross-lingual Speech Representation Learning at Scale, 2021.','Mozilla Common Voice, Arabic, version 19 (CC0).','CATT: Character-based Arabic Tashkeel Transformer (Abjad AI).','PaddleOCR PP-OCRv5 / RapidOCR (Apache-2.0).','Sedmidubsky et al., ETDD70: Eye-Tracking Dataset for Classification of Dyslexia Using AI-Based Methods, 2024.','Rello et al., Predicting risk of dyslexia with an online gamified test, PLOS ONE, 2020.','Corbett &amp; Anderson, Knowledge tracing (BKT), 1994; Leitner / spaced repetition intervals.']
s=s.replace('%%REFS%%',''.join(f'<div style="display:flex;gap:4mm;align-items:baseline;padding:2.3mm 0;border-bottom:1px solid var(--line)"><span class="num" style="color:var(--coral);font-size:9pt;font-weight:600;width:5mm">{i+1}</span><span class="latin" style="font-size:8.8pt;color:var(--t2);flex:1;text-align:left">{r}</span></div>' for i,r in enumerate(refs)))
five=[('99.83%','تطابق محوّل النص إلى أصوات','var(--text)'),('13.1%','معدل خطأ الأصوات بعد التوسيع','var(--coral)'),('1.5','إنذار خاطئ لكل 100 كلمة','var(--text)'),('93.3%','دقة قرار المحرّك التكيّفي','var(--indigo)'),('78%','دقة تنبيهات الطريقة المختارة','var(--mint)')]
s=s.replace('%%FIVE%%',''.join(f'<div class="card" style="padding:4mm"><div class="num" style="font-size:19pt;font-weight:400;color:{c}">{a}</div><div class="muted" style="font-size:8pt;line-height:1.5;margin-top:1mm">{b}</div></div>' for a,b,c in five))
assert '%%' not in s, s[s.index('%%')-50:s.index('%%')+50]
open('portfolio_built.html','w',encoding='utf-8').write(s)

import base64,json,sys
r=lambda p:open(p,encoding='utf-8').read()
b64=lambda p:'data:image/webp;base64,'+base64.b64encode(open(p,'rb').read()).decode()
img={'ringA':b64('assets/ring_a.webp'),'ringB':b64('assets/ring_b.webp'),'ringSide':b64('assets/ring_side.webp'),'xray':b64('assets/xray_hand.webp'),'xrayClose':b64('assets/xray_close.webp')}
html=f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>مَدَد · منصة القراءة</title>
<style>{r('src/fonts.css')}</style>
<style>{r('src/styles.css')}</style></head>
<body><div id="app"></div>
<script>window.__IMG={json.dumps(img)};</script>
<script>{r('src/app.js')}</script>
</body></html>'''
open('Madad_Platform.html','w',encoding='utf-8').write(html)
print(len(html)//1024,'KB')

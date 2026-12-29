#!/usr/bin/env python3
"""Turn the web app (source/fit-tracker.html) into the Android web layer (www/index.html).
Usage: python3 tools/adapt.py [path/to/fit-tracker.html]"""
import sys,os
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=sys.argv[1] if len(sys.argv)>1 else os.path.join(root,'source','fit-tracker.html')
s=open(src,encoding='utf-8').read()
def rep(o,n):
    global s
    assert s.count(o)==1,('pattern not found exactly once',o[:80],s.count(o))
    s=s.replace(o,n)
# fonts and libraries are bundled for offline use
for l in ['<link rel="preconnect" href="https://fonts.googleapis.com">\n','<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n','<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap">']:
    rep(l,'')
rep('<style>\n','<style>\n@font-face{font-family:"Inter";font-style:normal;font-weight:100 900;font-display:swap;src:url(inter-latin-wght-normal.woff2) format("woff2-variations"),url(inter-latin-wght-normal.woff2) format("woff2")}\n')
rep('<script src="https://cdn.jsdelivr.net/npm/body-muscles@1.0.0/dist/umd/body-muscles.umd.min.js"></script>','<script src="body-muscles.umd.min.js"></script>\n<script src="native.js"></script>')
rep("const save=()=>{try{localStorage.setItem('fit1',JSON.stringify(S))}catch(e){}};","const save=()=>{try{localStorage.setItem('fit1',JSON.stringify(S))}catch(e){}if(window.Native)Native.onSave(S)};")
rep("setInterval(()=>{const n=new Date(),hm=","setInterval(()=>{if(window.Native&&Native.isNative)return;const n=new Date(),hm=")
rep("const perm=('Notification' in window)?Notification.permission:'unsupported';","const nat=window.Native&&Native.isNative,perm=nat?'managed by Android':('Notification' in window)?Notification.permission:'unsupported';")
rep("Reminders fire only while this page is open (a browser limit). They always appear as a banner here too.","${nat?'Reminders are scheduled by Android and fire in the background (enable them under Phone and data).':'Reminders fire only while this page is open (a browser limit).'}")
rep("$('#perm').onclick=async()=>{try{await Notification.requestPermission()}catch(e){}render()};","$('#perm').onclick=async()=>{if(window.Native&&Native.isNative){await Native.requestNotif();await Native.schedule(S.rem,true)}else{try{await Notification.requestPermission()}catch(e){}}render()};")
rep("const dateBar=()=>`<div class='card'><label>Date<input type='date' id='dt' value='${date}'></label></div>`;","const dateBar=()=>`<div class='card'><label>Date<input type='date' id='dt' value='${date}'></label>${tab==='today'&&window.Native&&Native.isNative?`<button class='g' id='hsync' style='margin-top:8px'>Sync from Health Connect</button>`:''}</div>`;")
rep("const bindDate=()=>{const e=$('#dt');if(e)e.onchange=ev=>{date=ev.target.value||today();render()}};","const bindDate=()=>{const e=$('#dt');if(e)e.onchange=ev=>{date=ev.target.value||today();render()};const h=$('#hsync');if(h)h.onclick=()=>healthSync(true)};")
native=r"""async function healthSync(manual){const N=window.Native;if(!N||!N.isNative)return;
try{if(!(await N.healthAvailable())){if(manual)fire('Health Connect is not available on this phone');return}
let ok=await N.healthGranted();if(!ok.length){if(!manual)return;ok=await N.healthConnect()}
if(!ok.length){fire('Health Connect access was not granted');return}
let n=0;for(const d of [addD(today(),-1),today()]){const r=await N.healthDay(d),D=S.days[d]=S.days[d]||{};
const set=(k,v,ow)=>{if(v!==null&&v!==undefined&&v>0&&(ow||D[k]===undefined||D[k]==='')){D[k]=String(Math.round(v*10)/10);n++}};
set('steps',r.steps,1);set('km',r.km,1);if(actMode()){set('act',r.activeKcal,1);syncBurn(d)}else set('burn',r.burn,1);set('sleep',r.sleep,0);set('wAm',r.wAm,0);set('wPm',r.wPm,0);set('kcal',r.kcalIn,0);set('p',r.protein,0);set('water',r.waterMl,0);if(actMode())syncBurn(d)}
save();render();if(manual)fire('Health Connect synced: '+n+' values')}catch(e){if(manual)fire('Health sync failed: '+(e.message||e))}}
function nativeCard(){const nat=window.Native&&Native.isNative;
return `<div class='card'><h2>Phone integration</h2>${nat?`<div class='row'><button class='b' id='nn'>Enable reminders</button><button class='g' id='nx'>Exact alarms</button></div><div class='row' style='margin-top:8px'><button class='b' id='hc'>Connect Health Connect</button><button class='g' id='hs'>Sync now</button></div><p class='mu' id='nst'>Checking status...</p><p class='mu'>If reminders arrive late or not at all, set this app's battery usage to Unrestricted in Android settings (some phones, including Ulefone, stop background apps aggressively).</p>`:`<p class='mu'>Install the Android app for background reminders and Health Connect sync.</p>`}</div>`}
function bindNative(){const N=window.Native;if(!(N&&N.isNative))return;
const st=async()=>{const a=await N.notifGranted(),b=await N.exactStatus(),c=await N.healthAvailable(),d=await N.healthGranted(),e=$('#nst');if(e)e.textContent='Notifications: '+(a?'on':'off')+' · Exact alarms: '+b+' · Health Connect: '+(!c?'not available':d.length?'connected ('+d.length+' data types)':'not connected')};
$('#nn').onclick=async()=>{await N.requestNotif();await N.schedule(S.rem,true);st()};$('#nx').onclick=async()=>{await N.openExactSettings();st()};
$('#hc').onclick=async()=>{await healthSync(true);st()};$('#hs').onclick=()=>healthSync(true);st()}
"""
rep("function settingsTop(){",native+"function settingsTop(){")
rep('return settingsTop()+backupCard()+','return settingsTop()+nativeCard()+backupCard()+')
rep("function bindRem(){bindSettings();bindBackup();","function bindRem(){bindSettings();bindBackup();bindNative();")
rep("if(b)b.innerHTML=ic(isDark()?'sun':'moon')}","if(b)b.innerHTML=ic(isDark()?'sun':'moon');if(window.Native&&Native.setBars)Native.setBars(isDark())}")
rep("applyTheme();\nrender();\n</script>","applyTheme();\nrender();\nif(window.Native&&Native.isNative){Native.onSave(S);healthSync(false);if(!S.askedNotif){S.askedNotif=1;save();Native.requestNotif().then(()=>Native.schedule(S.rem,true))}}\n</script>")
out=os.path.join(root,'www','index.html')
open(out,'w',encoding='utf-8').write(s)
print('wrote',out,len(s),'bytes')

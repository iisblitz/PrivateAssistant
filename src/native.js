import {Capacitor, SystemBars, SystemBarsStyle} from '@capacitor/core';
import {LocalNotifications} from '@capacitor/local-notifications';
import {Share} from '@capacitor/share';
import {Health} from '@capgo/capacitor-health';

const isNative = Capacitor.isNativePlatform();
const READ = ['steps','distance','calories','totalCalories','weight','sleep','dietaryEnergyConsumed','dietaryProtein','dietaryWater'];
let sig = '', timer = null;

async function notifGranted(){ try{ return (await LocalNotifications.checkPermissions()).display === 'granted' }catch(e){ return false } }
async function requestNotif(){ try{ return (await LocalNotifications.requestPermissions()).display === 'granted' }catch(e){ return false } }
async function exactStatus(){ try{ return (await LocalNotifications.checkExactNotificationSetting()).exact_alarm }catch(e){ return 'unknown' } }
async function openExactSettings(){ try{ return (await LocalNotifications.changeExactNotificationSetting()).exact_alarm }catch(e){ return 'unknown' } }

async function schedule(rem, force){
  if(!isNative) return;
  const s = JSON.stringify(rem.map(r => [r.t, r.l, r.d, r.on]));
  if(!force && s === sig) return;
  if(!(await notifGranted())) return;
  sig = s;
  try{ await LocalNotifications.createChannel({id:'reminders', name:'Reminders', importance:4, visibility:1}) }catch(e){}
  const pend = await LocalNotifications.getPending();
  if(pend.notifications.length) await LocalNotifications.cancel({notifications: pend.notifications});
  const list = []; let id = 1;
  rem.filter(r => r.on && /^\d\d:\d\d$/.test(r.t)).forEach(r => {
    const [hour, minute] = r.t.split(':').map(Number);
    const on = {hour, minute}; if(r.d >= 0) on.weekday = r.d + 1; // 1 = Sunday
    list.push({id:id++, title:'Daily Tracker', body:r.l, channelId:'reminders', schedule:{on, allowWhileIdle:true}});
  });
  if(list.length) await LocalNotifications.schedule({notifications: list});
}
function onSave(S){ if(!isNative) return; clearTimeout(timer); timer = setTimeout(() => schedule(S.rem).catch(()=>{}), 1200); }

async function healthAvailable(){ try{ return (await Health.isAvailable()).available }catch(e){ return false } }
async function healthGranted(){ try{ return (await Health.checkAuthorization({read: READ})).readAuthorized }catch(e){ return [] } }
async function healthConnect(){ try{ return (await Health.requestAuthorization({read: READ})).readAuthorized }catch(e){ return [] } }

async function healthDay(d){
  const day0 = new Date(d + 'T00:00:00'), day1 = new Date(d + 'T23:59:59.999');
  const S = day0.toISOString(), E = day1.toISOString();
  const agg = async t => { try{ const r = await Health.queryAggregated({dataType:t, startDate:S, endDate:E, bucket:'day', aggregation:'sum'}); return r.samples.reduce((a,x) => a + (x.value || 0), 0) }catch(e){ return null } };
  const read = async (t, s, e) => { try{ return (await Health.readSamples({dataType:t, startDate:s, endDate:e, limit:500, ascending:true})).samples }catch(e2){ return [] } };
  const out = {};
  out.steps = await agg('steps');
  const dist = await agg('distance'); out.km = dist ? dist / 1000 : null;
  out.burn = await agg('totalCalories');
  out.activeKcal = await agg('calories');
  out.kcalIn = await agg('dietaryEnergyConsumed');
  out.protein = await agg('dietaryProtein');
  const w = await agg('dietaryWater'); out.waterMl = w ? w * 1000 : null;
  // weight: first reading before noon = morning, last reading after 16:00 = evening
  const ws = await read('weight', S, E);
  const am = ws.find(x => new Date(x.startDate).getHours() < 12), pm = [...ws].reverse().find(x => new Date(x.startDate).getHours() >= 16);
  out.wAm = am ? am.value : null; out.wPm = pm ? pm.value : null;
  // sleep: sessions ending during this day, looking back to 18:00 the evening before
  const sStart = new Date(day0.getTime() - 6 * 3600e3), sEnd = new Date(day0.getTime() + 18 * 3600e3);
  const ss = (await read('sleep', sStart.toISOString(), sEnd.toISOString())).filter(x => { const e = new Date(x.endDate); return e >= day0 && e <= sEnd });
  let mins = 0;
  ss.forEach(x => { if(x.stages && x.stages.length) x.stages.forEach(g => { if(!['awake','inBed'].includes(g.stage)) mins += g.durationMinutes || 0 }); else mins += x.value || 0 });
  out.sleep = mins ? mins / 60 : null;
  return out;
}

async function share(title, text){
  if(isNative){ try{ await Share.share({title, text, dialogTitle: title }); return true }catch(e){ return false } }
  return false;
}

async function setBars(dark){ if(!isNative) return; try{ await SystemBars.setStyle({style: dark ? SystemBarsStyle.Dark : SystemBarsStyle.Light}) }catch(e){} }

window.Native = {setBars, isNative, notifGranted, requestNotif, exactStatus, openExactSettings, schedule, onSave, healthAvailable, healthGranted, healthConnect, healthDay, share};

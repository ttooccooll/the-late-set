// A fake clock for the page: time only moves when __adv(ms) is called, the audio element plays against that clock,
// and Math.random is seeded. The game then runs the same way every time and as fast as the machine can step it.
(()=>{
  let now=0,seed=__SEED__;
  Math.random=()=>{seed=(seed*16807)%2147483647;return (seed-1)/2147483646};
  performance.now=()=>now;Date.now=()=>1765000000000+now;
  let raf=[];window.requestAnimationFrame=cb=>{raf.push(cb);return raf.length};window.cancelAnimationFrame=()=>{};
  let timers=[],tid=1;
  window.setTimeout=(fn,ms)=>{timers.push({id:tid,t:now+(+ms||0),fn});return tid++};
  window.clearTimeout=id=>{timers=timers.filter(x=>x.id!==id)};
  window.setInterval=(fn,ms)=>{const id=tid++;timers.push({id,t:now+ms,fn,every:ms});return id};window.clearInterval=window.clearTimeout;
  const DUR=__DUR__,els=new Set(),S=new WeakMap();
  const g=el=>{if(!S.has(el)){S.set(el,{src:'',pos:0,playing:false,t0:0,ended:false});els.add(el)}return S.get(el)};
  const name=s=>((s.src.split('/').pop()||'').split('?')[0].replace(/^(\d\d)\.[0-9a-f]{8}\.mp3$/,'$1.mp3')),dur=s=>DUR[name(s)]||1e9;
  const P=HTMLMediaElement.prototype;window.__alog=[];
  Object.defineProperty(P,'src',{configurable:true,get(){return g(this).src},set(v){const s=g(this);if(s.playing){s.playing=false;__alog.push({ev:'stop',t:now})}s.src=String(v);s.pos=0;s.ended=false}});
  P.play=function(){const s=g(this);if(!s.playing){if(s.ended){s.pos=0;s.ended=false}s.playing=true;s.t0=now-s.pos*1000;__alog.push({ev:'play',f:name(s),t:now,pos:s.pos});this.dispatchEvent(new Event('play'))}return Promise.resolve()};
  P.pause=function(){const s=g(this);if(s.playing){s.pos=(now-s.t0)/1000;s.playing=false;__alog.push({ev:'stop',t:now});this.dispatchEvent(new Event('pause'))}};
  P.load=function(){};
  Object.defineProperty(P,'paused',{configurable:true,get(){return !g(this).playing}});
  Object.defineProperty(P,'ended',{configurable:true,get(){return g(this).ended}});
  Object.defineProperty(P,'duration',{configurable:true,get(){return DUR[name(g(this))]||NaN}});
  Object.defineProperty(P,'currentTime',{configurable:true,get(){const s=g(this);return s.playing?Math.min(dur(s),(now-s.t0)/1000):s.pos},set(v){const s=g(this);s.pos=+v;if(s.playing)s.t0=now-s.pos*1000}});
  // sound effects go to an offline context whose clock is the fake clock, so they can be rendered afterwards at the right times
  const SFXLEN=__SFXLEN__;
  if(SFXLEN){const mk=function(){const c=new OfflineAudioContext(1,44100*SFXLEN,44100);Object.defineProperty(c,'currentTime',{get:()=>now/1000});Object.defineProperty(c,'state',{get:()=>'running'});c.resume=()=>Promise.resolve();window.__oac=c;return c};window.AudioContext=mk;window.webkitAudioContext=mk}
  else{window.AudioContext=undefined;window.webkitAudioContext=undefined}
  window.__adv=ms=>{now+=ms;
    timers.filter(x=>x.t<=now).sort((a,b)=>a.t-b.t).forEach(x=>{if(x.every)x.t+=x.every;else timers=timers.filter(y=>y!==x);try{x.fn()}catch(e){console.error(e)}});
    els.forEach(el=>{const s=g(el);if(s.playing&&(now-s.t0)/1000>=dur(s)){s.pos=dur(s);s.playing=false;s.ended=true;__alog.push({ev:'stop',t:now});el.dispatchEvent(new Event('ended'))}});
    const q=raf;raf=[];q.forEach(cb=>{try{cb(now)}catch(e){console.error(e)}});return now};
  window.__now=()=>now;
})();

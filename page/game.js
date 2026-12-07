(function(){
/*A*/
/*B*/
/*DATA*/
var $=function(id){return document.getElementById(id)};
var still=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
var PK='#F878F8',PKD='#940084',CY='#3CBCFC',LG='#BCBCBC';
function two(n){return ('0'+n).slice(-2)}
function fmt(s){s=Math.max(0,Math.floor(s));return Math.floor(s/60)+':'+two(s%60)}
function ctext(s,y,c,sc){sc=sc||1;text(s,Math.round((W-s.length*8*sc)/2)+1,y,c,sc)}
var HEART=['.##.##.','#######','#######','.#####.','..###..','...#...'],NOTE=['...##.','...#.#','...#..','...#..','.###..','####..','.##...'];
function icon(m,x,y,c,cols){g.fillStyle=c;for(var j=0;j<m.length;j++)for(var i=0;i<(cols===undefined?m[j].length:cols);i++)if(m[j].charAt(i)==='#')g.fillRect(x+i,y+j,1,1)}
function meter(m,x,y,val,c){for(var j=0;j<6;j++){var w=m[0].length,n=Math.round(Math.max(0,Math.min(1,val/16.667-j))*w);icon(m,x+j*9,y,'#7C7C7C');if(n>0)icon(m,x+j*9,y,c,n)}}
function frame(x,y,w,h){R(x,y,w,h,K);R(x+2,y+2,w-4,h-4,WH);R(x+4,y+4,w-8,h-8,K);R(x+2,y+2,2,2,K);R(x+w-4,y+2,2,2,K);R(x+2,y+h-4,2,2,K);R(x+w-4,y+h-4,2,2,K)}
function bulbs(y0,af,w){w=w||W;for(var x=0;x<w;x++)R(x,y0+Math.round(4*Math.abs(Math.sin(x*Math.PI/32))),1,1,GR);
  for(x=4;x<w;x+=8){var i=x>>3,y=y0+Math.round(4*Math.abs(Math.sin(x*Math.PI/32)));if(((i+Math.floor(af/6))&1)===0)R(x-1,y+1,3,4,(i&2)?RD:WH);else R(x,y+1,1,2,GR)}}
// an audience member seen from behind; head at (px,base), coat below
function patron(px,base,nod,q,h,hc,up){var py=base+nod;hc=hc||K;
  R(px-8,base+11,16,14,q.b);R(px-7,base+10,14,1,q.b);
  if(h==='hat'){R(px-5,py,10,6,q.a);R(px-6,py+5,12,2,q.a);R(px-1,py-2,3,2,q.b);R(px-4,py+7,8,3,q.b)}
  else{R(px-2,py+8,4,3,q.a);R(px-6,py+4,1,3,q.a);R(px+5,py+4,1,3,q.a);
    if(h==='afro'){R(px-6,py-1,12,9,hc);R(px-5,py-2,10,1,hc);R(px-5,py+8,10,1,hc)}else{R(px-5,py+1,10,8,hc);R(px-4,py,8,1,hc)}
    if(h==='bun')R(px-2,py-3,4,3,hc);
    if(h==='locs'){R(px-6,py+3,2,11,hc);R(px+4,py+3,2,11,hc)}}
  if(up){R(px-10,py+5,2,4,q.a);R(px+8,py+5,2,4,q.a)}}
// the club owner: a fat cat in a green suit and a top hat, watch chain across the belly
function ownerSprite(ox,oy,f,ang,hap,walk){var op=SP.keys,ob=((ang||walk)&&(f&2))?1:0,ou=oy+ob;
  R(ox+4,oy+21,3,3,op.b);R(ox+10,oy+21,3,3,op.b);R(ox+3,oy+23,5,1,K);R(ox+9,oy+23,5,1,K);
  R(ox+1,ou+12,15,9,op.b);R(ox,ou+14,17,5,op.b);R(ox-1,ou+13,2,5,op.b);R(ox+16,ou+13,2,5,op.b);R(ox-1,ou+18,2,2,op.a);R(ox+16,ou+18,2,2,op.a);
  R(ox+8,ou+12,1,4,K);R(ox+7,ou+12,3,1,K);R(ox+3,ou+17,11,1,op.a);R(ox+12,ou+18,1,2,op.a);R(ox+8,ou+19,1,1,K);
  R(ox+4,ou+3,9,9,op.a);R(ox+3,ou+5,11,6,op.a);R(ox+5,ou+6,2,2,K);R(ox+10,ou+6,2,2,K);R(ox+5,ou+9,7,1,K);
  R(ox+4,ou-3,9,5,K);R(ox+2,ou+2,13,1,K);R(ox+4,ou,9,1,op.b);
  if(ang){R(ox+4,ou+5,3,1,K);R(ox+10,ou+5,3,1,K);R(ox+7,ou+10,3,1,K)}else if(hap){R(ox+6,ou+10,5,1,K);R(ox+5,ou+10,1,1,op.a)}
  return ou}

// ================= state =================
var playing=false,NAME='THE LATE SET',SHOP='https://directcurrent.space/checkout/the-late-set',TIP=['jasonbohio','blink.sv'].join('@'),QR='/*QR*/',
  lvl=0,RUN=null,moreSel=0,recSel=0,merchSel=1,showQR=false,note='',screen='title',mode='game',cur=-1,sel=0,stageSel=2,credPage=0,credSel=2,pm=null,f=0,titleCard=0,titleT=0,HIT=[],playTok=0,owFor=-1,vizTries=0;
var a=new Audio(),VIZ=null,G=null,CUES=[],cuesFor=-1,OW=[],notes=[],nodT=0,lastPage='',rot={};
var SAVE={best:[{},{},{}],top:[0,0,0],st:{},lv:0};
try{var sv=JSON.parse(localStorage.getItem('late-set')||localStorage.getItem('silent-nightclub'));
  if(sv&&sv.best){if(Array.isArray(sv.best))SAVE.best=[sv.best[0]||{},sv.best[1]||{},sv.best[2]||{}];else SAVE.best[0]=sv.best;
    if(sv.top)SAVE.top=[sv.top[0]|0,sv.top[1]|0,sv.top[2]|0];if(sv.st)SAVE.st=sv.st;SAVE.lv=sv.lv|0}}catch(e){}
function save(){try{localStorage.setItem('late-set',JSON.stringify(SAVE))}catch(e){}}
var VS='/*VER*/';VS=VS.length<20&&VS.charAt(0)!=='/'?'.'+VS:'';   // the audio and cue files carry the build's stamp in their names, so nothing can play an older take from a cache
function loadViz(){vizTries++;try{fetch('viz'+(vizTries<3?VS:'')+'.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){VIZ=d}).catch(function(){if(vizTries<5)setTimeout(loadViz,1200*vizTries)})}catch(e){}}
loadViz();
function pick(key,arr){rot[key]=((rot[key]===undefined?-1:rot[key])+1)%arr.length;return arr[rot[key]]}
function live(t){$('live').textContent=t}

// ================= sound effects (synthesised) =================
var AC=null;
function ac(){if(!AC){try{AC=new (window.AudioContext||window.webkitAudioContext)()}catch(e){}}return AC}
function wake(){var c=ac();if(c&&c.state!=='running'&&c.resume){try{c.resume().catch(function(){})}catch(e){}}}
function out(c,node,vol,at){var gn=c.createGain();gn.gain.value=vol;node.connect(gn);gn.connect(c.destination);return gn}
function noise(dur,vol,at,hp,grains){var c=AC;if(!c)return;var n=Math.floor(c.sampleRate*dur),b=c.createBuffer(1,n,c.sampleRate),d=b.getChannelData(0),i,k;
  if(grains){for(k=0;k<grains;k++){var p=Math.floor(Math.random()*n*.92),ln=Math.floor(c.sampleRate*.018),am=Math.pow(1-p/n,1.3)*(.5+Math.random()*.5);for(i=0;i<ln&&p+i<n;i++)d[p+i]+=(Math.random()*2-1)*am*(1-i/ln)}}
  else for(i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,2);
  var s=c.createBufferSource();s.buffer=b;var node=s;if(hp){var fl=c.createBiquadFilter();fl.type='highpass';fl.frequency.value=hp;s.connect(fl);node=fl}
  out(c,node,vol);s.start(c.currentTime+(at||0))}
function tone(f0,f1,dur,vol,at,type){var c=AC;if(!c)return;var o=c.createOscillator(),gn=c.createGain(),t0=c.currentTime+(at||0);o.type=type||'square';
  o.frequency.setValueAtTime(f0,t0);o.frequency.linearRampToValueAtTime(f1,t0+dur);gn.gain.setValueAtTime(vol,t0);gn.gain.linearRampToValueAtTime(0,t0+dur);o.connect(gn);gn.connect(c.destination);o.start(t0);o.stop(t0+dur+.02)}
function sfx(k){var c=ac();if(!c)return;if(c.state==='running')sfx1(k);else if(c.resume){var t0=performance.now();try{c.resume().then(function(){if(performance.now()-t0<300)sfx1(k)},function(){})}catch(e){}}}
function sfx1(k){try{
  if(k==='clap'){noise(.06,.4,0,900);noise(.07,.3,.03,700)}
  else if(k==='woot'){tone(480,1180,.24,.07);tone(720,1770,.24,.035,.01);tone(1180,900,.1,.05,.24)}
  else if(k==='talk'){for(var i=0;i<4;i++)tone(190+Math.random()*120,170+Math.random()*90,.06,.05,i*.085,'triangle')}
  else if(k==='crowd'){noise(2.2,.2,0,600,110);if(Math.random()<.5)tone(1500,2100,.18,.02,.5,'sine')}
  else if(k==='mm'){tone(190,170,.16,.05,0,'triangle');tone(240,215,.16,.035,.02,'triangle')}
  else if(k==='shh'){noise(.45,.14,0,3500)}
  else if(k==='door'){tone(120,70,.08,.12,0,'triangle');tone(95,60,.1,.1,.11,'triangle')}
  else if(k==='blip'){tone(880,880,.035,.04)}
  else if(k==='ok'){tone(660,660,.05,.05);tone(990,990,.07,.05,.05)}
  else if(k==='heart'){tone(990,1320,.09,.04,0,'triangle')}
  else if(k==='over'){[392,330,262,196].forEach(function(q,i){tone(q,q,.16,.07,i*.17)})}
  else if(k==='clear'){[523,659,784,1047].forEach(function(q,i){tone(q,q,.11,.06,i*.11)})}
}catch(e){}}

// ================= the game =================
var PRE={sr:['RUDY IS WINDING DOWN. SOUNDS LIKE THE END OF HIS SOLO.','RUDY NODS AT DOC. HE IS ABOUT DONE UP THERE.','RUDY IS BRINGING HIS SOLO IN FOR A LANDING.'],
  sb:['THE BAND IS COMING TO THE END OF THIS STRETCH.','THIS CHORUS IS NEARLY DONE. HANDS READY.'],
  e:['THE BAND TRADES LOOKS. LAST TIME THROUGH.','HERE COMES THE LAST CHORD.','THIS ONE IS ABOUT TO END.']};
var SAY={perfC:['RIGHT ON IT. RUDY TIPS HIS CAP AT YOUR TABLE.','FIRST HANDS IN THE ROOM. THE BAND NOTICED.','ON THE BUTTON. THE CLUB OWNER ALMOST SMILES.'],
  goodC:['YOU CLAP ALONG WITH THE ROOM.','A BEAT BEHIND THE ROOM, BUT YOU GOT THERE.'],
  perfW:['WOO! RUDY GRINS AND KEEPS PLAYING.','GOOD EARS. AMOS NODS AT YOU.','WOO! YOUR SWEETHEART IS IMPRESSED.'],
  grace:['THE MOMENT JUST WENT BY. NO HARM DONE.'],
  goodW:['A LATE WOO, BUT AN HONEST ONE.','WOO. A FEW HEADS NOD WITH YOU.'],
  oddW:['A WOO WHERE A CLAP WOULD DO. NOBODY MINDS MUCH.'],oddC:['A POLITE CLAP MID-TUNE. A LITTLE SQUARE, BUT OK.'],
  more:['YOU KEEP CLAPPING WITH THE ROOM.'],warm:['THE ROOM IS STILL SETTLING IN. NOBODY MINDS.'],
  soon:['TOO SOON. YOUR SWEETHEART WINCES.','NOT YET. THEY WERE STILL PLAYING.'],
  no:['NOBODY ELSE MADE A SOUND. HEADS TURN.','THAT RANG OUT IN A QUIET ROOM. THE BAND HEARD IT.','AMOS LOOKS RIGHT AT YOU OVER THE BASS.'],
  miss:['YOU SAT ON YOUR HANDS. THE BAND SAW.','THE ROOM CLAPPED. YOUR TABLE DID NOT.'],
  glare:['THE CLUB OWNER HEARD THAT. HE IS STARING AT YOUR TABLE.','SHH. THE CLUB OWNER TAPS HIS WATCH AT YOU.','THE CLUB OWNER POINTS AT THE SIGN: QUIET DURING THE MUSIC.'],
  cover:['THE APPLAUSE COVERED MOST OF THAT.'],loud:['THE BAND IS LOUD ENOUGH TO COVER YOU. MOSTLY.'],
  roomLoud:['THE BAND IS ROARING. A FEW WORDS WOULD GET LOST IN IT.','GUS IS HITTING HARD. NOBODY COULD HEAR A WHISPER NOW.'],roomQuiet:['THE ROOM HAS GONE QUIET. EVERY WHISPER CARRIES.','YOU COULD HEAR A SPOON DROP IN HERE.'],
  band:['THE BAND IS PLAYING SOFT. THEY CAN HEAR YOUR TABLE.','RUDY LOOKS YOUR WAY. IT IS TOO QUIET TO TALK.','YOUR VOICE CARRIES TO THE STAGE. AMOS RAISES AN EYEBROW.'],
  banter:['YOUR SWEETHEART LAUGHS AT YOUR JOKE. A REAL LAUGH.','YOU ASK ABOUT THE COCOA. IT IS VERY GOOD.','YOUR SWEETHEART WHISPERS: I LIKE THIS ONE.','YOU COMPARE WORST GIFTS. YOUR SWEETHEART WINS.','YOUR SWEETHEART LEANS IN TO HEAR YOU.'],
  out:['THE CLUB OWNER DUCKS INTO THE KITCHEN.','SOMETHING CRASHES IN THE KITCHEN. THE CLUB OWNER GOES TO LOOK.','THE CLUB OWNER GOES TO COUNT THE TILL.'],
  back:['THE CLUB OWNER IS BACK AT HIS POST.','THE KITCHEN DOOR SWINGS. THE CLUB OWNER IS BACK.'],
  drift:['YOUR SWEETHEART IS READING THE MENU AGAIN.','YOUR SWEETHEART STIRS A DRINK AND EYES THE DOOR.'],
  start:['NEW TUNE. YOUR SWEETHEART SMILES AT YOU.','NEXT ONE. YOUR SWEETHEART SETTLES IN.','THE LIGHTS DIP AND THE BAND STARTS UP AGAIN.']};
var WARM=5;
// three nights. Later ones drain faster, give shorter kitchen trips, tighter timing and fewer written hints, and pay more points.
var LV=[{n:'FIRST DATE',drain:1.1,gain:6,away:[6.5,2.5],gap:[14,9],win:2.9,ww:4,wp:2,perf:.55,lead:3.8,crowd:.45,stray:6,glare:12,band:.7,miss:5,mul:1,hints:1},
  {n:'SECOND DATE',drain:1.2,gain:6,away:[5.5,2.5],gap:[14,9],win:2.5,ww:3.4,wp:1.6,perf:.45,lead:2.6,crowd:.6,stray:7,glare:14,band:.9,miss:6,mul:1.5,hints:1},
  {n:'ANNIVERSARY',drain:1.3,gain:6.5,away:[5.5,2],gap:[14,8],win:2.2,ww:2.9,wp:1.3,perf:.4,lead:0,crowd:.7,stray:8,glare:16,band:1.1,miss:7,mul:2,hints:0}],L=LV[0];
var STAMPS=[['first','FIRST SET','CLEAR ANY TUNE'],['ears','GOOD EARS','CATCH EVERY MOMENT IN A TUNE'],['hands','FIRST HANDS','FIVE PERFECTS IN ONE TUNE'],['talker','SMOOTH TALKER','END A TUNE WITH SIX HEARTS'],['quiet','QUIET TABLE','A TUNE WITH NO WRONG NOISE'],
  ['regular','REGULAR','CLEAR ALL TEN TUNES'],['sitting','ONE SITTING','TUNES 1 TO 10, NO CONTINUES'],['allS','STRAIGHT S','AN S ON EVERY TUNE'],['anniv','MANY RETURNS','CLEAR ALL TEN ON ANNIVERSARY']],RANK='CBAS';
function all(l,fn){for(var i=0;i<10;i++){var b=SAVE.best[l][i];if(!b||(fn&&!fn(b)))return false}return true}
function unlocked(l){return l===0||all(l-1)}
function stampCount(){var n=0;STAMPS.forEach(function(s){if(SAVE.st[s[0]])n++});return n}
// the night's score: each tune banks its best result once, so the total carries from tune to tune and through a retry
function banked(skip){var s=0,k;if(RUN)for(k in RUN.pts)if(+k!==skip)s+=RUN.pts[k];return s}
lvl=unlocked(SAVE.lv)?Math.min(2,Math.max(0,SAVE.lv)):0;
function sched(n){var o=[],t=8+Math.random()*6;   // the owner's kitchen trips are different every time you play
  while(t<D[n]-14){var d=L.away[0]+Math.random()*L.away[1];o.push({t0:t,t1:t+d,m0:false,m1:false});t+=d+L.gap[0]+Math.random()*L.gap[1]}return o}
function ownerState(now){   // where the owner is: k is 0 at his post, 1 through the door
  for(var i=0;i<OW.length;i++){var o=OW[i];if(now>=o.t0&&now<o.t1+1){var k=now<o.t0+1?(now-o.t0):now<o.t1?1:1-(now-o.t1);return {k:k,away:now>=o.t0+.6&&now<o.t1+.2}}}
  return {k:0,away:false}}
function newGame(carry){var d=75,o=60;if(carry&&G&&!G.over){d=Math.max(55,G.date);o=Math.max(45,G.staff)}
  L=LV[lvl];if(!RUN||RUN.lvl!==lvl)RUN={lvl:lvl,pts:{},seq:cur===0?0:-1};if(RUN.seq!==cur)RUN.seq=-1;
  var sc=banked(cur);
  G={date:d,staff:o,score:sc,stage0:sc,hits:0,perf:0,oops:0,streak:0,msg:'',msgT:-9999,msgP:0,pend:null,over:null,clear:false,clapT:-9,wootT:-9,talkT:-9,heartT:-9,madT:-9,bandT:-9,hear:false,lastT:0,warned:false,dT:-9999,dD:0,sT:-9999,sD:0,
    hold:{clap:false,woot:false,talk:false},until:{clap:-9,woot:-9,talk:-9},start:{clap:-9,woot:-9,talk:-9},ctx:{clap:'',woot:'',talk:''},loud:.5,frac:0,dR:0,sR:0,roomT:performance.now()};CUES=[];OW=[];cuesFor=-1;owFor=-1}
// Just Listen: the room behaves as it does in a game. The owner makes his kitchen trips, the crowd answers the band, and the
// couple at the middle table has a good night without anyone at the controls: they clap when a solo ends, woot at most of the
// hot moments, and talk when the owner is out and the band is loud enough to cover it. Nothing is scored.
var RM=null;
function roomNew(){RM={clapT:-9,wootT:-9,talkT:-9,heartT:-9,madT:-9,bandT:-9,date:75,staff:60,loud:.5,hear:false,lastT:0,talkOn:false};CUES=[];OW=[];cuesFor=-1;owFor=-1}
function room(now){
  if(mode!=='listen'||screen!=='play'||cur<0||!RM||pm||a.paused)return;
  if(owFor!==cur){owFor=cur;L=LV[0];OW=sched(cur);OW.forEach(function(o){o.m0=o.t0<now;o.m1=o.t1<now;o.ta=o.t0+1.3+Math.random();o.tb=Math.min(o.t1-.4,o.ta+2.2+Math.random()*1.5)})}   // a few words each time he steps out, not the whole while
  if(cuesFor!==cur&&VIZ&&VIZ[two(cur+1)]){cuesFor=cur;CUES=(VIZ[two(cur+1)].cues||[]).map(function(c){var l=c[1]==='l';
    return {t:c[0],k:c[1],w:c[2]||'b',m:c[3]||'',s:3,a:c[0]<now,on:l?c[0]+.4+Math.random()*1.2:c[0]+.2+Math.random()*.5,len:l?(Math.random()<.8?.6+Math.random()*.7:0):1.6+Math.random()*1.1}})}
  var dt=Math.min(.25,Math.max(0,now-RM.lastT)),busy=false;RM.lastT=now;
  OW.forEach(function(o){if(!o.m0&&now>=o.t0){o.m0=true;if(now<o.t0+1.5)sfx('door')}if(!o.m1&&now>=o.t1){o.m1=true;if(now<o.t1+1.5)sfx('door')}});
  CUES.forEach(function(c){var l=c.k==='l';
    if(!c.a&&now>=c.t+(l?.1:.45)){c.a=true;if(now<c.t+2)sfx(l?'mm':'crowd')}
    if(now>=c.on-1&&now<c.on+c.len+.6)busy=true;
    if(c.len&&now>=c.on&&now<c.on+c.len){if(l){if(now-RM.wootT>=.75){RM.wootT=now;sfx('woot')}}else if(now-RM.clapT>=.28){RM.clapT=now;sfx('clap')}}});
  RM.loud+=(loudAt(now)-RM.loud)*Math.min(1,dt*1.5);RM.hear=RM.hear?RM.loud<.62:RM.loud<.45;
  var os=ownerState(now),out=OW.filter(function(o){return now>=o.ta&&now<o.tb})[0],talk=!!out&&os.away&&!busy&&!RM.hear&&now>WARM;
  if(talk){if(!RM.talkOn)sfx('heart');if(now-RM.talkT>=.45){RM.talkT=now;sfx('talk')}if(now-RM.heartT>=1.1)RM.heartT=now}
  RM.talkOn=talk}
// Whose moment a woot line is about: the players it names, in the order it names them, or the whole band.
function hotWho(m){var o=[];[['RUDY','r'],['DOC','d'],['AMOS','b'],['GUS','g']].forEach(function(p){var i=m.indexOf(p[0]);if(i>=0&&!(p[1]==='g'&&/GUS LAYS OUT/.test(m)))o.push([i,p[1]])});
  o.sort(function(x,y){return x[0]-y[0]});return /WHOLE BAND|THE BAND/.test(m)||!o.length?'rdbg':o.map(function(x){return x[1]}).join('')}
// the thanks for a woot comes from whoever was playing the thing you wooted at
function wooLine(c){var w=hotWho(c.m||''),n={r:'RUDY',d:'DOC',b:'AMOS',g:'GUS'}[w.charAt(0)];
  return w.length>2?pick('pwb',['WOO! THE WHOLE BAND HEARD THAT ONE.',SAY.perfW[2]]):pick('pw',['WOO! '+n+' GRINS AND KEEPS PLAYING.','GOOD EARS. '+n+' NODS AT YOU.',SAY.perfW[2]])}
function hotLine(w){var n={r:'RUDY',d:'DOC',b:'AMOS',g:'GUS'}[w.charAt(0)];
  return w.length>2?pick('hotb',['THE WHOLE BAND HEARD YOU TALK THROUGH THAT. FOUR COLD LOOKS.','YOU TALKED OVER THE BEST PART. THE BAND NOTICED.'])
    :pick('hot',[n+' WAS IN THE MIDDLE OF SOMETHING GOOD. HE HEARD YOU TALK THROUGH IT.','YOU TALKED OVER '+n+" JUST AS HE GOT TO THE GOOD PART. HE NOTICED.",n+' LOOKS STRAIGHT AT YOUR TABLE. THAT WAS HIS MOMENT.'])}
// ---- Tune one on a first date is a practice round. It teaches one thing at a time, at the moment the band or the club
// owner gives the chance to do it: woot at the first hot moment, talk on his two kitchen trips, clap when the solo
// ends and when the tune does. It talks the way you would to a friend new to the club, about what to listen for, and names the
// button. The button lights up only the first time each one is used: after that the player goes by ear. Nobody can be thrown
// out or walked out on while it lasts. Every time in it is worked out from the tune's own cues, so it follows the music as recorded.
function tutOn(){return mode==='game'&&lvl===0&&cur===0}
function tutPlan(){var l=CUES.filter(function(c){return c.k==='l'}),s=CUES.filter(function(c){return c.k==='s'})[0],e=CUES.filter(function(c){return c.k==='e'})[0],T={steps:[],done:{}};
  if(l.length<2||!s||!e)return null;
  var c1=l[0],c2=l[1],mid=l.filter(function(c){return c.t>=c2.t&&c.t<s.t}),gap=null,i,lastl=l[l.length-1],who=function(c){var w=hotWho(c.m);return w.length>2?'THE BAND':{r:'RUDY ON THE SAX',d:'DOC AT THE PIANO',b:'AMOS ON THE BASS',g:'GUS ON THE DRUMS'}[w.charAt(0)]};   // a new player does not know the names yet, so each comes with his instrument
  for(i=0;i+1<mid.length;i++)if(!gap||mid[i+1].t-mid[i].t>gap[1].t-gap[0].t)gap=[mid[i],mid[i+1]];
  T.c1=c1;T.c2=c2;T.s=s;T.e=e;
  // his first trip goes in the longest stretch of the solo with nothing hot in it, his second right after the solo
  if(!gap||gap[1].t-gap[0].t<10)return null;
  T.ow=[{t0:gap[0].t+2.6,t1:Math.min(gap[1].t-2,gap[0].t+11)}];
  var after=l.filter(function(c){return c.t>s.t})[0];if(after&&after.t-s.t>6)T.ow.push({t0:s.t+1.5,t1:after.t-1.6});
  T.ow.forEach(function(o){o.m0=false;o.m1=false});
  var S=function(t,m,id){T.steps.push({t:t,m:m,id:id})};
  S(.5,'TUNE ONE IS A PRACTICE ROUND. NOBODY GETS THROWN OUT OR WALKED OUT ON.');
  S(c1.t-2.65,'LISTEN TO '+who(c1)+'. WHEN A PLAYER DOES SOMETHING HOT, HOLD WOOT.');
  S(c1.t+4.15,'','woot1');
  S(c2.t-2.5,'HEARTS ARE YOUR DATE. NOTES ARE THE BAND AND THE CLUB OWNER. KEEP BOTH UP.');
  S(T.ow[0].t0,'THE CLUB OWNER STEPPED OUT. HOLD TALK TO CHAT WITH YOUR DATE.');
  S(T.ow[0].t1-1.3,'HE IS COMING BACK. LET GO OF TALK.');
  S(T.ow[0].t1+.3,'','talk1');
  S(s.t-L.lead-3,'YOU WILL HEAR A SOLO WIND DOWN. WHEN IT ENDS, HOLD CLAP.');
  if(T.ow[1])S(T.ow[1].t0,'HE IS OUT AGAIN. TALK, BUT ONLY WHILE THE BAND IS LOUD.');
  if(lastl.t>s.t&&e.t-lastl.t>9){S(lastl.t+1.6,"NEVER TALK OVER SOMEBODY'S BIG MOMENT. HE WILL TAKE IT PERSONALLY.");S(e.t-L.lead-3,'LAST THING. WHEN THE TUNE ENDS, HOLD CLAP.')}
  T.steps.sort(function(x,y){return x.t-y.t});T.talked=0;return T}
function tutTick(now,os,dt){var T=G.tut,want='';if(!T)return;
  if(isOn('talk',now)&&now>=T.ow[0].t0&&now<T.ow[0].t1)T.talked+=dt;
  T.steps.forEach(function(p,i){if(T.done[i]||now<p.t)return;T.done[i]=true;if(now>p.t+1.5)return;
    if(p.id==='woot1')say(T.c1.s===1?'THAT IS IT. ANY TIME SOMEBODY PLAYS SOMETHING THAT GETS YOU, WOOT.':'THAT WAS WORTH A WOOT. KEEP YOUR EARS OPEN. THERE WILL BE MORE.',4);
    else if(p.id==='talk1'){if(T.talked<.8)say('HE IS BACK. NEXT TIME HE LEAVES, HOLD TALK. YOUR DATE WANTS TO CHAT.',4)}
    else say(p.m,4)});
  // the button to hold right now, the first time each one comes up
  var c=[T.c1,T.s].filter(function(q){return q.s===0&&(q.k==='l'?now>=q.t-.3&&now<=q.t+L.wp:now>=q.t-.3&&now<=q.t+L.win)})[0],o=T.ow[0];
  if(c)want=c.k==='l'?'woot':'clap';else if(os.away&&!G.hear&&now>=o.t0+.6&&now<o.t1-1.3)want='talk';
  tutBtn(want)}
function tutBtn(want){if(tutBtn.cur===want)return;tutBtn.cur=want;KIND.forEach(function(k,i){var b=$('b'+(i+1));if(b)b.classList.toggle('hint',k===want)})}
function staff(d){G.staff=Math.max(G.tut?34:0,Math.min(100,G.staff+d));G.sT=performance.now();G.sD=d}
function love(d){G.date=Math.max(G.tut?30:0,Math.min(100,G.date+d));G.dT=performance.now();G.dD=d}
// p is the priority: 3 a hint or the result of something you did, 2 a miss, 1 the owner, 0 colour. A fresh line is not replaced by a less important one; that one waits.
// A line stays up long enough to be read: about a second and a half, plus time for its length. While it is up, another
// line waits its turn, and is dropped if its moment has passed by then. Only something more urgent may cut in, and not
// before the line on screen has had most of its time.
function hold(m){return Math.max(3000,Math.min(7000,1600+65*m.length))}
function free(p){var age=performance.now()-G.msgT,h=G.msg?hold(G.msg):0;return age>=h||(p>G.msgP&&age>=Math.max(2200,.6*h))}
function say(m,p,ttl){if(!G)return;p=p||0;var n=performance.now(),at=a.currentTime;
  // in the practice round the lessons come first: a line about the band or the room is left out if it would still be up when the next lesson is due
  if(G.tut&&p<3&&G.tut.steps.some(function(q){return q.t>at-.1&&q.t<at+hold(m)/1000}))return;
  // small talk about the room gives way to what is coming: it is left out if a line about the band is due before it could be read
  if(p<=1&&L.hints&&CUES.some(function(c){var due=c.k==='l'?(c.m?c.t+.1:-9):c.t-L.lead;return due>at&&due<at+hold(m)/1000}))return;
  if(!free(p)){if(!G.pend||p>=G.pend.p)G.pend={m:m,p:p,t:n,ttl:ttl||5000};return}
  G.msg=m;G.msgT=n;G.msgP=p;G.pend=null;live(m)}
function endGame(kind){if(G.over)return;upAll();G.over=kind;if(RUN)RUN.seq=-1;a.pause();sfx('over');
  pm={title:kind==='owner'?'THROWN OUT!':'SWEETHEART WENT HOME',tc:RD,info:wrap(kind==='owner'?'THE CLUB OWNER HOLDS THE DOOR FOR YOU. IT IS COLD OUT HERE.':'YOU WATCHED THE BAND ALL NIGHT. YOUR SWEETHEART WATCHED THE DOOR.',22),sel:0,
    items:[['CONTINUE',function(){startStage(cur)}],['STAGE SELECT',function(){leave('stages')}],['SHARE THE SHAME',function(){shareNote(kind==='owner'?'owner':'date')}],['TITLE',function(){leave('title')}]]};
  pm.info.push('TONIGHT '+banked(-1));live(pm.title+'. Continue is selected. Your score for the night is kept.');layout()}
// ---- the rules. Everything is a rate: hold a button and the meters move, faster or slower with what the band is doing. ----
// A tap is a short hold. Talking fills the hearts and costs notes while the club owner can hear it: a lot in a quiet passage,
// little when the band is loud. While he is in the kitchen it costs nothing over a loud band, and a little when the band
// plays soft enough to hear your table. Clapping and wooting earn notes at the right moments and
// cost them at the wrong ones, and all the while your sweetheart is being ignored a little.
function loudAt(now){var v=VIZ&&VIZ[two(cur+1)];if(!v)return .5;var k=Math.floor(now*20),x=(hx(v.p1.charAt(k))+hx(v.p2.charAt(k)))/24*.55+hx(v.noi.charAt(k))/12*.35+(hx(v.tri.charAt(k))?.1:0);return Math.max(0,Math.min(1,(x-.2)/.4))}
function lvAt(ch,now){var v=VIZ&&VIZ[two(cur+1)];return v?hx(v[ch].charAt(Math.floor(now*20))):0}
function cueAt(now){for(var i=0;i<CUES.length;i++){var c=CUES[i],l=c.k==='l';if(c.s!==3&&now>=c.t-(l?.3:.4)&&now<=c.t+(l?L.ww:L.win+1))return c}return null}
function isOn(k,now){return G.hold[k]||now<G.until[k]}
function down(kind){
  if(mode!=='game'||screen!=='play'||!G||G.over||G.clear||pm||a.paused||G.hold[kind])return;
  var now=a.currentTime;buzz();if(!(now<G.until[kind])){G.start[kind]=now;G.ctx[kind]=''}G.hold[kind]=true;G.until[kind]=now+.35;tick(now)}
function up(kind){if(G)G.hold[kind]=false}
function upAll(){if(G)G.hold={clap:false,woot:false,talk:false}}
function ctxSay(kind,ctx,m,p){if(G.ctx[kind]===ctx)return false;G.ctx[kind]=ctx;if(m)say(m,p===undefined?3:p);return true}
function tick(now){
  if(mode!=='game'||screen!=='play'||cur<0||!G||G.over||G.clear||pm||a.paused)return;
  if(cuesFor!==cur&&VIZ&&VIZ[two(cur+1)]){cuesFor=cur;CUES=(VIZ[two(cur+1)].cues||[]).map(function(c){return {t:c[0],k:c[1],w:c[2]||'b',m:c[3]||'',s:c[0]<now-2?3:0,h:c[0]<now,a:c[0]<now}});
    G.tut=tutOn()&&now<3?tutPlan():null;if(G.tut){owFor=cur;OW=G.tut.ow}}
  if(owFor!==cur&&(cuesFor===cur||!tutOn())){owFor=cur;OW=sched(cur);OW.forEach(function(o){o.m0=o.t0<now;o.m1=o.t1<now});say(pick('start',SAY.start),0)}
  var dt=Math.min(.25,Math.max(0,now-G.lastT));G.lastT=now;
  if(G.pend){var pn=performance.now(),q=G.pend;if(pn-q.t>=q.ttl)G.pend=null;else if(free(q.p)){G.pend=null;say(q.m,q.p)}}
  OW.forEach(function(o){if(!o.m0&&now>=o.t0){o.m0=true;if(now<o.t0+1.5){if(L.hints&&!(G.tut&&OW.indexOf(o)<2))say(pick('out',SAY.out),1);sfx('door')}}if(!o.m1&&now>=o.t1){o.m1=true;if(now<o.t1+1.5){if(L.hints&&!(G.tut&&OW.indexOf(o)<1))say(pick('back',SAY.back),1);sfx('door')}}});
  CUES.forEach(function(c){
    if(c.k!=='l'&&!c.h&&now>=c.t-L.lead){c.h=true;if(L.lead&&now<c.t-1)say(c.k==='e'?pick('pe',PRE.e):pick('p'+c.w,PRE['s'+(c.w==='r'?'r':'b')]),3,Math.max(800,(c.t-.8-now)*1000))}
    if(c.k==='l'&&!c.h&&now>=c.t+.1){c.h=true;if(now<c.t+1){if(L.hints&&c.m)say(c.m,2,3000);sfx('mm')}}
    if(c.k!=='l'&&!c.a&&now>=c.t+L.crowd){c.a=true;if(now<c.t+2)sfx('crowd')}
    if(c.s===0&&now>c.t+(c.k==='l'?L.ww:L.win)){c.s=2;if(c.k!=='l'){staff(-L.miss);G.streak=0;say(pick('miss',SAY.miss),3)}}});
  G.loud+=(loudAt(now)-G.loud)*Math.min(1,dt*1.5);G.hear=G.hear?G.loud<.62:G.loud<.45;
  var c=cueAt(now),app=c&&c.k!=='l',os=ownerState(now),quiet=1-G.loud,warm=now<WARM,dD=-L.drain,dS=0,soon=!c&&CUES.some(function(q){return q.s===0&&q.k!=='l'&&q.t>now&&q.t-now<1.8});
  ['clap','woot'].forEach(function(k){
    if(!isOn(k,now)){G.ctx[k]='';return}
    dD-=.8;                                                    // eyes on the band, not on your sweetheart
    if(k==='clap'){if(now-G.clapT>=.28){G.clapT=now;sfx('clap')}}else if(now-G.wootT>=.75){G.wootT=now;sfx('woot')}
    if(c){var right=c.k==='l'?k==='woot':(k==='clap'||c.k==='e');
      if(c.s===0||c.s===2){var late=c.s===2,perfect=!late&&(c.k==='l'?G.start[k]-c.t<=L.wp:Math.abs(G.start[k]-c.t)<=L.perf);c.s=1;
        if(!late){staff(right?(c.k==='l'?(perfect?9:5.5):(perfect?7:4)):2);G.streak++;G.hits++;if(perfect&&right)G.perf++;G.score+=Math.round((perfect?100:60)*(right?1:.5)*(1+.1*Math.min(G.streak-1,10))*L.mul);
          ctxSay(k,'hit'+c.t,!right?(k==='woot'?SAY.oddW[0]:SAY.oddC[0]):k==='woot'?(perfect?wooLine(c):SAY.goodW[G.start[k]-c.t>L.ww*.8?0:1]):pick(perfect?'pc':'gc',perfect?SAY.perfC:SAY.goodC));
          if(c.k!=='l'&&!c.a){c.a=true;sfx('crowd')}}}
      else if(app)ctxSay(k,'more'+c.t,now-G.start[k]>1.2?SAY.more[0]:'');
      dS+=right?3:1.2;G.frac+=(right?20:8)*L.mul*dt}
    else if(warm)ctxSay(k,'warm',SAY.warm[0]);
    else if(k==='woot'&&CUES.some(function(q){return q.k==='l'&&now>q.t&&now<q.t+L.ww+2&&G.start[k]<q.t+L.ww+2}))ctxSay(k,'grace',SAY.grace[0]);   // just missed it: no harm done
    else{dS-=(2.5+5.5*quiet)*(L.stray/6)*(soon?.4:1)*(os.away?.5:1);if(os.k<1)G.madT=now;
      if(ctxSay(k,soon?'soon':'stray',soon?pick('soon',SAY.soon):pick('no',SAY.no))){staff(-2*(L.stray/6)*(soon?.5:1));G.oops++;G.streak=0}}});
  var hot=CUES.filter(function(q){return q.k==='l'&&q.m&&now>=q.t-.2&&now<=q.t+2.4})[0];
  if(isOn('talk',now)){dD+=L.gain;
    if(now-G.talkT>=.45){G.talkT=now;sfx('talk')}if(now-G.heartT>=1.1)G.heartT=now;
    if(warm)ctxSay('talk','warm',SAY.warm[0]);
    else if(app&&now>=c.t+.3){if(!os.away)dS-=1.5;ctxSay('talk','cover',SAY.cover[0])}
    else if(hot){var hw=hotWho(hot.m);dS-=1.8*L.band+(os.away?0:(2+8*quiet)*(L.glare/12));G.bandT=now;G.bandW=hw;if(!os.away)G.madT=now;   // somebody on the stand is doing something worth a woot, and you are talking through it
      if(G.ctx.talk!=='hot'){G.ctx.talk='hot';if(G.hotFor!==hot.t){G.hotFor=hot.t;say(hotLine(hw),4);staff(-2.2*L.band);G.oops++;G.streak=0;sfx('shh')}}}
    else if(os.away&&!G.hear){if(G.ctx.talk!=='away'){G.ctx.talk='away';if(G.sweetFor!==G.start.talk){G.sweetFor=G.start.talk;say(pick('banter',SAY.banter),3);sfx('heart')}}}
    else if(os.away){dS-=(.4+2.4*quiet)*L.band;G.bandT=now;G.bandW='r';       // the owner is gone, but the band is playing soft and can hear your table
      if(G.ctx.talk!=='band'){G.ctx.talk='band';if(G.bandFor!==G.start.talk){G.bandFor=G.start.talk;say(pick('band',SAY.band),3);staff(-1.5*L.band);G.oops++;G.streak=0;sfx('shh')}}}
    else{dS-=(2+8*quiet)*(L.glare/12);G.madT=now;
      if(ctxSay('talk','glare',G.loud>.7?SAY.loud[0]:pick('glare',SAY.glare))){staff(-2*(L.glare/12));G.oops++;G.streak=0;sfx('shh')}}}
  else G.ctx.talk='';
  G.date=Math.max(0,Math.min(100,G.date+dD*dt));G.staff=Math.max(0,Math.min(100,G.staff+dS*dt));G.dR=dD;G.sR=dS;
  if(G.tut){G.date=Math.max(30,G.date);G.staff=Math.max(34,G.staff);tutTick(now,os,dt)}else tutBtn('');
  if(G.frac>=1){var w=Math.floor(G.frac);G.score+=w;G.frac-=w}
  // now and then, a word about the room: how far a voice will carry depends on the band
  if(L.hints&&now>WARM+4&&performance.now()-G.roomT>24000&&performance.now()-G.msgT>hold(G.msg||'')+2000){
    if(G.loud>.8){G.roomT=performance.now();say(lvAt('noi',now)>=8?SAY.roomLoud[1]:SAY.roomLoud[0],0)}else if(G.loud<.3){G.roomT=performance.now();say(pick('rq',SAY.roomQuiet),0)}}
  if(G.date<30&&!G.warned){G.warned=true;say(pick('drift',SAY.drift),1)}if(G.date>45)G.warned=false;
  if(G.staff<=0)endGame('owner');else if(G.date<=0)endGame('date');
}
function grade(){var hit=CUES.filter(function(c){return c.s===1}).length,r=CUES.length?hit/CUES.length:0,m=(G.date+G.staff)/200,v=r*.6+m*.4;return v>.8?'S':v>.62?'A':v>.45?'B':'C'}

// ================= navigation =================
// play() can be refused (no tap yet) or merely interrupted (a newer tune was asked for); only the first needs the player
function tryPlay(){var tok=++playTok,p;try{p=a.play()}catch(e){}
  if(p&&p.catch)p.catch(function(err){if(tok!==playTok||screen!=='play'||pm||!err||err.name!=='NotAllowedError')return;
    pm={title:'READY?',tc:GR,info:['PRESS START TO','HEAR THE BAND.'],sel:0,items:[['START',function(){pm=null;tryPlay();layout()}]]};layout()})}
function startStage(i,carry){cur=(i+10)%10;stageSel=cur+2;screen='play';pm=null;notes.length=0;lastPage='';a.src=two(cur+1)+VS+'.mp3';if(mode==='game'){newGame(carry);RM=null}else{G=null;roomNew()}tryPlay();layout();live('Stage '+(cur+1)+', '+TXT[cur][0]+'.');
  try{if('mediaSession' in navigator&&window.MediaMetadata)navigator.mediaSession.metadata=new MediaMetadata({title:TXT[cur][0].charAt(0)+TXT[cur][0].slice(1).toLowerCase()+' ('+TXT[cur][1].toLowerCase()+')',artist:'The Late Set',album:'The Late Set',artwork:[{src:'icon-512.png',sizes:'512x512',type:'image/png'}]})}catch(e){}}
try{if('mediaSession' in navigator){navigator.mediaSession.setActionHandler('nexttrack',function(){if(screen==='play'&&mode==='listen')startStage(cur+1)});navigator.mediaSession.setActionHandler('previoustrack',function(){if(screen==='play'&&mode==='listen')startStage(cur<=0?9:cur-1)})}}catch(e){}
function go(to){screen=to;showQR=false;note='';if(to==='title')RUN=null;if(to==='credits'){credPage=0;credSel=2}if(to==='merch')merchSel=1;if(to==='records')recSel=0;
  live(to==='title'?NAME+'. '+label():to==='stages'?'Stage select. '+label():to==='credits'?'Credits. '+CRED[0][0]+'. '+CRED[0][1]:to==='more'?'More. '+label():to==='records'?'Records. '+stampCount()+' of 9 stamps. Best night '+SAVE.top[0]+'.':'Merch table. The soundtrack is for sale, and there is a tip jar. '+label());layout()}
function leave(to){playTok++;a.pause();cur=-1;pm=null;G=null;if(to==='title')RUN=null;go(to)}
function resume(){pm=null;tryPlay();layout()}
function toggle(){if(a.paused)tryPlay();else a.pause();layout()}
function pauseMenu(){if(pm||screen!=='play')return;upAll();a.pause();pm={title:'PAUSED',tc:WH,info:[],sel:0,back:resume,
  items:[['RESUME',resume],['RESTART',function(){if(RUN)RUN.seq=-1;startStage(cur)}],['STAGE SELECT',function(){leave('stages')}],['TITLE',function(){leave('title')}]]};live('Paused. Resume is selected.');layout()}
var endTok=-1;
a.addEventListener('ended',function(){
  if(screen!=='play'||endTok===playTok)return;endTok=playTok;
  if(mode==='game'&&(!G||G.over||G.clear))return;
  if(mode==='game'&&G&&!G.over){upAll();G.clear=true;
    var gr=grade(),pts=G.score-G.stage0,was=cur,last=cur===9,got=[],b=SAVE.best[lvl][cur],wasOpen=[unlocked(1),unlocked(2)],isS=function(x){return x.g==='S'};
    SAVE.best[lvl][cur]={p:Math.max(b?b.p:0,pts),g:(b&&RANK.indexOf(b.g)>RANK.indexOf(gr))?b.g:gr};
    RUN.pts[cur]=Math.max(RUN.pts[cur]||0,pts);var tot=banked(-1);if(tot>(SAVE.top[lvl]||0))SAVE.top[lvl]=tot;if(RUN.seq===cur)RUN.seq=cur+1;
    var st=function(id,yes){if(yes&&!SAVE.st[id]){SAVE.st[id]=1;got.push(id)}};
    st('first',true);st('ears',CUES.length>0&&G.hits===CUES.length);st('hands',G.perf>=5);st('talker',G.date>=83.4);st('quiet',G.oops===0);
    st('regular',all(0)||all(1)||all(2));st('sitting',RUN.seq===10);st('allS',all(0,isS)||all(1,isS)||all(2,isS));st('anniv',all(2));
    var opened=(!wasOpen[0]&&unlocked(1))?1:(!wasOpen[1]&&unlocked(2))?2:0;save();sfx('clear');
    var info=['GRADE '+gr+'  MOMENTS '+G.hits+'/'+CUES.length,'THIS TUNE +'+pts,'TONIGHT '+tot];
    got.slice(0,3).forEach(function(id){STAMPS.forEach(function(s){if(s[0]===id)info.push('STAMP: '+s[1])})});
    if(G.tut)info.push('PRACTICE IS OVER.','NOW IT COUNTS.');
    if(opened)info.push(LV[opened].n+' IS OPEN');if(last)info.push('YOUR SWEETHEART WANTS','TO COME BACK NEXT YEAR.');
    pm={title:last?'YOU CLOSED THE PLACE':'STAGE CLEAR',tc:GR,info:info,sel:0,auto:last?0:9000,
      items:last?[['TITLE',function(){leave('title')}],['SHARE YOUR NIGHT',function(){shareNote('clear')}],['MERCH TABLE',function(){leave('merch')}]]:[['NEXT TUNE',function(){startStage(was+1,true)}],['STAGE SELECT',function(){stageSel=was+3;leave('stages')}]]};
    live(pm.title+'. Grade '+gr+'. Tonight '+tot+' points.'+(got.length?' New stamp.':''));layout();return}
  if(cur<9)startStage(cur+1);else{pm={title:'THE END',tc:GR,info:['THANK YOU FOR','LISTENING.'],sel:0,items:[['TITLE',function(){leave('title')}],['TELL A FRIEND',function(){shareNote('heard')}],['MERCH TABLE',function(){leave('merch')}]]};layout()}});
a.addEventListener('error',function(){if(VS&&screen==='play'){VS='';a.src=two(cur+1)+'.mp3';tryPlay();return}   // no stamped file here: fall back to the plain name
  if(screen==='play'&&!pm){pm={title:'NO SOUND',tc:RD,info:['THIS TUNE COULD','NOT BE LOADED.'],sel:0,items:[['TRY AGAIN',function(){startStage(cur)}],['TITLE',function(){leave('title')}]]};layout()}});
a.addEventListener('play',function(){if(endTok===playTok&&screen==='play'){a.pause();return}layout()});   // a lock-screen play button must not replay a tune that has ended
try{if('mediaSession' in navigator){navigator.mediaSession.setActionHandler('play',function(){if(screen!=='play')return;if(pm){if(endTok===playTok||pm.title==='PAUSED'||pm.title==='READY?')pm.items[0][1]()}else tryPlay();render()});
  navigator.mediaSession.setActionHandler('pause',function(){if(screen!=='play'||pm)return;if(mode==='game')pauseMenu();else a.pause();render()})}}catch(e){}
a.addEventListener('pause',function(){if(screen==='play'&&mode==='game'&&!pm&&G&&!G.over&&!G.clear&&a.paused&&!a.ended)pauseMenu();else layout()});
document.addEventListener('visibilitychange',function(){if(document.hidden&&screen==='play'&&mode==='game'&&!pm&&G&&!a.paused)pauseMenu()});

// ---- menus: arrows and Enter, or point and click ----
var TITLE=[['DATE NIGHT',function(){mode='game';startStage(0)}],['JUST LISTEN',function(){mode='listen';startStage(0)}],['STAGE SELECT',function(){go('stages')}],['MORE',function(){moreSel=0;go('more')}]];
var MORE=[['RECORDS','YOUR BEST NIGHTS AND STAMPS','records'],['MERCH TABLE','THE RECORD, AND A TIP JAR','merch'],['CREDITS','HOW THIS WAS MADE','credits'],['TELL A FRIEND','A LINK YOU CAN PASS ON','share'],['BACK','BACK TO THE TITLE','title']];
var MERCH=['Back','Buy the record, at directcurrent.space','Show the tip jar QR code','Copy the tip jar address','Why bitcoin, and the easy way to pay. Opens the how-to page.'];
function titleLabel(i){return i===0&&unlocked(1)?LV[lvl].n:TITLE[i][0]}
function modeName(){return mode==='game'?LV[lvl].n:'JUST LISTEN'}
function cycleMode(d){var o=[0],i;if(unlocked(1))o.push(1);if(unlocked(2))o.push(2);o.push(-1);i=o.indexOf(mode==='game'?lvl:-1);i=o[(i+o.length+d)%o.length];
  if(i<0)mode='listen';else{mode='game';lvl=i;SAVE.lv=i;save()}}
function label(){
  if(pm)return pm.items[pm.sel][0];
  if(screen==='title')return titleLabel(sel);
  if(screen==='stages')return stageSel===0?'Back':stageSel===1?'Mode: '+modeName():'Stage '+(stageSel-1)+', '+TXT[stageSel-2][0];
  if(screen==='credits')return ['Back','Previous page','Next page'][credSel];
  if(screen==='more')return MORE[moreSel][0]+'. '+MORE[moreSel][1];
  if(screen==='records')return recSel===0?'Back':STAMPS[recSel-1][1]+'. '+STAMPS[recSel-1][2]+(SAVE.st[STAMPS[recSel-1][0]]?'. Earned.':'. Not yet.');
  if(screen==='merch')return showQR?'QR code for the tip jar. Press any key to close.':MERCH[merchSel];
  return ''}
function turn(d){credPage=(credPage+CRED.length+d)%CRED.length;credSel=d<0?1:2;live(CRED[credPage][0]+'. '+CRED[credPage][1])}
// the tip jar's address is never drawn on screen: it can be copied, or scanned as a QR code
function copied(yes){note=yes?'COPIED. PASTE IT IN A WALLET.':'COPY IT FROM THE BOX BELOW.';live(note);if(!yes){var t=$('tipbox');t.hidden=false;t.value=TIP;try{t.focus();t.select()}catch(e){}}render()}
function copyTip(){var t=document.createElement('textarea'),done=false;t.value=TIP;t.setAttribute('readonly','');t.style.cssText='position:fixed;left:-999px;top:0;opacity:0';document.body.appendChild(t);
  try{t.select();t.setSelectionRange(0,TIP.length);done=document.execCommand('copy')}catch(e){}document.body.removeChild(t);
  if(done){copied(true);return}
  try{navigator.clipboard.writeText(TIP).then(function(){copied(true)},function(){copied(false)})}catch(e){copied(false)}}
function nav(dx,dy){
  if(pm){pm.auto=0;if(!dy)return;var n=pm.items.length;pm.sel=(pm.sel+n+dy)%n}
  else if(screen==='title'){if(dx)sel^=1;if(dy)sel^=2}
  else if(screen==='stages'){if(dy)stageSel=(stageSel+12+dy)%12;else if(stageSel===1)cycleMode(dx);else return}
  else if(screen==='credits'){if(dx){turn(dx);sfx('blip');render();return}credSel=credSel===0?2:0}
  else if(screen==='more'){if(!dy)return;moreSel=(moreSel+MORE.length+dy)%MORE.length}
  else if(screen==='records'){if(!dy)return;recSel=(recSel+10+dy)%10}
  else if(screen==='merch'){try{$('buy').blur()}catch(e){}if(showQR)showQR=false;else if(dy)merchSel=(merchSel+5+dy)%5;else return;layout()}
  else return;
  sfx('blip');live(label());render()}
function ok(){
  if(pm){sfx('ok');pm.items[pm.sel][1]()}
  else if(screen==='title'){sfx('ok');TITLE[sel][1]()}
  else if(screen==='stages'){sfx('ok');if(stageSel===0)go('title');else if(stageSel===1){cycleMode(1);live(label())}else startStage(stageSel-2)}
  else if(screen==='credits'){if(credSel===0){sfx('ok');go('more')}else{sfx('blip');turn(credSel===1?-1:1)}}
  else if(screen==='more'){sfx('ok');if(MORE[moreSel][2]==='share')about('share');else go(MORE[moreSel][2])}
  else if(screen==='records'){if(recSel===0){sfx('ok');go('more')}else sfx('blip')}
  else if(screen==='merch'){sfx('ok');if(showQR)showQR=false;else if(merchSel===0)go('more');else if(merchSel===1){try{$('buy').click()}catch(e){}}else if(merchSel===2){showQR=true;live(label())}else if(merchSel===3)copyTip();else about('why-bitcoin');layout()}
  render()}
function back(){if(pm){if(pm.back){sfx('blip');pm.back()}}else if(screen==='merch'&&showQR){showQR=false;layout()}else if(screen==='stages'||screen==='more'){sfx('blip');go('title')}else if(screen==='credits'||screen==='records'||screen==='merch'){sfx('blip');go('more')}render()}
// The manual is a separate page, so this one never scrolls.
// Share from the end of a game. What goes out is the night itself: the sentence about how it ended, and a link whose own
// preview card says the same thing (one small page per ending, under night/), so a site that keeps only the link still
// shows it. A phone's share sheet gets the two as one piece of text, because some apps drop the text when a separate link
// is given. Without a share sheet the note and its link are carried to the manual's share box, which has a button per site.
function siteUrl(){var c=document.querySelector('link[rel=canonical]');return c&&c.href?c.href:location.origin+location.pathname.replace(/index\.html$/,'')}
function nightUrl(kind){var u=siteUrl();if(u.charAt(u.length-1)!=='/')u+='/';
  return u+'night/'+(kind==='clear'?'clear-'+['first-date','second-date','anniversary'][lvl]:kind==='heard'?'heard':kind+'-'+(cur+1))+'.html'}
function shareNote(kind){var text=nightNote(kind),u=nightUrl(kind),top=true;try{top=window.top===window.self}catch(e){top=false}
  try{sessionStorage.setItem('late-set-share',text);sessionStorage.setItem('late-set-share-url',u)}catch(e){}
  if(top&&navigator.share){try{navigator.share({title:'The Late Set',text:text+' '+u}).catch(function(){});return}catch(e){}}
  location.href='about.html#share'}
function nightNote(kind){var lv=LV[lvl].n.toLowerCase(),t=banked(-1);
  return kind==='clear'?'I closed the Blue Spruce. All ten tunes on a '+lv+' night, '+t+' points. The Late Set is basically Guitar Hero for audience members.'
    :kind==='owner'?'The club owner threw me out of the Blue Spruce during tune '+(cur+1)+'. It is cold out here.'
    :kind==='date'?'My sweetheart walked out on me at the Blue Spruce during tune '+(cur+1)+'. I watched the band all night. My sweetheart watched the door.'
    :'I just heard The Late Set from start to finish, ten Christmas carols played as jazz on an old Nintendo sound chip.'}
function about(id){if(screen==='play'&&mode==='game')pauseMenu();location.href='about.html'+(id?'#'+id:'')}
// Buy the record: the Direct Current checkout opens here, in a frame. If this page is itself inside someone else's frame,
// other sites cannot be framed, so there the link opens the same checkout in a new tab.
var EMBED='https://directcurrent.space/checkout/the-late-set',   // the page Direct Current's own widget frames
    framed=true;try{framed=window.top!==window.self}catch(e){}
function shopOpen(){if(screen==='play'&&mode==='game')pauseMenu();$('shop').hidden=false;$('shopframe').src=EMBED;try{$('shopx').focus()}catch(e){}}
function shopClose(){$('shop').hidden=true;$('shopframe').removeAttribute('src')}
[].forEach.call(document.querySelectorAll('a.shop'),function(el){el.addEventListener('click',function(e){if(framed)return;e.preventDefault();shopOpen()})});
$('shopx').addEventListener('click',shopClose);$('shop').addEventListener('click',function(e){if(e.target===$('shop'))shopClose()});
function hit(x,y,w,h,goFn,over,two){HIT.push({x:x,y:y,w:w,h:h,go:goFn,over:over,two:two})}
var lastPT='mouse',wl=null;
function buzz(){try{if(navigator.vibrate)navigator.vibrate(8)}catch(e){}}
function awake(on){try{if(on&&navigator.wakeLock&&!wl)navigator.wakeLock.request('screen').then(function(x){wl=x;x.addEventListener('release',function(){wl=null})},function(){});else if(!on&&wl){wl.release();wl=null}}catch(e){}}
function at(e){var r=vis.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*W,y=(e.clientY-r.top)/r.height*H;for(var i=HIT.length-1;i>=0;i--){var q=HIT[i];if(x>=q.x&&x<q.x+q.w&&y>=q.y&&y<q.y+q.h)return q}return null}
vis.addEventListener('pointerdown',function(e){lastPT=e.pointerType||'mouse'});
vis.addEventListener('click',function(e){wake();var q=at(e);if(q){var was=label();if(q.over)q.over();if(q.go&&!(q.two&&lastPT==='touch'&&label()!==was))q.go();else{sfx('blip');live(label()+(q.two?'. Tap again to start.':''))}render()}});
vis.addEventListener('pointermove',function(e){if(e.pointerType==='touch')return;var q=at(e);vis.style.cursor=q&&(q.go||q.over)?'pointer':'default';if(q&&q.over){var was=label();q.over();if(label()!==was){if(pm)pm.auto=0;live(label());render()}}});
vis.addEventListener('pointerleave',function(){vis.style.cursor='default'});

// ---- the pad under (or beside) the screen: only while a tune is playing ----
var KIND=['clap','woot','talk'];
function padPress(i){if(screen!=='play'||pm)return;
  if(mode==='game'){if(i<3){down(KIND[i]);up(KIND[i])}else pauseMenu()}
  else if(i===0)startStage(cur<=0?9:cur-1);else if(i===1)toggle();else if(i===2)startStage(cur+1);else pauseMenu()}
function layout(){
  var b=[$('b1'),$('b2'),$('b3'),$('b4')],inPlay=screen==='play',game=mode==='game',i,
    L=game?['Clap','Woot','Talk','Pause']:['< Prev',a.paused?'Play':'Pause','Next >','Menu'],Kh=game?['C','W','T','Esc']:['Left','Space','Right','Esc'],C=game?['','r','g']:['q','q','q'];
  tutBtn.cur='';
  for(i=0;i<4;i++){if(b[i].textContent!==L[i])b[i].textContent=L[i];b[i].setAttribute('data-k',Kh[i]);if(i<3)b[i].className=C[i];b[i].disabled=!inPlay||!!pm}
  $('pad').className='pad'+(!inPlay||pm?' dim':'');playing=inPlay&&!pm;awake(inPlay&&!a.paused);$('buy').hidden=!(screen==='merch'&&!showQR&&!pm);$('screen').className='screen'+(screen==='merch'&&showQR?' flat':'');if(screen!=='merch')$('tipbox').hidden=true;fit()}
$('buy').addEventListener('mouseenter',function(){if(merchSel!==1){merchSel=1;live(label());render()}});$('buy').addEventListener('focus',function(){merchSel=1;render()});$('buy').addEventListener('click',function(){note=framed?'OPENING THE SHOP IN A NEW TAB.':'';render();setTimeout(function(){try{$('buy').blur()}catch(e){}},0)});
[0,1,2,3].forEach(function(i){var el=$('b'+(i+1)),used=false;
  // the three game buttons work on the press and for as long as they are held; everything else waits for the click
  el.addEventListener('pointerdown',function(e){wake();used=false;if(screen==='play'&&!pm&&mode==='game'&&i<3){used=true;try{el.setPointerCapture(e.pointerId)}catch(x){}down(KIND[i]);el.classList.add('on')}});
  ['pointerup','pointercancel','lostpointercapture'].forEach(function(n){el.addEventListener(n,function(){if(i<3){up(KIND[i]);el.classList.remove('on')}})});
  el.addEventListener('contextmenu',function(e){e.preventDefault()});
  el.addEventListener('click',function(e){wake();var u=used&&e.detail>0;used=false;if(e.detail>0)el.blur();if(!u)padPress(i);render()})});
var KEYS={c:'clap',ArrowLeft:'clap',w:'woot',ArrowUp:'woot',ArrowDown:'woot',t:'talk',ArrowRight:'talk'};
document.addEventListener('keyup',function(e){var k=e.key||'',l=k.length===1?k.toLowerCase():k;if(KEYS[l])up(KEYS[l])});
window.addEventListener('blur',upAll);
document.addEventListener('keydown',function(e){
  if(e.ctrlKey||e.metaKey||e.altKey)return;
  var k=e.key||'',l=k.length===1?k.toLowerCase():k;
  if(!$('shop').hidden){if(k==='Escape')shopClose();return}
  wake();
  if(pm||screen!=='play'){
    if(k==='ArrowUp'){e.preventDefault();nav(0,-1)}else if(k==='ArrowDown'){e.preventDefault();nav(0,1)}else if(k==='ArrowLeft'){e.preventDefault();nav(-1,0)}else if(k==='ArrowRight'){e.preventDefault();nav(1,0)}
    else if(k==='Enter'||k===' '){if(e.target&&e.target.id==='buy')return;e.preventDefault();if(!e.repeat)ok()}
    else if(k==='Escape'||k==='Backspace'){if(!e.repeat)back()}
    return}
  if(k.indexOf('Arrow')===0||k===' ')e.preventDefault();
  if(e.repeat)return;
  if((k==='Enter'||k===' ')&&e.target&&e.target.tagName==='BUTTON')return;   // the focused button handles it
  if(k==='Escape'||l==='p')pauseMenu();
  else if(mode==='game'){if(KEYS[l])down(KEYS[l]);else if(k==='Enter'||k===' ')pauseMenu()}
  else{if(k==='ArrowLeft')padPress(0);else if(k==='ArrowRight')padPress(2);else if(k==='Enter'||k===' ')toggle()}
  render()});

// ================= screens =================
var CARDS=['THIS IS BASICALLY GUITAR HERO FOR AUDIENCE MEMBERS.','DATE NIGHT AT THE BLUE SPRUCE, A JAZZ DIVE ON COAL STREET.',"CLAP WHEN THE BAND IS KILLING IT. DON'T BE AWKWARD.",'HEAR A HOT LICK? WOOT.','TALK WITH YOUR SWEETHEART BEFORE YOUR SWEETHEART GETS BORED.',"THE CLUB OWNER HATES CHATTER. TALK WHEN HE'S GONE AND THE BAND IS LOUD.",'HOLD A BUTTON DOWN TO KEEP TALKING, CLAPPING OR WOOTING.'];
var CRED=[['SOUND','EVERY NOTE IS AN EMULATED NES SOUND CHIP: TWO PULSE WAVES, A TRIANGLE, A NOISE CHANNEL AND SOME 1-BIT DRUM SAMPLES. NOTHING ELSE.'],
 ['MUSIC','TEN OLD CAROLS, ALL PUBLIC DOMAIN, REHARMONISED AS MODERN JAZZ. THE CHANGES, THE ODD METERS AND EVERY SOLO ARE WRITTEN OUT NOTE BY NOTE.'],
 ['PICTURE',"DRAWN IN CODE INSIDE THE OLD CONSOLE'S LIMITS: 256 BY 240 PIXELS, ITS FIXED COLOURS, FOUR BACKGROUND PALETTES AND THREE-COLOUR SPRITES. EACH PLAYER MOVES TO ONE SOUND CHANNEL."],
 ['THE BAND','DOC ON PIANO. AMOS ON BASS. RUDY ON SAX. GUS ON DRUMS, IN THE ANTLERS.'],
 ['THE GAME','EVERY LINE ABOUT THE BAND IS WORKED OUT FROM THE NOTES THEY PLAY: WHERE A SOLO ENDS, A KEY CHANGE, A DRUM FILL, A TRILL. IF IT SAYS GUS PLAYED A FILL, HE DID.'],
 ['JUST LISTEN','NO GAME. A SHORT STORY TURNS ITS PAGES WHILE THE TUNES PLAY.']];
function snow(af,n,h){for(var i=0;i<n;i++){var y=(i*37+af*(1+(i%3)))%h,x=(i*61+Math.round(5*Math.sin((af+i*9)/14)))&255;R(x,y,1,1,i%5?WH:'#A4E4FC')}}
function drawTitle(){
  var af=f>>1,i,c,lines;
  if(f-titleT>80+1.4*CARDS[titleCard].length){titleCard=(titleCard+1)%CARDS.length;titleT=f}   // 20 steps a second: six to nine seconds a card, by its length
  c=titleCard;
  // the street outside the club. The band is at it inside: shapes move in the windows and a few notes get out over the roof
  var b1=(f&8)?1:0,b2=((f+4)&8)?1:0,x,y,o,r;
  g.drawImage(bg2,0,0);
  [[6,72],[12,84],[42,64],[50,72],[46,82],[66,88],[86,78],[96,86],[128,70],[138,82],[132,90],[154,86],[174,76],[182,88],[240,62],[248,70],[250,94],[204,83],[249,127]].forEach(function(q,k){if((k*7+Math.floor(af/45))%6)R(q[0],q[1],2,3,GD)});   // lit windows in town
  [[20,56],[34,64],[58,72],[76,60],[104,68],[120,56],[146,64],[166,58],[192,62],[214,62],[228,54]].forEach(function(q,k){if((k+Math.floor(af/9))%7)R(q[0],q[1],1,1,WH)});
  bulbs(98,af,191);      // the string of lights stops at the corner of the building
  var fk=(af%53===3||af%53===5)?(Math.floor(af/53)*7)%12:-1;
  text('THE',24,117,fk===11?NV:CY);'BLUE SPRUCE'.split('').forEach(function(ch,k){text(ch,54+k*11-(k>4?5:0),113,k===fk?NV:CY,2)});
  [[24,139,b1],[42,137,b2],[136,142,0],[151,140,b1],[164,143,b2]].forEach(function(p){R(p[0]+1,p[1]+p[2],5,5,K);R(p[0],p[1]+5+p[2],7,3,K);R(p[0],p[1]+8,7,157-p[1]-8,K)});
  R(31,146+b1,2,7,K);R(31,152+b1,5,2,K);R(35,150+b1,1,2,K);R(51,133,2,24,K);disc(52,151,4,K);R(132,151,40,1,K);R(140,148,2,3,K);R(158,148,2,3,K);
  for(r=0;r<7;r++){x=244-r*21;y=r&1?185:180;R(x+1,y,4,1,'#A4E4FC');R(x,y+1,6,2,'#A4E4FC');R(x+1,y+3,4,1,'#A4E4FC');R(x+8,y+1,2,2,'#A4E4FC')}   // big footprints up to the door, each as long as a sled
  disc(96,159,5,GR);disc(96,159,2,W0);R(94,163,5,2,RD);R(95,165,1,2,RD);R(97,165,1,2,RD);R(92,157,1,1,RD);R(100,160,1,1,RD);R(96,154,1,1,RD);
  for(r=17;r<72;r+=18){o=spruceRow(r-1);R(224-o.w,100+r-1,3,1,WH);R(224+o.w-2,100+r-1,3,1,WH)}
  [[0,10],[-4,22],[5,27],[-8,38],[2,43],[9,46],[-12,56],[-3,60],[7,63],[14,65],[-16,68]].forEach(function(q,k){if((k+Math.floor(af/5))%3)R(224+q[0],100+q[1],2,2,(k%3)===0?GD:(k&1)?RD:WH)});
  R(224,93,1,7,GD);R(221,96,7,1,GD);R(223,95,3,3,GD);R(224,96,1,1,WH);if(Math.floor(af/4)&1){R(224,92,1,1,WH);R(220,96,1,1,WH);R(228,96,1,1,WH)}
  if(!still&&f%14===0&&f!==tnF){tnF=f;tn.push({x:20+(f%5)*5,y:88,a:0})}
  for(i=tn.length-1;i>=0;i--){o=tn[i];if(f!==o.f){o.f=f;o.a++;o.y-=1}if(o.y<52){tn.splice(i,1);continue}x=o.x+Math.round(2*Math.sin(o.a/3));R(x+2,o.y,1,6,WH);R(x,o.y+4,3,2,WH);R(x+3,o.y,2,1,GD);R(x+4,o.y+1,1,2,GD)}
  for(i=0;i<26;i++){y=48+((i*37+af*(1+(i%3)))%142);x=(i*61+Math.round(5*Math.sin((af+i*9)/14)))&255;R(x,y,1,1,i%5?WH:'#A4E4FC')}
  // logo over the top of the room
  R(0,0,W,48,K);snow(af,22,46);
  text('THE',21,2,NV,2);text('THE',19,1,WH,2);text('CHRISTMAS EVE',133,5,GD);
  var fl=(af%61===7||af%61===9)?(af%7):-1,LX=[19,49,79,109,151,181,211];
  for(i=0;i<7;i++){var ch='LATESET'.charAt(i);text(ch,LX[i]+2,19,PKD,4);text(ch,LX[i],17,i===fl?PKD:PK,4)}
  hit(0,48,W,146,function(){titleCard=(titleCard+1)%CARDS.length;titleT=f;sfx('blip')});
  // caption hanging over the stage
  if(!noCap){lines=wrap(CARDS[c],19);for(i=0;i<lines.length&&i<4;i++)ctext(lines[i],[0,64,60,55,51][Math.min(4,lines.length)]+i*9,WH);
  for(i=0;i<CARDS.length;i++)R(130-Math.round((CARDS.length*7-3)/2)+i*7,89,4,2,i===c?GD:'#7C7C7C');}
  // menu in the text box, two by two
  for(i=0;i<4;i++){var on=i===sel,mx=(i&1)?136:24,my=(i>>1)?221:204;if(on&&((af&3)||still))text('>',mx-8,my,RD);text(titleLabel(i),mx+4,my,on?GD:LG);
    (function(i){hit((i&1)?128:6,(i>>1)?216:198,122,18,ok,function(){sel=i})})(i)}
}
function drawStages(){
  var af=f>>1,i,on,game=mode==='game';R(0,0,W,H,K);bulbs(3,af);ctext('STAGE SELECT',16,GD);
  text('< BACK',8,16,stageSel===0?GD:LG);hit(2,10,64,15,ok,function(){stageSel=0});
  on=stageSel===1;if(on&&((af&3)||still))text('>',16,30,RD);text('MODE: '+modeName(),32,30,on?GD:CY);hit(8,25,240,16,ok,function(){stageSel=1});
  for(i=0;i<10;i++){on=stageSel===i+2;var y=47+i*17,bst=game?SAVE.best[lvl][i]:null;if(on&&((af&3)||still))text('>',16,y,RD);
    text(two(i+1)+' '+TXT[i][0],32,y,on?GD:WH);text(bst?bst.g:fmt(D[i]),bst?232:216,y,bst?GR:'#7C7C7C');
    (function(i){hit(8,42+i*17,240,17,ok,function(){stageSel=i+2},true)})(i)}
  R(16,217,224,1,'#7C7C7C');text(stageSel>1?TXT[stageSel-2][1]:stageSel===1?(game?'BEST NIGHT '+(SAVE.top[lvl]||0)+(unlocked(1)?'':'. ONE NIGHT OPEN'):'ONLY THE MUSIC, AND A STORY'):'BACK TO THE TITLE',16,224,GR);
}
var STAR=['...#...','..###..','#######','.#####.','.#####.','##...##'];
function drawMore(){
  var af=f>>1,i;R(0,0,W,H,K);snow(af,30,240);bulbs(3,af);ctext('MORE',18,GD);
  for(i=0;i<MORE.length;i++){var on=i===moreSel,y=50+i*30;if(on&&((af&3)||still))text('>',16,y,RD);text(MORE[i][0],32,y,on?GD:WH);if(i<MORE.length-1)text(MORE[i][1],32,y+11,'#7C7C7C');
    (function(i){hit(8,y-8,240,28,ok,function(){moreSel=i})})(i)}
}
function drawRecords(){
  var af=f>>1,i,on;R(0,0,W,H,K);bulbs(3,af);ctext('RECORDS',16,GD);
  text('< BACK',8,16,recSel===0?GD:LG);hit(2,10,64,15,ok,function(){recSel=0});
  for(i=0;i<3;i++){var op=unlocked(i);text(LV[i].n,16,32+i*11,op?WH:'#7C7C7C');var v=op?'BEST '+('0000'+(SAVE.top[i]||0)).slice(-5):'LOCKED';text(v,240-v.length*8,32+i*11,op?CY:'#7C7C7C')}
  text('LOYALTY CARD',16,70,RD);var n=stampCount()+'/9';text(n,240-n.length*8,70,RD);
  for(i=0;i<9;i++){on=recSel===i+1;var y=83+i*14,got=SAVE.st[STAMPS[i][0]];if(on&&((af&3)||still))text('>',16,y,RD);
    if(got)icon(STAR,32,y,GD);else R(35,y+3,1,1,'#7C7C7C');text(STAMPS[i][1],48,y,on?GD:got?WH:'#7C7C7C');if(got)text('STAMPED',184,y,GR);
    (function(i){hit(8,y-4,240,14,null,function(){recSel=i+1})})(i)}
  R(16,217,224,1,'#7C7C7C');text(recSel>0?STAMPS[recSel-1][2]:'ALL TEN OPEN THE NEXT NIGHT',16,224,GR);
}
function drawQR(){
  var p=QR.split(':'),n=+p[0],rows=p[1].split(','),s=4,x0=Math.round((W-n*s)/2),y0=22,i,j;R(0,0,W,H,K);R(x0-16,y0-16,n*s+32,n*s+32,WH);g.fillStyle=K;
  for(j=0;j<n;j++){var row=rows[j];for(i=0;i<n;i++)if((parseInt(row.charAt(i>>2),16)>>(3-(i&3)))&1)g.fillRect(x0+i*s,y0+j*s,s,s)}
  ctext('SCAN WITH A LIGHTNING WALLET',196,WH);ctext('PRESS ANYTHING TO CLOSE',212,'#7C7C7C');hit(0,0,W,H,ok);
}
function drawMerch(){
  var af=f>>1,i,x,y,IT=[null,['BUY THE RECORD',64,96],['SHOW QR CODE',64,166],['COPY ADDRESS',64,179],['WHY BITCOIN? HOW?',64,192]];
  if(showQR){drawQR();return}
  R(0,0,W,H,K);bulbs(3,af);ctext('MERCH TABLE',16,GD);
  text('< BACK',8,16,merchSel===0?GD:LG);hit(2,10,64,15,ok,function(){merchSel=0});
  // the record
  frame(4,34,248,86);R(14,46,40,40,NV);R(14,46,40,1,BL);R(14,85,40,1,BL);R(14,46,1,40,BL);R(53,46,1,40,BL);
  for(i=0;i<7;i++)R(17+((i*11+af/3|0)%34),49+((i*7)%10),1,1,WH);text('LATE',18,60,PK);text('SET',22,71,PK);R(18,80,32,2,GD);
  text(NAME,64,46,GD);text('TEN TUNES, 18 MINUTES.',64,58,WH);text('MP3. PAID IN BITCOIN',64,68,WH);text('OVER LIGHTNING.',64,78,WH);text('AT DIRECTCURRENT.SPACE',64,107,'#7C7C7C');
  // the tip jar
  frame(4,122,248,84);x=18;y=140;R(x+6,y,20,3,LG);R(x+4,y+3,24,2,WH);R(x+2,y+6,28,34,WH);R(x+4,y+8,24,30,K);R(x+6,y+26,20,12,GD);R(x+8,y+23,7,3,GD);R(x+17,y+21,7,5,GD);R(x+11,y+29,2,2,W1);R(x+20,y+31,2,2,W1);R(x+6,y+10,2,10,LG);
  if((af>>2)%4===0)icon(NOTE,x+12,y+11,WH);
  text('TIP JAR',64,132,GD);text('LIKED THE SET? THE JAR',64,143,WH);text('TAKES LIGHTNING TIPS.',64,152,WH);
  for(i=1;i<5;i++){var on=merchSel===i;if(on&&((af&3)||still))text('>',IT[i][1]-12,IT[i][2],RD);text(IT[i][0],IT[i][1],IT[i][2],on?GD:LG);
    if(i>1)(function(i){hit(48,IT[i][2]-3,200,13,ok,function(){merchSel=i})})(i)}
  if(note)ctext(note,224,GR);else ctext('FREE GAME. THESE ARE EXTRAS.',224,'#7C7C7C');
}
function drawCredits(){
  var af=f>>1,i,p=CRED[credPage],lines=wrap(p[1],28);R(0,0,W,H,K);snow(af,30,240);bulbs(3,af);ctext('CREDITS',18,GD);
  text('< BACK',8,18,credSel===0?GD:LG);hit(2,12,64,15,ok,function(){credSel=0});
  frame(4,40,248,160);text(p[0],16,52,RD);for(i=0;i<lines.length&&i<13;i++)text(lines[i],16,68+i*10,WH);
  hit(4,40,248,160,ok,function(){credSel=2});
  text('< PREV',16,210,credSel===1?GD:LG);ctext((credPage+1)+'/'+CRED.length,210,LG);text('NEXT >',192,210,credSel===2?GD:LG);
  hit(8,203,80,18,ok,function(){credSel=1});hit(168,203,80,18,ok,function(){credSel=2});
}
function drawOverlay(){
  var n=pm.items.length,h=30+pm.info.length*10+n*14+10,y=Math.max(20,Math.round((184-h)/2)+8),i;frame(32,y,192,h);
  ctext(pm.title,y+10,pm.tc);for(i=0;i<pm.info.length;i++)ctext(pm.info[i],y+24+i*10,WH);
  pm.y0=y+28+pm.info.length*10;for(i=0;i<n;i++){var on=i===pm.sel,lb=pm.items[i][0];if(i===0&&pm.auto)lb+=' '+Math.ceil(pm.auto/1000);
    if(on&&(((f>>1)&3)||still))text('>',64,pm.y0+i*14+2,RD);text(lb,80,pm.y0+i*14+2,on?GD:LG);
    (function(i){hit(36,pm.y0+i*14-2,184,14,ok,function(){pm.sel=i})})(i)}
}
function page(st){var n=STORY[st.cur].length,seg=D[st.cur]/n,i=Math.min(n-1,Math.max(0,Math.floor(st.t/seg)));return {i:i,since:st.t-i*seg}}
// Who is giving off notes right now. Only at a moment worth a woo or a clap: whoever the cue line names (the whole band for a
// key change), the soloist as his solo comes to its end, and everybody as the tune does.
function feat(st,now){var v=VIZ&&VIZ[two(st.cur+1)],o={r:false,d:false,b:false,g:false};
  if(!v)return o;
  (v.cues||[]).forEach(function(c){var m=c[3]||'',k=c[1],fill=/FILL/.test(m),a=k==='l'?(fill?1.6:.3):k==='e'?2.5:2,z=k==='l'?(fill?.8:2.4):1.4;
    if(now<c[0]-a||now>c[0]+z)return;
    var all=k==='e'||/WHOLE BAND|THE BAND/.test(m)||(k==='l'&&m&&!/RUDY|DOC|AMOS|GUS/.test(m));
    if(all||/RUDY/.test(m)||(k==='s'&&c[2]==='r'))o.r=true;if(all||/DOC/.test(m)||(k==='s'&&c[2]==='d'))o.d=true;if(all||/AMOS/.test(m))o.b=true;if(all||(/GUS/.test(m)&&!/GUS LAYS OUT/.test(m)))o.g=true});
  return o}
function near(now,T,d){return now>=T&&now-T<d}
function drawClub(st,V){
  var af=f>>1,i,x,y,j,mood=MOOD[Math.max(0,st.cur)%10],snare=st.dmc===2,kick=st.dmc===1,game=V.game,act=V.act||game,GG=V.G,now=V.now;
  g.drawImage(bg,0,0);gifts();
  for(x=4;x<256;x+=8){i=x>>3;y=20+Math.round(4*Math.abs(Math.sin(x*Math.PI/32)));if(((i+Math.floor(af/6))&1)===0)R(x-1,y+1,3,4,(i&2)?RD:WH);else R(x,y+1,1,2,GR)}
  var flick=(af%53===3||af%53===5)?(Math.floor(af/53)*7)%12:-1;
  text('THE',56,37,flick===11?BL:mood);'BLUE SPRUCE'.split('').forEach(function(ch,k){text(ch,86+k*11-(k>4?5:0),33,k===flick?BL:mood,2)});   // the club's name in neon
  R(32,48,192,9,mood);R(32,48,192,2,BL);for(x=32;x<224;x+=16){R(x+1,57,14,3,mood);R(x+3,60,10,2,mood);R(x+6,62,4,1,mood)}
  if(V.lamps)[[84,st.p2>0],[110,st.tri>0],[144,st.p1>0],[180,st.noi>2||st.dmc>0]].forEach(function(l){
    R(l[0]-3,64,7,3,BL);R(l[0]-2,67,5,2,BL);
    if(l[1]){g.fillStyle=mood;for(var yy=69;yy<96;yy++){var hw=2+((yy-69)*6/26|0);for(var xx=l[0]-hw;xx<=l[0]+hw;xx++)if((xx+yy)&1)g.fillRect(xx,yy,1,1)}}});
  for(x=40;x<224;x+=16){if(st.on&&(((x>>4)+Math.floor(af/3))&1)){R(x,145,4,3,snare?WH:[RD,GR,GD][(x>>4)%3]);R(x+1,144,2,1,snare?WH:[RD,GR,GD][(x>>4)%3])}else R(x,145,4,3,W0)}
  for(i=0;i<7;i++){var sx=3+((i*13+Math.floor(af/9)*(i%3))%26),sy=67+((i*11+af*(1+i%2))%23);if(sx!==15&&sx!==16&&sy!==78&&sy!==79)R(sx,sy,1,1,WH)}
  [40,128,216].forEach(function(cx,k){R(cx-1,168+((af+k)%4===0?1:0),2,3,W2);R(cx,170,1,2,W1)});
  [[0,6],[-3,16],[4,20],[-6,29],[1,33],[7,35],[-9,44],[-2,47],[5,49],[11,50],[-12,52]].forEach(function(o,k){if((k+Math.floor(af/5))%3)R(240+o[0],86+o[1],2,2,(k&1)?RD:WH)});
  R(240,79,1,7,GD);R(237,82,7,1,GD);R(239,81,3,3,GD);R(238,84,1,1,GD);R(242,84,1,1,GD);R(240,82,1,1,WH);if(Math.floor(af/4)&1){R(240,78,1,1,WH);R(236,82,1,1,WH);R(244,82,1,1,WH)}
  disc(180,134,7,WH);disc(180,134,kick?4:2,kick?RD:GR);R(73,124,8,2,WH);R(73,123,5,1,DK);R(80,124,1,2,WH);
  var hit=st.noi>=3;R(150,121+(hit?1:0),11,1,GD);R(150,123,11,1,GD);R(197,116,13,1,GD);R(199,115,9,1,GD);R(203,114,1,1,WH);
  var pa=st.p2>0,ba=st.tri>0,sa=st.p1>0,b1=pa&&(f&4)?1:0,b2=ba&&((f+2)&4)?1:0,b3=sa&&(f&4)?1:0,b4=(kick||snare)?1:0,p=SP.keys;
  R(79,129,11,3,p.b);R(79,132,3,9,p.b);R(77,141,5,2,p.a);R(84,118+b1,7,11,p.b);R(78,122+b1,7,3,p.b);R(76,122+(pa?(f&1):0),3,2,p.a);
  R(83,110+b1,8,8,p.a);R(82,111+b1,10,6,p.a);R(84,113+b1,1,2,K);R(83,108+b1,9,3,p.b);R(85,107+b1,5,1,p.b);R(87,106+b1,2,1,p.a);
  guy(94,120,SP.bass,'fedora',b2);R(109,132+b2,4,2,SP.bass.b);R(117,122,3,2,SP.bass.a);R(113+(st.tri===2?1:0),136,2,2,SP.bass.a);
  if(st.tri===2)R(119,119,1,21,WH);
  guy(136,120,SP.sax,'cap',b3);
  var sy2=120+b3;R(144,sy2+10,2,2,GD);R(145,sy2+12,2,9,GD);R(145,sy2+20,7,2,GD);R(151,sy2+14,2,7,GD);R(150,sy2+13,4,1,sa?WH:GD);R(143,sy2+14,2,2,DK);R(147,sy2+17,2,2,DK);
  guy(172,103,SP.drum,'antlers',b4,true);R(176,105+b4,8,2,GD);
  if(hit)R(160,124,11,1,GD);else R(163,120,8,1,GD);
  if(snare)R(162,126,9,1,GD);else R(188,st.dmc?127:119,8,1,GD);
  if(V.notes){var ft=feat(st,now);
    if(ft.r&&sa&&f%6===0)notes.push({x:152+(f%3)*5,y:112,a:0});
    if(ft.d&&pa&&f%8===2)notes.push({x:70+(f%3)*4,y:116,a:0});
    if(ft.b&&ba&&f%8===5)notes.push({x:117+(f%3)*3,y:114,a:0});
    if(ft.g&&(st.noi>0||st.dmc>0)&&f%7===3)notes.push({x:186+(f%3)*5,y:98,a:0})}
  for(i=notes.length-1;i>=0;i--){var o=notes[i];o.a++;o.y-=1;if(o.y<72){notes.splice(i,1);continue}var nx=o.x+Math.round(2*Math.sin(o.a/3));R(nx+2,o.y,1,6,WH);R(nx,o.y+4,3,2,WH);R(nx+3,o.y,2,1,GD);R(nx+4,o.y+1,1,2,GD)}
  // the room
  if(kick)nodT=3;else if(nodT>0)nodT--;var nod=nodT>0?1:0;
  var PP=[[SP.sax,'afro'],[SP.drum,'short',GD],[SP.bass,'short'],[SP.keys,'bun'],[SP.keys,'locs'],[{a:WH,b:GD},'hat']];   // coats: violet, red, white (you), green, green, gold
  [40,128,216].forEach(function(cx,k){for(var m=0;m<2;m++){var q=PP[k*2+m],me=act&&k===1&&m===0,up=me?(near(now,GG.clapT,.3)&&((f>>1)&1)||near(now,GG.wootT,.6)):(V.cheer&&((f+k+m)&2));
    patron(cx+(m?20:-20),167,((k+m)&1)?nod:0,q[0],q[1],q[2],up)}});
  if(act){var mx=108,dx=148;
    if(V.you)text('YOU',mx-11,155,WH);
    if(near(now,GG.wootT,.6))text('WOO!',mx-15,146,WH);
    if(near(now,GG.talkT,.9)){R(118,158,20,9,WH);R(117,159,22,7,WH);R(123,167,3,2,WH);R(122,161,2,2,K);R(127,161,2,2,K);R(132,161,2,2,K)}
    if(near(now,GG.heartT,1.1))icon(HEART,dx-3,154-Math.round((now-GG.heartT)*4),RD);
    else if(GG.date<28)text('Z',dx+6,154+((af>>2)&1),WH)}
  // the owner, and the kitchen door he disappears through
  var os=V.os,om=GG?GG.staff:60,ox=Math.round(16-30*os.k);
  if(os.k>0){R(1,123,13,37,K);R(13,123,2,37,BRS)}
  if(os.k<1){var ou=ownerSprite(ox,136,f,om<35,om>=72,os.k>0);if(os.k>0)R(0,123,1,37,K);
    if(game&&os.k===0&&(om<35||near(now,GG.madT,.8)))text('!',ox+6,ou-12,WH)}
  if(game&&near(now,GG.bandT,.8)&&((f>>3)&1))(GG.bandW||'r').split('').forEach(function(w){var q={r:[139,96],d:[85,92],b:[97,96],g:[176,76]}[w];text('!',q[0],q[1],WH)});
}
function drawPlay(st){
  var af=f>>1,j,game=mode==='game'&&G,rm=!game&&mode==='listen'&&RM,now=st.t,lines,left;
  drawClub(st,{game:!!game,act:!!(game||rm),G:game?G:(rm||null),now:now,os:(game||rm)?ownerState(now):{k:0,away:false},cheer:!!(game||rm)&&CUES.some(function(c){return c.k!=='l'&&now>=c.t+(game?L.crowd:.45)&&now<=c.t+3.4}),lamps:true,notes:true,you:!!game&&now<7&&((af&4)||still)});
  text(two(st.cur+1)+' '+TXT[st.cur][0],8,4,WH);var tm=game?('0000'+G.score).slice(-5):fmt(st.t);text(tm,248-tm.length*8,4,WH);
  if(game){
    text('DATE',16,199,WH);text('STAFF',128,199,WH);
    var pn=performance.now(),low=G.date<30&&(af&2)?1:0;
    meter(HEART,52,199+low,G.date,RD);meter(NOTE,172,199,G.staff,G.staff<=33?RD:GR);
    if(pn-G.dT<700)text(G.dD>0?'+':'-',108,199,G.dD>0?GR:RD);else if(G.dR>.5)text('+',108,199,GR);else if(G.dR<-L.drain-.4&&(af&2))text('-',108,199,RD);
    if(pn-G.sT<700)text(G.sD>0?'+':'-',228,199,G.sD>0?GR:RD);else if(G.sR>.5)text('+',228,199,GR);else if(G.sR<-.5&&(af&1))text('-',228,199,RD);
    lines=wrap(G.msg,28);left=still?999:Math.floor((pn-G.msgT)/1000*46);
    for(j=0;j<lines.length&&j<3;j++){text(lines[j].slice(0,Math.max(0,left)),16,210+j*9,WH);left-=lines[j].length+1}
  }else{hit(0,0,W,192,toggle);if(!st.on&&((af&4)||still))ctext('PAUSED',100,WH);var pg=page(st);text(TXT[st.cur][1],16,199,GR);lines=wrap(STORY[st.cur][pg.i],28);left=(still||!st.on)?999:Math.floor(pg.since*26);
    for(j=0;j<lines.length&&j<3;j++){text(lines[j].slice(0,Math.max(0,left)),16,209+j*9,WH);left-=lines[j].length+1}
    var key=st.cur+'-'+pg.i;if(key!==lastPage){lastPage=key;live(TXT[st.cur][0]+'. '+STORY[st.cur][pg.i])}}
}

// ================= loop =================
function hx(c){return parseInt(c,16)||0}
function state(){
  var on=cur>=0&&!a.paused,st={on:on,cur:cur,t:cur<0?0:a.currentTime,p1:0,p2:0,tri:0,noi:0,dmc:0};
  if(!on)return st;
  var v=VIZ&&VIZ[two(cur+1)];
  if(!v){st.p1=10;st.p2=(f&4)?6:0;st.tri=(f&3)?1:2;st.noi=(f&1)?6:0;st.dmc=(f%8===0)?1:(f%8===4?2:0);return st}
  var k=Math.floor(a.currentTime*20);
  st.p1=hx(v.p1.charAt(k));st.p2=hx(v.p2.charAt(k));st.tri=hx(v.tri.charAt(k));st.noi=hx(v.noi.charAt(k));st.dmc=hx(v.dmc.charAt(k));
  return st;
}
function render(){
  HIT.length=0;
  if(screen==='title')drawTitle();else if(screen==='stages')drawStages();else if(screen==='credits')drawCredits();else if(screen==='more')drawMore();else if(screen==='records')drawRecords();else if(screen==='merch')drawMerch();else drawPlay(state());
  if(pm){HIT.length=0;drawOverlay()}
  vg.imageSmoothingEnabled=false;vg.globalAlpha=1;vg.globalCompositeOperation='source-over';vg.drawImage(off,0,0,vis.width,vis.height);
  if(!(screen==='merch'&&showQR)){vg.globalCompositeOperation='lighten';if(lite){vg.globalAlpha=.2;vg.drawImage(off,2,0,vis.width,vis.height)}else{vg.globalAlpha=.48;vg.drawImage(off,2,0,vis.width,vis.height);vg.globalAlpha=.26;vg.drawImage(off,-2,0,vis.width,vis.height);vg.drawImage(off,5,0,vis.width,vis.height)}vg.globalAlpha=1;vg.globalCompositeOperation='source-over'}
}
// logic runs at a steady 20 steps a second whatever the display's refresh rate
var last=0,acc=0,frozen=false,drawn=-1,noCap=false,lite=false,tn=[],tnF=-1;
function step(){f++;if(pm&&pm.auto){pm.auto-=50;if(pm.auto<=0){pm.auto=0;pm.items[0][1]()}}if(screen==='play'&&cur>=0){tick(a.currentTime);room(a.currentTime)}}
function loop(ts){if(frozen)return;acc+=Math.min(250,Math.max(0,ts-last));last=ts;var n=0;while(acc>=50){acc-=50;step();n++}
  if(n&&(!still||Math.floor(f/10)!==drawn)){drawn=Math.floor(f/10);render()}requestAnimationFrame(loop)}
// The pad sits under the screen in a tall window and beside it in a wide one, whichever leaves the screen bigger.
// Menus need no pad, so there the screen takes all the room; in a wide window that is the same size, so nothing jumps.
function fit(){var m=$('app'),pad=$('pad'),cs=getComputedStyle(m),vw=m.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight),vh=m.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom)-6,inPlay=screen==='play',full=Math.min(vw,vh*W/H),w,keep;
  m.className='';pad.style.display='';var padH=pad.offsetHeight,wCol=Math.min(vw,(vh-padH-12)*W/H),wSide=Math.min(vh*W/H,vw-146),side=wSide>=wCol;
  if(inPlay){w=side?wSide:wCol;keep=true}else{w=full;keep=side&&wSide>=full-1}
  w=Math.round(Math.max(160,Math.min(w,1040)));var was=lite;lite=w<600;      // a phone-sized picture: no scan lines and barely any bleed
  m.className=(side?'side':'')+(keep?'':' solo')+(playing?' playing':'')+(lite?' lite':'');pad.style.display=keep?'':'none';if(was!==lite)render();
  $('screen').style.width=w+'px';$('screen').style.height=Math.round(w*H/W)+'px'}
window.addEventListener('resize',fit);setTimeout(fit,300);
layout();render();requestAnimationFrame(loop);
window.__shot=function(what){frozen=true;f=64;
  if(what==='title'||what==='cover'){screen='title';titleCard=what==='cover'?0:2;titleT=f-64;noCap=what==='cover'}
  else if(what==='stages'){screen='stages';stageSel=4;SAVE.best[0]={p:800,g:'A'}}
  else if(what==='credits'){screen='credits';credPage=2}
  else if(what==='more'){screen='more';moreSel=1}
  else if(what==='records'){screen='records';recSel=2;SAVE.st.first=1;SAVE.st.ears=1;SAVE.top[0]=4210}
  else if(what==='merch'||what==='qr'){screen='merch';merchSel=1;showQR=what==='qr'}
  else{screen='play';cur=1;mode=what==='listen'?'listen':'game';RUN=null;newGame(false);G.date=58;G.staff=70;G.score=1240;G.msg='RUDY IS WINDING DOWN. SOUNDS LIKE THE END OF HIS SOLO.';G.msgT=-9999;G.talkT=40.2;G.heartT=40.2;cuesFor=1;OW=[{t0:39.6,t1:47,m0:true,m1:false}];CUES=[];
    state=function(){return {on:true,cur:1,t:40.5,p1:12,p2:7,tri:2,noi:8,dmc:0}};if(what==='over'){endGame('owner')}}
  layout();for(var q=0;q<30;q++){f++;render()}};
window.__game={get G(){return G},get CUES(){return CUES},get OW(){return OW},get pm(){return pm},get screen(){return screen},get mode(){return mode},get cur(){return cur},down:down,up:up,get RUN(){return RUN},get RM(){return RM},get SAVE(){return SAVE},get lvl(){return lvl},set lvl(v){lvl=v},get L(){return L},get HIT(){return HIT},a:a,ownerState:ownerState,off:off,get f(){return f}};
})();

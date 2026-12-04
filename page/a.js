var W=256,H=240,off=document.createElement('canvas');off.width=W;off.height=H;
var g=off.getContext('2d',{willReadFrequently:true}),vis=document.getElementById('scene'),vg=vis.getContext('2d');
// ---- colours: all from the console's master palette ----
var K='#000000',BR='#881400',BRH='#A81000',BRS='#503000',NV='#0000BC',BL='#0058F8',W0='#503000',W1='#AC7C00',W2='#FCA044',GR='#00A800',RD='#F83800',WH='#FCFCFC';
var DK='#503000',MB='#AC7C00',SK='#F0D0B0',GD='#F8B800';
var MOOD=['#F878F8','#F8B800','#3CBCFC','#6888FC','#F878F8','#FCA044','#F85898','#58D854','#F83800','#F8B800'];
var BGPAL=[[K,BR,BRS,WH],[K,NV,BL,BRS],[K,W0,W1,W2],[K,GR,BR,WH]];   // 4 background palettes: brick (with white, for snow on it), curtain, wood, festive (green, white and brick red, so the wall can run behind the tree)
var PU='#6844FC';
var SP={sax:{a:DK,b:PU,w:WH,e:1},bass:{a:DK,b:WH,e:1},keys:{a:MB,b:GR},drum:{a:SK,b:RD},gold:{a:GD,b:WH}}; // four sprite palettes of three colours: dark brown/white/violet (bass and sax; their pupils are see-through, over the black stage), brown/green/black, light/red/black, gold/white
function R(x,y,w,h,c){g.fillStyle=c;g.fillRect(x|0,y|0,w,h)}
function disc(cx,cy,r,c){for(var y=-r;y<=r;y++){var w=Math.round(Math.sqrt(r*r-y*y));R(cx-w,cy+y,2*w+1,1,c)}}
// ---- 8x8 text: 5x7 glyphs drawn with doubled vertical strokes ----
var F={A:'0E11111F111111',B:'1E11111E11111E',C:'0E11101010110E',D:'1E11111111111E',E:'1F10101E10101F',F:'1F10101E101010',G:'0E11101711110F',H:'1111111F111111',I:'0E04040404040E',J:'0702020202120C',K:'11121418141211',L:'1010101010101F',M:'111B1515111111',N:'11191513111111',O:'0E11111111110E',P:'1E11111E101010',Q:'0E11111115120D',R:'1E11111E141211',S:'0F10100E01011E',T:'1F040404040404',U:'1111111111110E',V:'11111111110A04',W:'11111115151B11',X:'11110A040A1111',Y:'11110A04040404',Z:'1F01020408101F',
'0':'0E11131519110E','1':'040C040404040E','2':'0E11010204081F','3':'1F02040201110E','4':'02060A121F0202','5':'1F101E0101110E','6':'0608101E11110E','7':'1F010204080808','8':'0E11110E11110E','9':'0E11110F01020C',
'.':'00000000000C0C',',':'000000000C0408',':':'000C0C000C0C00','-':'0000001F000000','/':'00010204081000','+':'0004041F040400','!':'04040404040004','?':'0E110102040004',"'":'0C040800000000','>':'08040201020408','<':'02040810080402'};
function text(s,x,y,c,sc){sc=sc||1;g.fillStyle=c;for(var n=0;n<s.length;n++){var m=F[s.charAt(n)];if(!m)continue;for(var j=0;j<7;j++){var r=parseInt(m.substr(j*2,2),16);for(var i=0;i<5;i++)if(r&(16>>i))g.fillRect(x+n*8*sc+i*sc,y+j*sc,sc===1?2:sc,sc)}}}
function wrap(s,n){var out=[],line='';s.split(' ').forEach(function(w){if((line+' '+w).trim().length>n){out.push(line);line=w}else line=(line+' '+w).trim()});if(line)out.push(line);return out}

// ---- background, drawn once and then forced onto the attribute grid ----
// The console has no red darker than this one, so the wall is darkened the way its games did it: by leaving black in it.
// One pixel in four of every brick is black, and there is no highlight line.
function bricks(x0,y0,w,h){var x,y;R(x0,y0,w,h,BR);
  for(y=y0;y<y0+h;y++)if(y&1)for(x=x0+((x0+(y>>1))&1);x<x0+w;x+=2)R(x,y,1,1,K);
  for(y=y0;y<y0+h;y+=8){R(x0,y+7,w,1,K);for(x=((y>>3)&1)?8:0;x<256;x+=16)if(x>=x0&&x<x0+w)R(x,y,1,8,K)}}
function drape(x){R(x,64,16,80,NV);R(x+2,64,2,80,BL);R(x+10,64,2,80,BL);R(x+6,64,1,80,K);R(x+14,64,1,80,K);R(x,141,16,3,BL)}
function gifts(){   // the tree's pot and the presents: sprites, in red and white
  R(239,142,3,9,W1);R(240,142,1,9,W0);R(235,151,10,9,RD);R(235,151,10,2,WH);R(225,151,8,9,RD);R(228,151,2,9,WH);R(225,155,8,1,WH);R(246,153,8,7,WH);R(249,153,2,7,RD);R(246,156,8,1,RD);
  R(226,149,3,2,WH);R(230,149,3,2,WH);R(229,150,1,1,WH);R(226,148,1,1,WH);R(232,148,1,1,WH);R(247,151,3,2,RD);R(251,151,3,2,RD);R(250,152,1,1,RD);R(247,150,1,1,RD);R(253,150,1,1,RD)}
function backdrop(){
  var x,y,r;R(0,0,W,H,K);
  bricks(0,32,48,16);bricks(208,32,48,16);bricks(0,48,32,16);bricks(224,48,32,16);bricks(0,96,32,64);bricks(224,64,32,16);
  R(0,122,15,38,K);R(1,123,13,37,BRS);R(3,126,9,13,K);R(4,127,7,11,BRS);R(3,143,9,15,K);R(4,144,7,13,BRS);R(11,141,2,2,WH);
  for(x=0;x<256;x++)R(x,20+Math.round(4*Math.abs(Math.sin(x*Math.PI/32))),1,1,GR);            // light string
  // window: a small square one over the kitchen door, dark wooden frame against the night sky
  R(0,64,32,32,BRS);R(2,66,28,28,NV);R(4,80,6,14,K);R(12,76,8,18,K);R(22,84,8,10,K);
  R(6,84,2,2,BL);R(14,82,2,2,BL);R(17,87,2,2,BL);R(24,87,2,2,BL);R(22,69,4,4,BL);R(23,68,2,6,BL);R(21,70,6,2,BL);
  R(2,92,28,2,BL);R(4,91,8,1,BL);R(18,91,9,1,BL);R(15,66,2,28,BRS);R(2,78,28,2,BRS);
  drape(32);drape(208);
  // stage
  R(32,144,192,2,W2);R(32,146,192,12,W1);R(32,158,192,2,W0);for(x=48;x<224;x+=16)R(x,146,1,12,W0);
  // floor
  R(0,160,256,32,W0);for(y=167;y<192;y+=8){R(0,y,256,1,K);for(x=((y>>3)&1)?20:52;x<256;x+=64)R(x,y-7,1,7,K)}
  [40,128,216].forEach(function(cx){R(cx-12,176,24,3,W1);R(cx-12,176,24,1,W2);R(cx-1,179,3,13,K);R(cx-1,172,3,4,W1)});
  // upright piano seen from the side, keyboard towards the player (wood palette). The white keys are a sprite, drawn with the band.
  R(54,100,20,2,W1);R(55,102,18,42,W0);R(55,102,1,42,W1);R(72,102,1,22,W1);R(57,105,1,15,W2);R(60,105,9,1,W1);R(60,118,9,1,W1);R(60,105,1,14,W1);R(68,105,1,14,W1);
  R(55,122,18,1,W1);R(73,126,7,2,W1);R(73,128,2,3,W1);R(78,128,2,13,W0);R(78,128,1,13,W1);R(55,141,25,3,W1);R(60,127,9,1,W1);R(60,137,9,1,W1);R(60,127,1,11,W1);R(68,127,1,11,W1);R(75,142,2,1,W2);
  R(73,115,2,1,W1);R(74,112,1,3,W1);
  R(84,133,9,2,RD);R(88,135,2,8,WH);R(86,143,6,1,WH);
  // double bass: rounded bouts, a waist, f-holes, bridge and tailpiece
  var bx=119,hw=[3,5,6,7,7,6,5,5,5,6,7,8,9,9,9,9,8,6];
  for(r=0;r<hw.length;r++){R(bx-hw[r],126+r,hw[r]*2,1,W1);R(bx-hw[r],126+r,1,1,W2);R(bx+hw[r]-1,126+r,1,1,W0)}
  R(bx-1,118,2,17,W0);R(bx-2,115,4,3,W1);R(bx-3,116,1,1,W1);R(bx+2,116,1,1,W1);
  R(bx-3,120,1,1,W2);R(bx+2,119,1,1,W2);R(bx-3,122,1,1,W2);R(bx+2,121,1,1,W2);
  R(bx-5,135,1,4,K);R(bx+4,135,1,4,K);R(bx-4,134,1,1,K);R(bx+3,134,1,1,K);R(bx-6,139,1,1,K);R(bx+5,139,1,1,K);
  R(bx-2,139,4,1,W2);R(bx,119,1,21,W2);R(bx-1,140,2,3,W0);
  // drum kit: red shells, white heads, white hardware (cymbals are sprites)
  R(155,123,1,21,WH);R(152,143,7,1,WH);R(203,117,1,27,WH);R(200,143,7,1,WH);
  R(160,128,10,4,RD);R(160,128,10,1,WH);R(160,131,10,1,WH);R(165,132,1,12,WH);R(162,143,7,1,WH);
  R(192,130,10,10,RD);R(192,130,10,1,WH);R(192,139,10,1,WH);R(193,140,1,4,WH);R(200,140,1,4,WH);
  disc(180,134,9,RD);
  // tree: the wall runs on behind it
  var tier,q,l,rr;bricks(224,80,32,64);R(224,144,32,16,K);            // the last two courses are left out: the tree stands in a dark recess, down on the floor
  for(r=0;r<56;r++){tier=Math.floor(r/14);q=r%14;var w=Math.min(14,2+Math.floor(q*.8)+tier*2);
    if(q===13){for(x=240-w;x<=240+w;x++)if(((x+tier)&3)<2)R(x,86+r,1,1,GR)}             // ragged skirt under each tier
    else R(240-w,86+r,2*w+1,1,GR);
    if(q>1&&q<12)for(x=240-w+1;x<240+w;x++)if((x*3+r*5)%11===0)R(x,86+r,1,1,K);          // needles
    if(q===12){R(240-w,86+r,2,1,WH);R(240+w-1,86+r,2,1,WH)}}                             // snow on the bough tips
  for(tier=0;tier<4;tier++){l=240-Math.min(14,6+tier*2);rr=240+Math.min(14,9+tier*2);     // a bead garland across each tier
    for(x=l+1;x<rr;x+=2)R(x,86+tier*14+5+Math.round((x-l)/(rr-l)*4),1,1,(x&2)?WH:RD)}
  R(239,141,3,2,K);
  // sign board and text box frame
  R(48,32,160,16,K);R(49,33,2,14,BL);R(205,33,2,14,BL);
  R(0,192,256,48,K);R(2,194,252,44,WH);R(4,196,248,40,K);R(2,194,2,2,K);R(252,194,2,2,K);R(2,236,2,2,K);R(252,236,2,2,K);
}
function hexc(c){return [parseInt(c.substr(1,2),16),parseInt(c.substr(3,2),16),parseInt(c.substr(5,2),16)]}
function nesify(ctx){   // every 16x16 block keeps one palette: three colours plus black
  var im=ctx.getImageData(0,0,W,H),d=im.data,P=BGPAL.map(function(p){return p.map(hexc)}),bx,by,x,y,pi,k,o;
  function near(pal,o){var m=1e9,b=0;for(var k=0;k<4;k++){var q=pal[k],dr=d[o]-q[0],dg=d[o+1]-q[1],db=d[o+2]-q[2],dd=dr*dr+dg*dg+db*db;if(dd<m){m=dd;b=k}}return [m,b]}
  for(by=0;by<H;by+=16)for(bx=0;bx<W;bx+=16){var best=0,be=1e18;
    for(pi=0;pi<4;pi++){var e=0;for(y=by;y<by+16;y++)for(x=bx;x<bx+16;x++)e+=near(P[pi],(y*W+x)*4)[0];if(e<be){be=e;best=pi}}
    for(y=by;y<by+16;y++)for(x=bx;x<bx+16;x++){o=(y*W+x)*4;var q=P[best][near(P[best],o)[1]];d[o]=q[0];d[o+1]=q[1];d[o+2]=q[2]}}
  ctx.putImageData(im,0,0);
}
var bg=document.createElement('canvas');bg.width=W;bg.height=H;
backdrop();try{nesify(g)}catch(e){}bg.getContext('2d').drawImage(off,0,0);
// ---- the street outside, for the title screen. Same rules: snow and bricks never share a block, the lit windows and the
// door are in the wood palette, and the spruce in the yard is in the blue one. ----
function spruceRow(r){var tier=Math.floor(r/18),q=r%18;return {q:q,w:Math.min(22,2+Math.floor(q*.9)+tier*3)}}
var SKY=[[2,16,66],[22,12,78],[38,18,58],[62,12,84],[80,22,72],[108,10,88],[124,20,64],[150,14,80],[168,20,70],[236,18,56]];   // the city behind the club: left, width, top
function dim(x0,y0,w,h,c,half){for(var y=y0;y<y0+h;y++)for(var x=x0;x<x0+w;x++)if(half?(x+y)&1:!((y&1)&&((x+(y>>1))&1)))R(x,y,1,1,c)}   // far things are thinned out with black
function street(){
  var x,y,r,o;R(0,0,W,H,K);
  SKY.forEach(function(b){dim(b[0],b[2],b[1],96-b[2],NV,true)});
  dim(44,52,1,6,NV,true);dim(130,58,8,6,NV,true);dim(175,64,2,6,NV,true);
  dim(198,76,58,100,NV,false);R(198,76,58,1,BL);R(198,76,1,100,BL);                                      // the building next door, behind the yard
  for(y=83;y<170;y+=11)for(x=203;x<252;x+=9)R(x,y,4,6,K);
  bricks(0,96,192,80);R(190,96,2,80,K);
  for(x=0;x<192;x++){y=3+Math.round(1.4*Math.sin(x/9)+Math.sin(x/3.7));R(x,96,1,y,WH);if(x%13===5)R(x,96+y,1,2+(x%3),WH)}   // snow lying along the top of the wall, and icicles
  R(16,112,160,16,K);for(x=18;x<174;x++)R(x,111-((x*5)%7===0?1:0),1,1+((x*5)%7===0?1:0),WH);          // the sign board, snow on its top edge
  [16,128].forEach(function(wx){R(wx,128,48,32,W0);R(wx+1,129,46,30,W1);R(wx+3,131,42,26,W2);            // two lit windows, snow on the sills
    R(wx+23,131,2,26,W0);R(wx+3,143,42,1,W0);R(wx,158,48,2,W1);R(wx-1,160,50,2,WH);R(wx+3,162,20,1,WH)});
  R(80,128,32,48,W0);R(80,128,32,2,W1);R(80,128,1,48,W1);R(111,128,1,48,W1);                             // the door
  R(86,133,20,12,W1);R(87,134,18,10,W2);R(95,134,2,10,W0);R(87,139,18,1,W0);
  R(85,149,9,22,W1);R(86,150,7,20,W0);R(98,149,9,22,W1);R(99,150,7,20,W0);R(107,158,2,3,W2);
  for(x=0;x<80;x++){y=Math.round(1.5+1.5*Math.sin(x/6));R(x,176-y,1,y,WH);R(112+x,176-Math.round(1.5+1.5*Math.sin((x+20)/7)),1,3,WH)}   // drifts against the wall
  R(0,176,256,16,WH);                                                                                    // snow on the ground
  for(x=6;x<256;x+=23)R(x+((x*7)%9),179+((x*5)%10),2,1,K);
  for(r=0;r<72;r++){o=spruceRow(r);                                                                      // the blue spruce in the yard
    if(o.q===17){for(x=224-o.w;x<=224+o.w;x++)if(((x+r)&3)<2)R(x,100+r,1,1,BL)}
    else R(224-o.w,100+r,2*o.w+1,1,BL);
    if(o.q>1&&o.q<16)for(x=224-o.w+1;x<224+o.w;x++)if((x*3+r*5)%7===0)R(x,100+r,1,1,K)}
  R(222,172,5,4,BRS);
  R(0,192,256,48,K);R(2,194,252,44,WH);R(4,196,248,40,K);R(2,194,2,2,K);R(252,194,2,2,K);R(2,236,2,2,K);R(252,236,2,2,K);
}
var bg2=document.createElement('canvas');bg2.width=W;bg2.height=H;
street();try{nesify(g)}catch(e){}bg2.getContext('2d').drawImage(off,0,0);

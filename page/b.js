// ---- sprites: original players, three colours each ----
function hat(x,y,p,t){
  if(t==='cap'){R(x+3,y+1,10,3,p.b);R(x+5,y,7,1,p.b);R(x+12,y+1,3,2,p.b);R(x+14,y+2,2,2,p.b);R(x+2,y+3,12,1,p.b)}
  if(t==='fedora'){R(x+4,y,8,3,p.b);R(x+4,y+2,8,1,K);R(x+1,y+3,14,1,p.b)}
  if(t==='beanie'){R(x+3,y+1,10,3,p.b);R(x+5,y,6,1,p.b);R(x+7,y-1,2,1,p.a)}
  if(t==='antlers'){R(x+3,y,1,3,p.a);R(x+1,y,2,1,p.a);R(x+4,y+1,2,1,p.a);R(x+12,y,1,3,p.a);R(x+13,y,2,1,p.a);R(x+10,y+1,2,1,p.a);R(x+3,y+3,10,1,p.b)}
}
function guy(x,y,p,h,bob,upper){
  var u=y+bob;
  if(!upper){R(x+4,y+20,3,4,p.b);R(x+9,y+20,3,4,p.b);R(x+3,y+23,4,1,p.a);R(x+9,y+23,4,1,p.a)}
  R(x+3,u+12,10,8,p.b);R(x+1,u+13,2,6,p.b);R(x+13,u+13,2,6,p.b);R(x+7,u+12,2,2,p.a);
  R(x+4,u+3,8,9,p.a);R(x+3,u+4,10,7,p.a);
  if(p.e){R(x+5,u+6,2,3,p.w||p.b);R(x+9,u+6,2,3,p.w||p.b);R(x+6,u+7,1,2,K);R(x+10,u+7,1,2,K)}else{R(x+5,u+6,2,3,K);R(x+9,u+6,2,3,K)}
  hat(x,u,p,h);
}

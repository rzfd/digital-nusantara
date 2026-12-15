/* Illustration-backed world. Coordinates are authored against the approved 1152x768 preview, scaled to the original 1536x1024 artwork. */
const artImage=new Image();artImage.src='assets/maps/kampung.webp';const artW=1536,artH=1024,artScale=4/3;
const artHouses=[[690,231],[751,263],[812,293],[595,281],[656,311],[716,341],[817,383],[878,414],[936,444],[833,440],[893,469],[772,407],[405,379],[465,410],[525,441],[296,435],[357,466],[417,496],[906,338],[967,369],[1024,398],[656,466],[717,496],[777,527],[1120,448],[1026,510],[1082,539],[860,588],[916,616],[1140,591],[1006,655],[725,661],[781,693],[862,735],[1147,505],[460,241]];
const artCab=[[649,268],[722,452],[415,452],[1084,485],[880,685]],artOffice=[538,328];
const artPoint=(a,z=0)=>[a[0]*artScale,(a[1]+z)*artScale];
const originalP=p; p=(x,y,z=0)=>{let hi=houses.findIndex(h=>h.x===x&&h.y===y);if(hi>=0)return artPoint(artHouses[hi],z>=1?0:17);let ci=districts.findIndex(h=>h.x===x&&h.y===y);if(ci>=0)return artPoint(artCab[ci],z>=.8?0:8);if(x===office.x&&y===office.y)return artPoint(artOffice,z>=1?0:17);return originalP(x,y,z);};
// Roads follow the illustrated street axes. Build a junction graph and attach endpoints to the closest road segment.
const artRoads=[[[432,178],[1152,539]],[[300,259],[1152,690]],[[145,337],[1000,768]],[[750,177],[162,478]],[[963,285],[391,573]],[[1152,390],[460,752]],[[1152,561],[748,768]]];
const dist2=(a,b)=>(a[0]-b[0])**2+(a[1]-b[1])**2;
function artProject(q,a,b){let dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/(dx*dx+dy*dy)));return {t,q:[a[0]+t*dx,a[1]+t*dy]};}
function artIntersection(a,b,c,d){let x=b[0]-a[0],y=b[1]-a[1],u=d[0]-c[0],v=d[1]-c[1],det=x*v-y*u;if(Math.abs(det)<1e-6)return null;let t=((c[0]-a[0])*v-(c[1]-a[1])*u)/det,k=((c[0]-a[0])*y-(c[1]-a[1])*x)/det;return t>=0&&t<=1&&k>=0&&k<=1?[a[0]+t*x,a[1]+t*y]:null;}
function artRoute(a,b,roads=artRoads){let nodes=[],parts=roads.map(()=>[]),edges=[];function add(q,rs){let n=nodes.findIndex(x=>dist2(x,q)<.01);if(n<0){n=nodes.length;nodes.push(q);edges.push([]);}rs.forEach(r=>parts[r].push(n));return n;}roads.forEach(([x,y],i)=>{add(x,[i]);add(y,[i]);for(let j=0;j<i;j++){let q=artIntersection(x,y,...roads[j]);if(q)add(q,[i,j]);}});function attach(q){let best=roads.map(([a,b],i)=>({...artProject(q,a,b),i})).sort((a,b)=>dist2(a.q,q)-dist2(b.q,q))[0];return add(best.q,[best.i]);}let start=attach(a),end=attach(b);parts.forEach((ns,i)=>{let sorted=[...new Set(ns)].sort((x,y)=>artProject(nodes[x],...roads[i]).t-artProject(nodes[y],...roads[i]).t);for(let j=1;j<sorted.length;j++){let x=sorted[j-1],y=sorted[j],d=Math.sqrt(dist2(nodes[x],nodes[y]));edges[x].push([y,d]);edges[y].push([x,d]);}});let costs=nodes.map(()=>Infinity),prev=[],used=new Set;costs[start]=0;while(used.size<nodes.length){let x=-1;for(let i=0;i<nodes.length;i++)if(!used.has(i)&&(x<0||costs[i]<costs[x]))x=i;if(x<0||!Number.isFinite(costs[x]))break;if(x===end)break;used.add(x);for(let [y,d] of edges[x])if(costs[x]+d<costs[y]){costs[y]=costs[x]+d;prev[y]=x;}}let route=[];if(Number.isFinite(costs[end]))for(let n=end;n!==undefined;n=prev[n]){route.unshift(nodes[n]);if(n===start)break;}return [a,...route,b].map(q=>artPoint(q));}
function artGround(o){if(o===office)return [538,345];let i=houses.indexOf(o);if(i>=0)return [artHouses[i][0],artHouses[i][1]+17];i=districts.indexOf(o);if(i>=0)return [artCab[i][0],artCab[i][1]+8];return artOffice;}
const artRoutes=new Map();pathBetween=(a,b)=>{let x=artGround(a),y=artGround(b),k=x+'|'+y;if(!artRoutes.has(k))artRoutes.set(k,artRoute(x,y));return artRoutes.get(k);};
function coverZoom() { return Math.max(vw / artW, vh / artH); }
function boundCamera(view) {
  const minimum = coverZoom();
  view.z = Math.max(minimum, view.z);
  if (view.z === minimum) {
    view.x = (vw - artW * minimum) / 2;
    view.y = (vh - artH * minimum) / 2;
    return;
  }
  view.x = Math.max(vw - artW * view.z, Math.min(0, view.x));
  view.y = Math.max(vh - artH * view.z, Math.min(0, view.y));
}
zoom = (factor, x = vw / 2, y = vh / 2) => {
  const z = Math.max(coverZoom(), Math.min(Math.max(2.2, coverZoom()), target.z * factor));
  const ratio = z / target.z;
  target.x = x - (x - target.x) * ratio;
  target.y = y - (y - target.y) * ratio;
  target.z = z;
  boundCamera(target);
};
resetCam=()=>{$('location').querySelector('span').innerHTML='<i></i> RT 03 · RW 02';target.z=Math.max(vw/artW,vh/artH);target.x=(vw-artW*target.z)/2;target.y=(vh-artH*target.z)/2;};
focusHouse=i=>{let q=artPoint(artHouses[i]);target.z=Math.max(target.z,1.05,coverZoom()*1.22);target.x=vw*.48-q[0]*target.z;target.y=vh*.46-q[1]*target.z;};
focusRegion=i=>{let q=artPoint(i?[990,575]:[620,385]);target.z=Math.max(target.z,.95,coverZoom()*1.22);target.x=vw*.48-q[0]*target.z;target.y=vh*.46-q[1]*target.z;};
$('resetCam').onclick=resetCam;resetCam();cam={...target};
function artLabel(x,y,t,sub,w=132){c.font='600 13px system-ui';w=Math.max(w,c.measureText(t).width+20);c.fillStyle='#202b2bf5';c.beginPath();c.roundRect(x-w/2,y-42,w,38,6);c.fill();c.fillStyle='#f5f3e9';c.textAlign='center';c.fillText(t,x,y-27);c.font='11px system-ui';c.fillStyle='#d0d8cc';c.fillText(sub,x,y-13);}
function artMarker(x,y,color,txt,sel){if(sel){circle(x,y,15,'#fff4d5b0');}circle(x,y,9,'#fcf7e5');circle(x,y,7,color);if(txt){c.font='bold 11px system-ui';c.textAlign='center';c.textBaseline='middle';c.fillStyle='#fff';c.fillText(txt,x,y);c.textBaseline='alphabetic';}else circle(x,y,2.5,'#fdf8ea');}
// Vehicle sprites are cut from the approved artwork, not flat rotated rectangles.
const artCars=["assets/vehicles/car-0.png", "assets/vehicles/car-1.png", "assets/vehicles/car-2.png", "assets/vehicles/car-3.png"].map(src=>{let im=new Image();im.src=src;return im;});
function artVan(pt,angle,color,alpha=1){
 const down=Math.sin(angle)*Math.cos(angle)>=0;
 const gold=['#d9a85b','#f2c76d'].includes(color),white=color==='#e9ddc2';
 const idx=down?(gold?1:white?3:0):2,im=artCars[idx];
 if(!im.complete||!im.naturalWidth||alpha<=0)return;
 const w=23,h=w*im.naturalHeight/im.naturalWidth;
 c.save();c.globalAlpha=alpha;c.translate(pt[0],pt[1]);
 if(!down&&gold)c.filter='sepia(.55) saturate(1.15)';
 if(!down&&!gold&&!white)c.filter='saturate(.65)';
 c.drawImage(im,-w/2,-h/2,w,h);c.restore();
}
// Left-hand traffic, projected lanes, rounded junctions and arc-length interpolation.
const laneOffset=2.2;
function offsetSegment(a,b,offset=laneOffset){let dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy)||1;return [a.map((v,i)=>v+(i?-dx:dy)/len*offset),b.map((v,i)=>v+(i?-dx:dy)/len*offset)];}
function lerpPoint(a,b,t){return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];}
function lanePath(points,closed=false){
 let seg=[];for(let i=1;i<points.length;i++)if(dist2(points[i-1],points[i])>1)seg.push(offsetSegment(points[i-1],points[i]));
 if(!seg.length)return null;
 const samples=[];const push=q=>{if(!samples.length||dist2(samples.at(-1),q)>.0001)samples.push(q)};
 let first=seg[0][0];if(closed)first=lerpPoint(seg[0][0],seg[0][1],Math.min(.35,12/Math.sqrt(dist2(...seg[0]))));push(first);
 for(let i=0;i<seg.length;i++){
  let [a,b]=seg[i],next=seg[i+1]||(closed?seg[0]:null);if(!next){push(b);break;}
  let end=lerpPoint(b,a,Math.min(.35,12/Math.sqrt(dist2(a,b))));let start=lerpPoint(next[0],next[1],Math.min(.35,12/Math.sqrt(dist2(...next))));push(end);
  let mid=lerpPoint(b,next[0],.5);for(let k=1;k<=12;k++){let t=k/12;push(lerpPoint(lerpPoint(end,mid,t),lerpPoint(mid,start,t),t));}
 }
 let lengths=[0];for(let i=1;i<samples.length;i++)lengths.push(lengths.at(-1)+Math.sqrt(dist2(samples[i-1],samples[i])));return {samples,lengths,total:lengths.at(-1)};
}
function roadSample(path,d){d=Math.max(0,Math.min(path.total,d));let i=1;while(i<path.lengths.length-1&&path.lengths[i]<d)i++;let a=path.samples[i-1],b=path.samples[i],t=(d-path.lengths[i-1])/(path.lengths[i]-path.lengths[i-1]||1);return {pt:artPoint(lerpPoint(a,b,t)),angle:Math.atan2(b[1]-a[1],b[0]-a[0])};}
// Surveyed vehicle centerlines in the 1152 x 768 artwork coordinate system.
const streetSegments = [
  [[435,175], [1030,473]], // northern avenue
  [[548,383], [1033,632]], // central avenue east of the office
  [[146,334], [882,712]], // southern avenue
  [[165,480], [439,333]], // western approach to office junction
  [[550,281], [747,179]], // northern approach to office junction
  [[388,585], [953,291]], // western cross street
  [[469,767], [1151,403]], // bridge and eastern cross street
  [[770,764], [1141,566]], // clinic cross street
  [[1030,473], [1151,541]], // clinic end of northern avenue
  [[301,258], [439,333]], // central avenue west of the office
  [[439,333], [548,383]], // restored office frontage
  [[439,333], [550,281]], // cross street beside the office
];
const streetJunction = (a,b) => artIntersection(...streetSegments[a], ...streetSegments[b]);
function blockCircuit(north, south, west, east) {
  const corners = [streetJunction(north,west), streetJunction(north,east),
    streetJunction(south,east), streetJunction(south,west)];
  return lanePath([...corners, corners[0]], true);
}
const trafficRoutes = [
  blockCircuit(0,1,5,6), blockCircuit(1,2,5,6),
  blockCircuit(1,2,6,7), blockCircuit(0,2,5,6),
];
const traffic=trafficRoutes.flatMap((path,i)=>[0,1].map(j=>({path,d:path.total*(j*.50+i*.071),v:0,base:8.5+(i%3)*1.7,color:['#e9ddc2','#839cac','#d9a85b'][(i+j)%3]})));
let trafficLast=performance.now();
function drawTraffic(){let now=performance.now(),dt=Math.min(.05,Math.max(0,(now-trafficLast)/1000));trafficLast=now;if(paused||modal)dt=0;
 let positions=traffic.map(car=>roadSample(car.path,car.d));
 traffic.forEach((car,i)=>{let pos=positions[i],ahead=roadSample(car.path,(car.d+23)%car.path.total),yielding=positions.some((other,j)=>j!==i&&dist2(ahead.pt,other.pt)<25**2&&dist2(pos.pt,other.pt)<55**2&&(traffic[j].path===car.path||j<i));let goal=yielding?0:car.base;car.v+=Math.max(-18*dt,Math.min(6*dt,goal-car.v));car.d=(car.d+car.v*dt)%car.path.total;});
 traffic.map(car=>({...roadSample(car.path,car.d),color:car.color})).sort((a,b)=>a.pt[1]-b.pt[1]).forEach(car=>artVan(car.pt,car.angle,car.color));
}
const crewPaths=new Map();
function crewRoad(dest){let key=dest===office?'office':dest; if(crewPaths.has(key))return crewPaths.get(key);let points=artRoute([538,378],artGround(dest),streetSegments).slice(1,-1).map(q=>q.map(v=>v/artScale));let path=lanePath(points);crewPaths.set(key,path);return path;}
function drawCrew(){s.jobs.slice(0,s.crew).forEach((j,i)=>{let dest=j.type.startsWith('b2b-')?office:['fiber','support'].includes(j.type)?houses[j.id]:j.type==='server'?office:districts[j.id];if(!dest||dest===office)return;let path=crewRoad(dest);if(!path||path.total<1)return;let f=Math.min(1,Math.max(0,1-j.left/j.dur)),t=Math.min(1,f/.55);let eased=t*t*(3-2*t),q=roadSample(path,eased*path.total);artVan(q.pt,q.angle,'#f2c76d');if(network)artLabel(q.pt[0],q.pt[1]-15,'Teknisi '+(i+1),t<1?'Dalam perjalanan':j.type==='repair'?'Perbaikan':'Bekerja di lokasi',100);});}
function artCable(route,color,dash=[]){line(route,'#182a2b9c',5);line(route,color,2.6,dash);}
let riverLayer;
draw=()=>{if(!artImage.complete||!artImage.naturalWidth)return;c=ctx;c.setTransform(dpr,0,0,dpr,0,0);c.fillStyle='#494b3f';c.fillRect(0,0,vw,vh);boundCamera(target);cam.x+=(target.x-cam.x)*.16;cam.y+=(target.y-cam.y)*.16;cam.z+=(target.z-cam.z)*.16;boundCamera(cam);c.translate(cam.x,cam.y);c.scale(cam.z,cam.z);c.drawImage(artImage,0,0,artW,artH);clickable=[];
 if (!riverLayer) riverLayer = createRiverLayer(artImage);
 riverLayer.draw(c, performance.now());
 const mast = equipmentViews.get('mast');
 if (mast) {
   const [x, y] = artPoint([561, 340]);
   c.drawImage(mast, x - 47, y - 76, 94, 94);
 }
 drawTraffic();
 if(network){districts.forEach((d,i)=>{let b=s.cab[i],fault=s.fault?.zone===i;if(b.status!=='none'){let route=pathBetween(office,d);if(s.backup.includes(i))line(route.map(([x,y])=>[x+5,y+6]),'#70c0e8',2,[5,5]);artCable(route,fault?'#f08a68':b.config?'#7ee5b1':'#f1c16b',fault||b.status==='building'?[7,5]:[]);}});houses.forEach((h,i)=>{let v=s.houses[i];if(v.status!=='none')artCable(pathBetween(districts[h.zone],h),active(i)?'#71d9ac':s.fault?.zone===h.zone?'#e37861':'#e6bb6b',v.status==='building'?[4,5]:[]);});}
 // House markers align with the existing roofs. Both roofs and front doors are hit targets.
 houses.forEach((h,i)=>{let v=s.houses[i],q=artPoint(artHouses[i]),base=artPoint(artHouses[i],18),sel=selected?.type==='house'&&selected.id===i;let color=!available(i)?'#77756c':active(i)?'#27785d':v.status==='active'?'#bb584b':v.status==='building'||v.status==='wired'?'#ac773a':v.survey?'#387d91':'#344d50';artMarker(...q,color,!available(i)?'×':active(i)?'✓':v.status==='active'?'!':v.status==='building'?'…':v.status==='wired'?'↗':v.survey?'•':'',sel);if(sel)artLabel(q[0],q[1]-12,h.name,active(i)?'Online':v.survey?'Disurvei':'Calon pelanggan');let poly=[[-29,14],[0,-1],[29,13],[28,29],[1,42],[-27,27]].map(([dx,dy])=>artPoint([artHouses[i][0]+dx,artHouses[i][1]+dy]));clickable.push({x:q[0],y:q[1],r:12,poly,type:'house',id:i});});
 districts.forEach((district, i) => {
   const [x, y] = artPoint(artCab[i]);
   const cab = s.cab[i], fault = s.fault?.zone === i;
   const selectedCab = selected?.type === 'cab' && selected.id === i;
   const detailed = selectedCab || mode === 'build' || mode === 'config';
   const state = fault ? 'fault' : cab.config ? 'online' : cab.status === 'none' ? 'site' : 'ready';
   const view = equipmentViews.get(state);
   if (view) {
     c.drawImage(view, x - 23, y - 35, 46, 46);
   } else {
     artMarker(x, y, fault ? '#ba6246' : cab.config ? '#287c5f' : '#46585b', cab.config ? '✓' : '+', selectedCab);
   }
   clickable.push({x,y,r:24,type:'cab',id:i});
   if (detailed) {
     const status = !zoneAvailable(i) ? 'RT 04 terkunci' : cab.config ? connected(i)+'/8 port · '+(fault?'Gangguan':'Online') : cab.status==='building'?'Konstruksi':cab.status==='ready'?'Konfigurasi':'Titik distribusi';
     artLabel(x, y-30, district.name, status, 122);
     clickable.push({x,y:y-55,r:24,type:'cab',id:i});
   }
 });
 let o=artPoint(artOffice);artLabel(o[0],o[1]-8,'Kantor Nusantara Net','Uplink '+s.up+' Mbps',195);clickable.push({x:o[0],y:o[1]+8,r:24,type:'biz',id:0});let l=artPoint([1022,598]);artLabel(l[0],l[1],s.expanded?'RT 04 · aktif':'RT 04 · terkunci',s.expanded?'Wilayah ekspansi':'Menu Ekspansi',156);clickable.push({x:l[0],y:l[1]-23,r:26,type:'expand',id:0});
 if(s.server!=='none'){let q=artPoint([602,158]);artLabel(q[0],q[1],'Mini data center',s.server==='building'?'Instalasi':appHealthy()?'Layanan aktif':'Server siap');clickable.push({x:q[0],y:q[1],r:28,type:'service',id:0});}
 drawCrew();
 c.setTransform(dpr,0,0,dpr,0,0);if(s.minute<360||s.minute>1140){c.fillStyle='#152c4928';c.fillRect(0,0,vw,vh);}
};

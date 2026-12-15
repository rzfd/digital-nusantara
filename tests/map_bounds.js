// Independent asphalt survey, in coordinates of the 1152 × 768 reference.
// The restored intersection follows the paved frontage below the office lot.
() => {
  const mask = document.createElement('canvas');
  mask.width = 1152;
  mask.height = 768;
  const ctx = mask.getContext('2d');
  const streets = [
    [[430,173],[595,256],[810,362],[1016,468],[1152,541]],
    [[297,256],[439,331],[541,379],[660,441],[872,549],[1033,632]],
    [[143,333],[301,413],[513,523],[722,630],[882,712]],
    [[158,483],[300,410],[439,334],[548,282],[595,256],[751,177]],
    [[381,588],[512,520],[659,443],[809,366],[957,287]],
    [[463,769],[719,635],[875,553],[985,495],[1028,472],[1060,450],[1152,402]],
    [[764,767],[876,710],[1028,629],[1146,563]],
  ];
  ctx.lineWidth = 21;
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  for (const [start,...points] of streets) {
    ctx.beginPath();
    ctx.moveTo(...start);
    points.forEach(p => ctx.lineTo(...p));
    ctx.stroke();
  }
  const pixels = ctx.getImageData(0,0,1152,768).data;
  // Capture the real renderer's silhouette (all colors and both diagonals).
  const sprite = document.createElement('canvas');
  sprite.width = sprite.height = 40;
  const sc = sprite.getContext('2d');
  const original = c;
  const silhouettes = [[],[]];
  try {
    c = sc;
    for (const [dir,angle] of [-.5,.5].entries()) {
      sc.clearRect(0,0,40,40);
      sc.setTransform(1/artScale,0,0,1/artScale,20,20);
      for (const color of ['#e9ddc2','#839cac','#f2c76d']) artVan([0,0],angle,color);
      sc.resetTransform();
      const rgba = sc.getImageData(0,0,40,40).data;
      for (let i=0;i<1600;i++) {
        if (rgba[4*i+3]>16) silhouettes[dir].push([i%40-20,Math.floor(i/40)-20]);
      }
      if (!silhouettes[dir].length) throw Error('Missing vehicle silhouette');
    }
  } finally { c = original; }
  const paths = [...trafficRoutes,...houses.map(crewRoad),...districts.map(crewRoad)];
  for (const [index,path] of paths.entries()) {
    if (!path) throw Error('No vehicle route '+index);
    for (let d=0;d<=Math.ceil(path.total);d++) {
      const {pt,angle} = roadSample(path,d);
      const x=Math.round(pt[0]/artScale), y=Math.round(pt[1]/artScale);
      for (const [dx,dy] of silhouettes[Number(Math.sin(angle)*Math.cos(angle)>=0)]) {
        if (!(pixels[((y+dy)*1152+x+dx)*4+3]>0)) {
          throw Error('Vehicle outside road on route '+index+' near '+[x+dx,y+dy]);
        }
      }
    }
  }
  return paths.length;
}

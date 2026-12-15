() => {
  const canvas = document.createElement('canvas');
  canvas.width = 1152;
  canvas.height = 768;
  const ctx = canvas.getContext('2d', {willReadFrequently: true});
  ctx.scale(1/artScale, 1/artScale);
  const layer = createRiverLayer(artImage);
  let now = performance.now();
  const paint = () => {
    ctx.clearRect(0, 0, artW, artH);
    layer.draw(ctx, now);
  };
  const sample = () => ctx.getImageData(150,570,85,30).data;
  const transparent = (x,y,w,h) =>
    ctx.getImageData(x,y,w,h).data.every((alpha,i) => i%4 !== 3 || alpha === 0);
  paint();
  const before = sample();
  for (let i=0; i<15; i++) {
    now += 65;
    paint();
  }
  const moving = sample();
  const changed = moving.reduce((count,v,i) => count + (i%4 !== 3 && Math.abs(v-before[i])>4), 0);
  const wasPaused = paused;
  try {
    paused = true;
    now += 100;
    paint();
    return changed>100 && sample().every((v,i) => v===moving[i]) &&
      transparent(540,728,8,4) && transparent(310,545,12,8);
  } finally {
    paused = wasPaused;
  }
}

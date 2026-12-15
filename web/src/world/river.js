// The artwork supplies both the water texture and its shoreline. Sampling only
// cool river pixels keeps warm stones, vegetation and the bridge stationary.
function createRiverLayer(image) {
  const left = 0, top = 400, width = 760, height = 368;
  function surface() {
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    return canvas.getContext('2d');
  }
  const source = surface(), mask = surface(), flow = surface();
  source.drawImage(image, left*artScale, top*artScale, width*artScale, height*artScale,
    0, 0, width, height);
  const shoreline = source.getImageData(0, 0, width, height);
  for (let i = 0; i < shoreline.data.length; i += 4) {
    const r = shoreline.data[i], g = shoreline.data[i+1], b = shoreline.data[i+2];
    const x = (i/4)%width, y = Math.floor(i/4/width);
    const water = Math.min(g-r-9, b-r-5, g-b+12);
    const bridgeDistance = Math.abs(y + top - (1017 - .532*x));
    shoreline.data[i+3] = y > .46*x-4 && bridgeDistance > 15
      ? Math.max(0, Math.min(255, water*18)) : 0;
  }
  mask.putImageData(shoreline, 0, 0);
  source.globalCompositeOperation = 'destination-in';
  source.drawImage(mask.canvas, 0, 0);

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let elapsed = 0, previousTime = performance.now(), lastPaint = -1;
  function draw(ctx, now) {
    const dt = Math.max(0, Math.min(100, now-previousTime));
    previousTime = now;
    if (reduced.matches) return;
    if (!paused && !modal) elapsed += dt/1000;
    const bottom = (vh-cam.y)/cam.z/artScale;
    if (bottom < top || -cam.x/cam.z/artScale > width) return;

    if (lastPaint < 0 || elapsed-lastPaint >= 1/24) {
      lastPaint = elapsed;
      flow.globalCompositeOperation = 'source-over';
      flow.clearRect(0, 0, width, height);
      // Displace narrow bands of the original painted ripples. Two traveling
      // waves at different wavelengths avoid a rigid, sliding sheet of water.
      for (let y=0; y<height; y+=3) {
        const dx = 3.4*Math.sin(y*.072-elapsed*2.1) + 1.8*Math.sin(y*.16-elapsed*1.25);
        const dy = 1.2*Math.sin(y*.10-elapsed*1.65);
        flow.drawImage(source.canvas, 0, Math.max(0,y+dy), width, 3, dx, y, width, 3);
      }
      flow.lineWidth = .85;
      for (let i=0; i<190; i++) {
        const x = (i*173.7 + elapsed*(3+i%5)) % width;
        const y = (i*81.3 + elapsed*1.1) % height;
        const light = Math.max(0, Math.sin(i*2.4 + elapsed*1.7));
        if (light < .2) continue;
        flow.strokeStyle = 'rgba(203,239,223,' + light*.42 + ')';
        flow.beginPath();
        flow.moveTo(x,y);
        flow.quadraticCurveTo(x+3,y-.5,x+5+(i%7),y+1);
        flow.stroke();
      }
      flow.globalCompositeOperation = 'destination-in';
      flow.drawImage(mask.canvas, 0, 0);
    }
    ctx.drawImage(flow.canvas, left*artScale, top*artScale, width*artScale, height*artScale);
  }
  return {draw};
}

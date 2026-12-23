// Orthographic sphere. Cache the visible hemisphere and the print grain;
// rotate the sampling coordinates, keeping the light fixed to the page.
async function mountMoon() {
  const button = document.querySelector('.moon');
  const canvas = button.querySelector('canvas');
  const context = canvas.getContext('2d');
  const map = new Image();
  map.src = 'static/moon.jpg';
  await map.decode();
  const buffer = document.createElement('canvas');
  const w = buffer.width = map.naturalWidth;
  const h = buffer.height = map.naturalHeight;
  const source = buffer.getContext('2d');
  source.drawImage(map, 0, 0);
  const pixels = source.getImageData(0, 0, w, h).data;
  const size = canvas.width = canvas.height = innerWidth < 760 ? 384 : 576;
  const frame = context.createImageData(size, size);
  const plane = new Uint32Array(frame.data.buffer);
  const depth = new Float32Array(plane.length);
  const grain = new Float32Array(plane.length);
  let seed = 1031;
  function random() {
    seed = Math.imul(1664525, seed) + 1013904223 | 0;
    return (seed >>> 0) / 4294967296;
  }
  for (let i = 0; i < plane.length; i++) {
    const x = (i % size + .5) * 2 / size - 1;
    const y = (Math.floor(i / size) + .5) * 2 / size - 1;
    const z = depth[i] = Math.sqrt(Math.max(0, 1 - x*x - y*y));
    const light = Math.max(0, .68*z - .62*x - .23*y);
    grain[i] = 130*light - 50 + (random()+random()-1)*80 - random()*255;
  }
  let yaw = 0, pitch = 0, speed = 0, drag, pending, last;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  function draw() {
    const c = Math.cos(pitch), s = Math.sin(pitch);
    for (let i = 0; i < depth.length; i++) {
      const z = depth[i];
      if (!z) continue;
      const x = (i % size + .5) * 2 / size - 1;
      const y = (Math.floor(i / size) + .5) * 2 / size - 1;
      const u = .5 + (Math.atan2(x, c*z + s*y) - yaw) / (2*Math.PI);
      const v = .5 + Math.asin(Math.min(1, Math.max(-1, c*y - s*z))) / Math.PI;
      const col = Math.floor((u - Math.floor(u))*w);
      const row = Math.min(h-1, Math.floor(v*h));
      const tone = (pixels[(row*w + col)*4] - 75)*2.5 + grain[i];
      plane[i] = tone < 0 ? 0xff191c1a : 0xfff0f8fa;
    }
    context.putImageData(frame, 0, 0);
  }
  function tick(now) {
    pending = null;
    const dt = Math.min(48, Math.max(0, now-last));
    last = now;
    if (!drag && !reduced.matches && Math.abs(speed) > .00005) {
      yaw += speed * dt;
      speed *= Math.exp(-dt/420);
      pending = requestAnimationFrame(tick);
    }
    draw();
  }
  function update() {
    if (!pending) {
      last = performance.now();
      pending = requestAnimationFrame(tick);
    }
  }
  function spin() {
    yaw += .25;
    speed = .005;
    update();
  }
  button.onpointerdown = e => {
    if (!e.isPrimary || e.button !== 0) return;
    button.setPointerCapture(e.pointerId);
    speed = 0;
    drag = {x:e.clientX, y:e.clientY, time:e.timeStamp, id:e.pointerId, distance:0};
  };
  button.onpointermove = e => {
    if (drag?.id !== e.pointerId) return;
    const dx = e.clientX-drag.x, dy = e.clientY-drag.y;
    const scale = 3/button.offsetWidth;
    drag.distance += Math.hypot(dx,dy);
    yaw += dx*scale;
    pitch += dy*scale;
    if (dx) speed = Math.max(-.015, Math.min(.015, dx*scale/Math.max(8,e.timeStamp-drag.time)));
    Object.assign(drag,{x:e.clientX,y:e.clientY,time:e.timeStamp});
    update();
  };
  button.onpointerup = e => {
    if (drag?.id !== e.pointerId) return;
    const tap = drag.distance < 4;
    if (e.timeStamp-drag.time > 90) speed = 0;
    drag = null;
    if (tap) spin(); else update();
  };
  button.onlostpointercapture = e => {
    if (drag?.id === e.pointerId) { drag = null; speed = 0; }
  };
  button.onclick = e => { if (e.detail === 0) spin(); };
  button.onkeydown = e => {
    if (!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home'].includes(e.key)) return;
    e.preventDefault();
    speed = 0;
    if (e.key === 'Home') yaw = pitch = 0;
    if (e.key === 'ArrowLeft') yaw -= .22;
    if (e.key === 'ArrowRight') yaw += .22;
    if (e.key === 'ArrowUp') pitch -= .22;
    if (e.key === 'ArrowDown') pitch += .22;
    update();
  };
  draw();
  button.hidden = false;
}
mountMoon().catch(() => {}); // The illustrated SVG stays visible without canvas.

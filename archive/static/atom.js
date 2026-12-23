// Use the same ellipse and viewBox as orbit.svg, rotating about the Moon.
(() => {
  const dot = document.querySelector('.electron');
  const orbit = dot.parentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const tau = 2*Math.PI, tilt = -24*Math.PI/180;
  const c = Math.cos(tilt), s = Math.sin(tilt);
  const start = Math.acos(220/287);
  let phase = start, frame, drag;

  function place(angle) {
    phase = angle;
    const u = 287*Math.cos(angle), v = 68*Math.sin(angle);
    dot.style.left = `${50 + (u*c - v*s)/5.6}%`;
    dot.style.top = `${50 + (u*s + v*c)/4.4}%`;
    dot.style.zIndex = v < 0 && !orbit.querySelector('.moon').hidden ? 0 : 3;
  }

  function angleAt(e) {
    const rect = orbit.getBoundingClientRect();
    const x = (e.clientX-rect.left)*560/rect.width - 280;
    const y = (e.clientY-rect.top)*440/rect.height - 220;
    return Math.atan2((y*c-x*s)/68, (x*c+y*s)/287);
  }

  // Never leave the handle parked behind the Moon.
  function coast(distance, duration) {
    cancelAnimationFrame(frame);
    const origin = phase, time = performance.now();
    const direction = Math.sign(distance) || 1;
    let end = phase + distance;
    while (Math.sin(end) < 0 && Math.abs(Math.cos(end)) < .67) {
      end += direction*.04;
    }
    if (reduced.matches || end === phase) return place(end);
    function step(now) {
      const t = Math.max(0, Math.min(1, (now-time)/duration));
      place(origin + (end-origin)*(1-(1-t)**2));
      if (t < 1) frame = requestAnimationFrame(step);
    }
    frame = requestAnimationFrame(step);
  }

  function spin() {
    coast(reduced.matches ? .65 : tau+.65, 1650);
  }
  dot.onpointerdown = e => {
    if (e.button !== 0 || !e.isPrimary) return;
    cancelAnimationFrame(frame);
    dot.setPointerCapture(e.pointerId);
    drag = {id:e.pointerId, angle:angleAt(e), time:e.timeStamp, travel:0, velocity:0};
  };
  dot.onpointermove = e => {
    if (e.pointerId !== drag?.id) return;
    const angle = angleAt(e);
    const delta = Math.atan2(Math.sin(angle-drag.angle), Math.cos(angle-drag.angle));
    drag.travel += Math.abs(delta);
    drag.velocity = .4*drag.velocity + .6*delta/Math.max(8,e.timeStamp-drag.time);
    drag.angle = angle;
    drag.time = e.timeStamp;
    place(phase+delta);
  };
  dot.onpointerup = e => {
    if (e.pointerId !== drag?.id) return;
    const {travel, velocity, time} = drag;
    drag = null;
    if (travel < .035) return spin();
    const speed = reduced.matches || e.timeStamp-time > 90 ? 0 : Math.max(-.02,Math.min(.02,velocity));
    const duration = 360+Math.abs(speed)*62000;
    coast(speed*duration/2,duration);
  };
  dot.onlostpointercapture = e => {
    if (drag?.id === e.pointerId) { drag = null; coast(0,250); }
  };
  dot.onclick = e => { if (e.detail === 0) spin(); };
  dot.onkeydown = e => {
    if (e.key === 'Home') { cancelAnimationFrame(frame); place(start); return; }
    const direction = {ArrowLeft:1,ArrowDown:1,ArrowRight:-1,ArrowUp:-1}[e.key];
    if (!direction) return;
    e.preventDefault();
    coast(direction*.28,180);
  };
  place(start);
  dot.disabled = false;
})();

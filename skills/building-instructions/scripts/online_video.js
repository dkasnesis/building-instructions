// Paste into the page of an online video (YouTube). It only looks: it holds the video paused and draws moments of it on a canvas for a screenshot.
// First: await holdVideo(SECONDS)   the length of the real video, so an advert is not mistaken for it
// Then:  await moments([2,20,38], 4, 320)            contact sheet of these seconds (columns, width of each)
//        await zoom([[42.4,.5,.55,.42]], 2, 620)     [second, left, top, width], the last three as 0-1 of the picture
//        await changes(0, 360, 1)                    where the picture changes, as still stretches; call again from the second it returns
window.realVideo = () => { const p = document.getElementById('movie_player'), v = document.querySelector('video'); return !!v && !(p && p.classList.contains('ad-showing')) && Math.abs(v.duration - window.realLength) < 3 };
window.holdVideo = async s => { window.realLength = s; clearInterval(window.holder); window.holder = setInterval(() => { const v = document.querySelector('video'); if (v) { v.muted = true; if (realVideo()) v.pause() } }, 200);
  const t = Date.now(); while (!realVideo() && Date.now() - t < 25000) await new Promise(r => setTimeout(r, 300)); document.getElementById('movie_player')?.setPlaybackQualityRange?.('hd1080', 'hd1080');
  const v = document.querySelector('video'); return { ready: realVideo(), length: v?.duration, width: v?.videoWidth } };
window.goTo = async (t, wait = 150) => { const v = document.querySelector('video'); await new Promise(r => { const to = setTimeout(r, 2500); v.addEventListener('seeked', () => { clearTimeout(to); r() }, { once: true }); v.currentTime = t }); await new Promise(r => setTimeout(r, wait)) };
window.zoom = async (L, cols = 2, cw = 620, ch = Math.round(cw * 9 / 16)) => { if (!realVideo()) return 'ADVERT OR OTHER VIDEO - hold again'; const v = document.querySelector('video'); const c = document.getElementById('looksheet') || document.createElement('canvas');
  c.id = 'looksheet'; c.width = cols * cw; c.height = Math.ceil(L.length / cols) * ch; c.style.cssText = 'position:fixed;left:0;top:0;z-index:999999;background:#000'; document.body.appendChild(c); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high';
  for (const [i, [t, x0 = 0, y0 = 0, w = 1]] of L.entries()) { await goTo(t); const W = v.videoWidth * w, H = W * ch / cw, x = i % cols * cw, y = Math.floor(i / cols) * ch; g.drawImage(v, v.videoWidth * x0, v.videoHeight * y0, W, H, x, y, cw, ch);
    g.strokeStyle = '#f0f'; g.strokeRect(x, y, cw, ch); g.fillStyle = '#f0f'; g.font = 'bold 15px Arial'; g.fillText(t + ' s', x + cw - 70, y + ch - 6) } return { shown: L.length, size: [c.width, c.height] } };
window.moments = (T, cols = 4, cw = 320) => zoom(T.map(t => [t]), cols, cw);
window.changes = async (a, b, st = 1) => { const c = document.createElement('canvas'); c.width = 96; c.height = 54; const g = c.getContext('2d', { willReadFrequently: true }), v = document.querySelector('video'), T = Date.now(); let last = null, from = a, out = [], t = a;
  for (; t < b; t += st) { if (!realVideo()) return 'ADVERT OR OTHER VIDEO - hold again'; if (Date.now() - T > 22000) break; await goTo(t, 30); g.drawImage(v, 0, 0, 96, 54); const d = g.getImageData(0, 0, 96, 54).data, now = []; for (let i = 1; i < d.length; i += 4) now.push(d[i]);
    if (last && now.reduce((n, x, i) => n + (Math.abs(x - last[i]) > 25), 0) > 6) { out.push(from + '-' + (t - st)); from = t } last = now } out.push(from + '-' + (t - st)); return { nextSecond: t, still: out.join('  ') } };
'ready';

/**
 * Offscreen Electron snapshot & layout-calibration helper powered by seek2mp4's bundled Electron runtime.
 *
 * Replaces Playwright for static still captures that require either:
 *   - `canvas-frames`: multi-timestamp canvas frame extraction (preview sheets & video covers),
 *   - `html-image`: full-page HTML-to-JPEG/PNG capture (e.g. shared/cover_builder.py) and
 *     2x Retina PNG export with DOM layout measurement (shared/taiwan_uni_poster).
 *
 * Uses Electron OSR `'paint'` events directly (never `capturePage()`, which stalls on Electron 45 OSR).
 * Invoked by `shared/seek2mp4_renderer.py` with `SEEK2MP4_SNAPSHOT_JOB=<json path>`.
 */

'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { app, BrowserWindow } = require('electron');

const jobPath = process.env.SEEK2MP4_SNAPSHOT_JOB;
if (!jobPath || !fs.existsSync(jobPath)) {
  console.error('Missing SEEK2MP4_SNAPSHOT_JOB file.');
  process.exit(2);
}

const job = JSON.parse(fs.readFileSync(jobPath, 'utf8'));
const scale = Math.max(1, Number(job.scale || 1));

if (job.userDataDir) {
  fs.mkdirSync(job.userDataDir, { recursive: true });
  app.setPath('userData', job.userDataDir);
}

app.commandLine.appendSwitch('no-sandbox');
app.commandLine.appendSwitch('force-color-profile', 'srgb');
app.commandLine.appendSwitch('disable-lcd-text');
app.commandLine.appendSwitch('disable-extensions');
app.commandLine.appendSwitch('disable-background-timer-throttling');
app.commandLine.appendSwitch('force-device-scale-factor', '1');

if (job.disableGpu) {
  app.disableHardwareAcceleration();
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function toUrl(htmlPath, query) {
  const base = pathToFileURL(path.resolve(htmlPath)).href;
  if (!query) return base;
  const cleaned = String(query).replace(/^\?/, '');
  return cleaned ? `${base}?${cleaned}` : base;
}

function createOffscreenWindow(width, height, zoomScale = 1) {
  const physW = Math.round(width * zoomScale);
  const physH = Math.round(height * zoomScale);
  const win = new BrowserWindow({
    width: physW,
    height: physH,
    useContentSize: true,
    enableLargerThanScreen: true,
    frame: false,
    show: false,
    backgroundColor: job.backgroundColor || '#000000',
    webPreferences: {
      offscreen: true,
      contextIsolation: false,
      nodeIntegration: false,
      sandbox: false,
      backgroundThrottling: false,
      webSecurity: false,
      zoomFactor: zoomScale,
    },
  });
  win.setContentSize(physW, physH);
  win.webContents.setZoomFactor(zoomScale);
  win.webContents.setFrameRate(60);

  const tracker = {
    lastImage: null,
    paintCount: 0,
    waiters: [],
  };
  win.webContents.on('paint', (_event, _dirty, image) => {
    if (!image) return;
    const sz = image.getSize();
    if (sz.width <= 0 || sz.height <= 0) return;
    tracker.lastImage = image;
    tracker.paintCount++;
    const list = tracker.waiters.splice(0, tracker.waiters.length);
    for (const resolve of list) resolve(image);
  });

  return { win, tracker };
}

async function waitPageSettled(win, settleMs = 150) {
  await win.webContents.executeJavaScript(`
    (async () => {
      if (document.fonts && document.fonts.ready) {
        await Promise.race([
          document.fonts.ready,
          new Promise(r => setTimeout(r, 8000))
        ]);
      }
      const imgs = Array.from(document.images || []);
      await Promise.all(imgs.map(img => {
        if (img.complete && img.naturalWidth > 0) return img.decode ? img.decode().catch(() => {}) : Promise.resolve();
        return new Promise(resolve => {
          const done = () => resolve();
          img.addEventListener('load', done, { once: true });
          img.addEventListener('error', done, { once: true });
          setTimeout(done, 5000);
        });
      }));
      if (typeof window.waitAssetsReady === 'function') {
        await window.waitAssetsReady();
      } else if (window.ready && typeof window.ready.then === 'function') {
        await window.ready;
      }
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      return true;
    })()
  `);
  if (settleMs > 0) {
    await sleep(settleMs);
  }
}

async function capturePaintedImage(win, tracker, expectedW, expectedH) {
  const waitFreshPaint = (timeoutMs) => new Promise((resolve) => {
    let settled = false;
    const onDone = (img) => {
      if (settled) return;
      settled = true;
      clearTimeout(tid);
      resolve(img);
    };
    tracker.waiters.push(onDone);
    const tid = setTimeout(() => {
      const idx = tracker.waiters.indexOf(onDone);
      if (idx >= 0) tracker.waiters.splice(idx, 1);
      onDone(tracker.lastImage);
    }, timeoutMs);
  });

  // Trigger a clean compositor repaint after fonts/images settle.
  const nextPaint = waitFreshPaint(1200);
  win.webContents.invalidate();
  await win.webContents.executeJavaScript(`
    (() => {
      const el = document.documentElement;
      const prev = el.style.opacity;
      el.style.opacity = '0.9999';
      void el.offsetHeight;
      el.style.opacity = prev;
      return true;
    })()
  `).catch(() => {});

  let img = await nextPaint;
  if (!img) img = tracker.lastImage;
  if (!img) {
    throw new Error('Offscreen Electron window produced no paint frame.');
  }

  const sz = img.getSize();
  if (sz.width > expectedW || sz.height > expectedH) {
    img = img.crop({
      x: 0,
      y: 0,
      width: Math.min(expectedW, sz.width),
      height: Math.min(expectedH, sz.height),
    });
  }
  return img;
}

async function runCanvasFrames() {
  const { win, tracker } = createOffscreenWindow(job.width, job.height);
  try {
    await win.loadURL(toUrl(job.htmlPath, job.query));
    await waitPageSettled(win, Number(job.settleMs ?? 150));

    const canvasId = job.canvasId || 'board';
    const quality = Number(job.quality ?? 0.95);
    const outFiles = [];

    for (let idx = 0; idx < job.frames.length; idx++) {
      const item = job.frames[idx];
      const tVal = item.t === null || item.t === undefined ? null : Number(item.t);
      const b64 = await win.webContents.executeJavaScript(`
        (async () => {
          const t = ${JSON.stringify(tVal)};
          if (t === null) {
            if (typeof window.drawCover === 'function') await window.drawCover();
            else if (typeof window.renderCoverPoster === 'function') await window.renderCoverPoster();
            else if (typeof window.seek === 'function') await window.seek(0);
          } else {
            if (typeof window.setFrameTime === 'function') await window.setFrameTime(t);
            else if (typeof window.seek === 'function') await window.seek(t);
          }
          const cv = document.getElementById(${JSON.stringify(canvasId)}) || document.querySelector('canvas');
          if (!cv) return null;
          return cv.toDataURL('image/jpeg', ${quality}).split(',')[1];
        })()
      `);
      const outPath = path.resolve(item.output);
      fs.mkdirSync(path.dirname(outPath), { recursive: true });
      if (b64) {
        fs.writeFileSync(outPath, Buffer.from(b64, 'base64'));
      } else {
        const img = await capturePaintedImage(win, tracker, Math.round(job.width * scale), Math.round(job.height * scale));
        fs.writeFileSync(outPath, img.toJPEG(Math.round(quality * 100)));
      }
      outFiles.push(outPath);
    }
    return { ok: true, outputs: outFiles };
  } finally {
    win.destroy();
  }
}

async function runHtmlImage() {
  const { win, tracker } = createOffscreenWindow(job.width, job.height, scale);
  try {
    await win.loadURL(toUrl(job.htmlPath, job.query));
    if (scale !== 1) {
      win.webContents.setZoomFactor(scale);
    }
    await waitPageSettled(win, Number(job.settleMs ?? 200));

    let evalResult = null;
    if (job.measureScript) {
      evalResult = await win.webContents.executeJavaScript(`(${job.measureScript})()`);
    }

    if (job.output) {
      const expectedW = Math.round(job.width * scale);
      const expectedH = Math.round(job.height * scale);
      const img = await capturePaintedImage(win, tracker, expectedW, expectedH);
      const outPath = path.resolve(job.output);
      fs.mkdirSync(path.dirname(outPath), { recursive: true });
      const fmt = String(job.format || (outPath.toLowerCase().endsWith('.png') ? 'png' : 'jpeg')).toLowerCase();
      if (fmt === 'png') {
        fs.writeFileSync(outPath, img.toPNG());
      } else {
        const q = Math.max(1, Math.min(100, Number(job.quality ?? 95)));
        fs.writeFileSync(outPath, img.toJPEG(q));
      }
      const sz = img.getSize();
      return { ok: true, output: outPath, pixelWidth: sz.width, pixelHeight: sz.height, metrics: evalResult };
    }
    return { ok: true, metrics: evalResult };
  } finally {
    win.destroy();
  }
}

app.whenReady().then(async () => {
  try {
    let result;
    if (job.mode === 'canvas-frames') {
      result = await runCanvasFrames();
    } else if (job.mode === 'html-image') {
      result = await runHtmlImage();
    } else {
      throw new Error(`Unsupported snapshot mode: ${job.mode}`);
    }
    if (job.resultPath) {
      fs.writeFileSync(job.resultPath, JSON.stringify(result, null, 2), 'utf8');
    } else {
      process.stdout.write(JSON.stringify(result) + '\n');
    }
    app.exit(0);
  } catch (err) {
    console.error(err && err.stack ? err.stack : String(err));
    app.exit(1);
  }
});

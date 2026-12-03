import { api } from '../api.js';
import { renderComparisonViewer } from '../components/comparisonViewer.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

export function renderOopLab(container) {
  const { activeImage } = store.get();
  if (!activeImage) return;

  let clickCoords = {
    x: Math.min(80, activeImage.width - 1),
    y: Math.min(80, activeImage.height - 1),
  };
  let pipeline = [
    { type: 'grayscale', label: 'GrayscaleFilter()', params: {} },
    { type: 'threshold', label: 'ThresholdFilter(t=127)', params: { threshold: 127 } },
  ];

  container.innerHTML = `
    <section class="lab-header">
      <div>
        <div class="lab-eyebrow">Lab 1 • Python & Object-Oriented Programming</div>
        <h1 class="lab-title">NumPy Array Inspector & OOP Filter Pipeline</h1>
        <p class="lab-subtitle">
          Click any pixel to inspect its real NumPy [y, x] coordinates, RGB vs. OpenCV BGR channel ordering, and compose
          polymorphic ImageFilter subclasses executed by FastAPI.
        </p>
      </div>
    </section>

    <div class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">1. Live NumPy Pixel Inspector</h2>
            <div class="card-caption">Click anywhere on the image canvas</div>
          </div>
          <div id="oop-swatch" class="swatch-box"></div>
        </div>
        <canvas id="oop-inspect-canvas" class="interactive-canvas"></canvas>
        <div id="oop-pixel-readout" class="metrics-strip" style="margin-top:14px;margin-bottom:0;"></div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">2. OOP Filter Pipeline (ImageFilter ABC)</h2>
            <div class="card-caption">Polymorphic .apply() execution order</div>
          </div>
          <button type="button" id="oop-clear-btn" class="btn btn-sm">Clear Pipeline</button>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px;">
          <button type="button" class="btn btn-sm btn-soft" data-add-filter="grayscale">+ GrayscaleFilter()</button>
          <button type="button" class="btn btn-sm btn-soft" data-add-filter="invert">+ InvertFilter()</button>
          <button type="button" class="btn btn-sm btn-soft" data-add-filter="threshold">+ ThresholdFilter(127)</button>
          <button type="button" class="btn btn-sm btn-soft" data-add-filter="rotate">+ RotateFilter(90°)</button>
          <button type="button" class="btn btn-sm btn-soft" data-add-filter="quantize">+ QuantizeFilter(4-bit)</button>
        </div>
        <div id="oop-pills" class="pill-list"></div>
        <div id="oop-trace" class="card-caption mono" style="background:var(--bg-subtle);padding:10px;border-radius:8px;line-height:1.6;"></div>
      </div>
    </div>

    <div id="oop-viewer"></div>
  `;

  const canvas = container.querySelector('#oop-inspect-canvas');
  const ctx = canvas.getContext('2d');
  const imgObj = new Image();
  imgObj.onload = () => {
    canvas.width = imgObj.naturalWidth;
    canvas.height = imgObj.naturalHeight;
    drawInspectorCanvas();
  };
  imgObj.src = activeImage.preview_base64;

  function drawInspectorCanvas() {
    if (!imgObj.complete) return;
    ctx.drawImage(imgObj, 0, 0);
    ctx.strokeStyle = '#EC4899';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(clickCoords.x, clickCoords.y, 7, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(clickCoords.x - 12, clickCoords.y);
    ctx.lineTo(clickCoords.x + 12, clickCoords.y);
    ctx.moveTo(clickCoords.x, clickCoords.y - 12);
    ctx.lineTo(clickCoords.x, clickCoords.y + 12);
    ctx.stroke();
  }

  async function inspectCurrentPixel() {
    try {
      const res = await api.post('/labs/oop/inspect', {
        image_id: activeImage.image_id,
        x: clickCoords.x,
        y: clickCoords.y,
      });
      container.querySelector('#oop-swatch').style.background = res.hex_color;
      container.querySelector('#oop-pixel-readout').innerHTML = `
        <div class="metric-card accent"><div class="metric-label">Index [y, x]</div><div class="metric-value mono">[${res.coords[0]}, ${res.coords[1]}]</div></div>
        <div class="metric-card accent"><div class="metric-label">RGB</div><div class="metric-value mono">[${res.rgb.join(', ')}]</div></div>
        <div class="metric-card accent"><div class="metric-label">OpenCV BGR</div><div class="metric-value mono">[${res.bgr.join(', ')}]</div></div>
        <div class="metric-card success"><div class="metric-label">Shape / Dtype</div><div class="metric-value mono">${res.shape.join('×')} · ${res.dtype}</div></div>
      `;
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  async function runPipeline() {
    const pillsEl = container.querySelector('#oop-pills');
    if (pipeline.length === 0) {
      pillsEl.innerHTML = `<span class="card-caption">Pipeline is empty — add filters using the buttons above.</span>`;
    } else {
      pillsEl.innerHTML = pipeline
        .map(
          (p, i) => `
          <span class="filter-pill">${p.label} <button type="button" data-rm="${i}" aria-label="Remove ${p.label}">×</button></span>
        `
        )
        .join('');
      pillsEl.querySelectorAll('[data-rm]').forEach((btn) => {
        btn.addEventListener('click', () => {
          pipeline.splice(Number(btn.dataset.rm), 1);
          runPipeline();
        });
      });
    }

    try {
      const res = await api.post('/labs/oop/pipeline', {
        image_id: activeImage.image_id,
        steps: pipeline.map((p) => ({ type: p.type, params: p.params })),
      });
      const traceEl = container.querySelector('#oop-trace');
      traceEl.innerHTML =
        res.trace.length === 0
          ? 'No filters applied — output matches original RGB array.'
          : res.trace
              .map((t) => `Step ${t.step}: ${t.call_repr}.apply() → shape (${t.shape.join(', ')}) [${t.dtype}]`)
              .join('<br/>');

      renderComparisonViewer(container.querySelector('#oop-viewer'), {
        originalSrc: res.original_image,
        processedSrc: res.processed_image,
        originalLabel: 'Original Input',
        processedLabel: 'OOP Pipeline Output',
        downloadFilename: 'pinkvision_oop_pipeline.png',
      });

      store.set({
        lastProcessedImage: res.processed_image,
        lastProcessedFilename: 'pinkvision_oop_pipeline.png',
        pythonCode: res.python_code,
      });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  canvas.addEventListener('click', (e) => {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    clickCoords = {
      x: Math.max(0, Math.min(canvas.width - 1, Math.floor((e.clientX - rect.left) * scaleX))),
      y: Math.max(0, Math.min(canvas.height - 1, Math.floor((e.clientY - rect.top) * scaleY))),
    };
    drawInspectorCanvas();
    inspectCurrentPixel();
  });

  const FILTER_LABELS = {
    grayscale: 'GrayscaleFilter()',
    invert: 'InvertFilter()',
    threshold: 'ThresholdFilter(t=127)',
    rotate: 'RotateFilter(angle=90)',
    quantize: 'QuantizeFilter(bits=4)',
  };

  container.querySelectorAll('[data-add-filter]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const type = btn.dataset.addFilter;
      pipeline.push({ type, label: FILTER_LABELS[type], params: {} });
      runPipeline();
    });
  });

  container.querySelector('#oop-clear-btn').addEventListener('click', () => {
    pipeline = [];
    runPipeline();
  });

  inspectCurrentPixel();
  runPipeline();
}

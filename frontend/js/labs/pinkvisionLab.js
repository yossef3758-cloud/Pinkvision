import { api } from '../api.js';
import { renderComparisonViewer } from '../components/comparisonViewer.js';
import { renderMetricStrip } from '../components/metricStrip.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

let opsCatalog = [];

export async function renderPinkVisionLab(container) {
  const { activeImage } = store.get();
  if (!activeImage) return;

  if (opsCatalog.length === 0) {
    try {
      opsCatalog = await api.get('/labs/pinkvision/operations');
    } catch (err) {
      showToast(err.message, 'error');
      return;
    }
  }

  let selectedOp = opsCatalog[0].name;
  let crop = {
    x1: 50,
    y1: 50,
    x2: Math.min(300, activeImage.width),
    y2: Math.min(300, activeImage.height),
  };
  let scale = 0.5;
  let levels = 32;

  container.innerHTML = `
    <section class="lab-header signature">
      <div>
        <div class="lab-eyebrow">Multimedia El Ghalaba • Original Colab Port</div>
        <h1 class="lab-title">PinkVision 11-Operation Classic Studio</h1>
        <p class="lab-subtitle">
          Dedicated workspace preserving all 11 original algorithms from PinkVision_Image_Processing_Studio.ipynb
          with exact mathematical fidelity, FastAPI execution, and instant PNG export.
        </p>
      </div>
    </section>

    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">01 • Select Classic Operation (11 Tools)</h2>
          <div class="card-caption" id="pv-op-desc"></div>
        </div>
        <button type="button" id="pv-run-btn" class="btn btn-primary">▶ Process Image</button>
      </div>

      <div class="controls-grid">
        <div class="control-field">
          <label class="control-label" for="pv-op-select">Operation</label>
          <select id="pv-op-select" class="select-input">
            ${opsCatalog.map((op) => `<option value="${op.name}">${op.name} (${op.category})</option>`).join('')}
          </select>
        </div>

        <div class="control-field" id="pv-scale-wrap" hidden>
          <label class="control-label" for="pv-scale-select">Rescale Factor (Grayscale INTER_AREA)</label>
          <select id="pv-scale-select" class="select-input">
            <option value="0.25">25% (0.25×)</option>
            <option value="0.5" selected>50% (0.50×)</option>
            <option value="0.75">75% (0.75×)</option>
          </select>
        </div>

        <div class="control-field" id="pv-levels-wrap" hidden>
          <label class="control-label" for="pv-levels-select">Quantization Levels</label>
          <select id="pv-levels-select" class="select-input">
            <option value="32" selected>32 levels</option>
            <option value="16">16 levels</option>
            <option value="8">8 levels</option>
            <option value="4">4 levels</option>
          </select>
        </div>
      </div>

      <div id="pv-crop-wrap" style="margin-top:14px;" hidden>
        <div class="card-caption" style="margin-bottom:8px;font-weight:700;">
          Crop Coordinates (Image: ${activeImage.width} × ${activeImage.height})
        </div>
        <div class="controls-grid">
          <div class="control-field"><label class="control-label">X1</label><input id="pv-x1" type="number" class="num-input" value="${crop.x1}" min="0" max="${activeImage.width - 1}" /></div>
          <div class="control-field"><label class="control-label">Y1</label><input id="pv-y1" type="number" class="num-input" value="${crop.y1}" min="0" max="${activeImage.height - 1}" /></div>
          <div class="control-field"><label class="control-label">X2</label><input id="pv-x2" type="number" class="num-input" value="${crop.x2}" min="1" max="${activeImage.width}" /></div>
          <div class="control-field"><label class="control-label">Y2</label><input id="pv-y2" type="number" class="num-input" value="${crop.y2}" min="1" max="${activeImage.height}" /></div>
        </div>
      </div>
    </div>

    <div id="pv-metrics"></div>
    <div id="pv-viewer"></div>
  `;

  const opSelect = container.querySelector('#pv-op-select');
  const scaleWrap = container.querySelector('#pv-scale-wrap');
  const levelsWrap = container.querySelector('#pv-levels-wrap');
  const cropWrap = container.querySelector('#pv-crop-wrap');
  const descEl = container.querySelector('#pv-op-desc');

  function syncContextualControls() {
    const info = opsCatalog.find((o) => o.name === selectedOp);
    descEl.textContent = info?.description || '';
    const ctrls = info?.controls || [];
    cropWrap.hidden = !ctrls.includes('crop');
    scaleWrap.hidden = !ctrls.includes('scale');
    levelsWrap.hidden = !ctrls.includes('levels');
  }

  async function execute() {
    try {
      const res = await api.post('/labs/pinkvision/process', {
        image_id: activeImage.image_id,
        operation: selectedOp,
        crop,
        scale,
        levels,
      });

      const m = res.metadata;
      const metrics = [
        { label: 'Operation', value: res.operation, tone: 'accent' },
        { label: 'Input Shape', value: `(${m.input_shape.join(', ')})`, tone: 'accent' },
        { label: 'Output Shape', value: `(${m.output_shape.join(', ')})`, tone: 'success' },
      ];
      if (m.level !== undefined) metrics.push({ label: 'DWT Level', value: `${m.level}`, tone: 'accent' });
      if (m.mse !== undefined) metrics.push({ label: 'MSE / PSNR', value: `${m.mse} / ${m.psnr_db ?? '∞'} dB`, tone: 'accent' });
      if (m.scale !== undefined) metrics.push({ label: 'Scale Factor', value: `${Math.round(m.scale * 100)}%`, tone: 'accent' });
      if (m.levels !== undefined) metrics.push({ label: 'Quant Levels', value: `${m.levels} (step ${m.step})`, tone: 'accent' });

      renderMetricStrip(container.querySelector('#pv-metrics'), metrics);
      renderComparisonViewer(container.querySelector('#pv-viewer'), {
        originalSrc: res.original_image,
        processedSrc: res.processed_image,
        originalLabel: 'Original Image',
        processedLabel: res.operation,
        originalMeta: `${m.input_shape[1]}×${m.input_shape[0]}`,
        processedMeta: `${m.output_shape[1]}×${m.output_shape[0]}`,
        downloadFilename: `pinkvision_${selectedOp.toLowerCase().replace(/[^a-z0-9]+/g, '_')}.png`,
      });

      store.set({
        lastProcessedImage: res.processed_image,
        lastProcessedFilename: `pinkvision_${selectedOp.toLowerCase().replace(/[^a-z0-9]+/g, '_')}.png`,
        pythonCode: res.python_code,
      });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  opSelect.addEventListener('change', () => {
    selectedOp = opSelect.value;
    syncContextualControls();
    execute();
  });

  container.querySelector('#pv-scale-select').addEventListener('change', (e) => {
    scale = Number(e.target.value);
    execute();
  });

  container.querySelector('#pv-levels-select').addEventListener('change', (e) => {
    levels = Number(e.target.value);
    execute();
  });

  ['x1', 'y1', 'x2', 'y2'].forEach((k) => {
    container.querySelector(`#pv-${k}`).addEventListener('change', (e) => {
      crop[k] = Number(e.target.value);
      execute();
    });
  });

  container.querySelector('#pv-run-btn').addEventListener('click', execute);

  syncContextualControls();
  execute();
}

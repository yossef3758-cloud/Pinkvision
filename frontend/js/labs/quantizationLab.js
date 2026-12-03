import { api, debounce } from '../api.js';
import { renderComparisonViewer } from '../components/comparisonViewer.js';
import { renderMetricStrip } from '../components/metricStrip.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

export function renderQuantizationLab(container) {
  const { activeImage } = store.get();
  if (!activeImage) return;

  let bits = 3;
  let viewMode = 'comparison';

  container.innerHTML = `
    <section class="lab-header">
      <div>
        <div class="lab-eyebrow">Lab 6 • Intensity Bit-Depth Reduction</div>
        <h1 class="lab-title">Image Quantization (1-Bit to 8-Bit) & MSE/PSNR Lab</h1>
        <p class="lab-subtitle">
          Reduce tonal precision from 256 levels (8-bit) down to 2 levels (1-bit), inspect contouring artifacts, and
          quantize custom 1D numeric arrays.
        </p>
      </div>
    </section>

    <div class="card">
      <div class="controls-grid">
        <div class="control-field">
          <label class="control-label">Bit Depth <span class="control-value" id="q-bits-val">3 bits (8 levels)</span></label>
          <input id="q-bits" type="range" min="1" max="8" step="1" value="3" />
        </div>
        <div class="control-field">
          <label class="control-label" for="q-view-mode">Display Layout</label>
          <select id="q-view-mode" class="select-input">
            <option value="comparison">Original vs. Quantized Comparison</option>
            <option value="all_depths">All Bit Depths Grid (8, 5, 4, 3, 2, 1-bit)</option>
          </select>
        </div>
      </div>
    </div>

    <div id="q-metrics"></div>
    <div id="q-viewer" style="margin-bottom:18px;"></div>
    <div id="q-grid-card" class="card" hidden>
      <div class="card-title" style="margin-bottom:12px;">Bit-Depth Progression (8-bit → 1-bit)</div>
      <div id="q-grid" class="grid-3"></div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">1D Array Quantization Sandbox</h2>
          <div class="card-caption">Comma-separated numbers quantized via np.linspace & np.digitize</div>
        </div>
        <button type="button" id="q-1d-btn" class="btn btn-sm btn-soft">Quantize 1D Array</button>
      </div>
      <input id="q-1d-input" type="text" class="text-input mono" style="width:100%;margin-bottom:12px;" value="0, 50, 100, 150, 200, 255" />
      <div id="q-1d-out" class="card-caption mono" style="background:var(--bg-subtle);padding:12px;border-radius:8px;line-height:1.7;"></div>
    </div>
  `;

  async function runImageQuant() {
    container.querySelector('#q-bits-val').textContent = `${bits} bit${bits > 1 ? 's' : ''} (${2 ** bits} levels)`;
    try {
      const res = await api.post('/labs/quantization/process', {
        image_id: activeImage.image_id,
        bits,
        view_mode: viewMode,
      });

      const m = res.metrics;
      renderMetricStrip(container.querySelector('#q-metrics'), [
        { label: 'Bit Depth', value: `${m.bits}-bit`, tone: 'accent' },
        { label: 'Levels (2^b)', value: String(m.levels), tone: 'accent' },
        { label: 'Bit Reduction', value: `${m.bit_reduction_pct}%`, tone: 'accent' },
        { label: 'MSE', value: String(m.mse), tone: m.mse === 0 ? 'success' : 'warning' },
        { label: 'PSNR', value: m.psnr_db === null ? '∞ dB' : `${m.psnr_db} dB`, tone: 'success' },
      ]);

      renderComparisonViewer(container.querySelector('#q-viewer'), {
        originalSrc: res.original_image,
        processedSrc: res.processed_image,
        originalLabel: 'Original (8-bit / 256 levels)',
        processedLabel: `Quantized (${m.bits}-bit / ${m.levels} levels)`,
        downloadFilename: `pinkvision_quant_${m.bits}bit.png`,
      });

      const gridCard = container.querySelector('#q-grid-card');
      if (viewMode === 'all_depths' && res.depth_grid.length > 0) {
        gridCard.hidden = false;
        container.querySelector('#q-grid').innerHTML = res.depth_grid
          .map(
            (g) => `
            <div class="image-slot">
              <div class="image-slot-header"><span>${g.bits}-bit (${g.levels} lvls)</span><span class="mono">PSNR ${g.psnr_db ?? '∞'}</span></div>
              <div class="image-slot-body" style="min-height:140px;"><img src="${g.image}" alt="${g.bits}-bit quantized" /></div>
            </div>
          `
          )
          .join('');
      } else {
        gridCard.hidden = true;
      }

      store.set({
        lastProcessedImage: res.processed_image,
        lastProcessedFilename: `pinkvision_quant_${m.bits}bit.png`,
        pythonCode: res.python_code,
      });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  async function run1D() {
    const raw = container.querySelector('#q-1d-input').value;
    const parts = raw.split(',').map((s) => s.trim()).filter(Boolean);
    if (parts.length === 0 || parts.some((p) => Number.isNaN(Number(p)))) {
      showToast('Please enter valid comma-separated numbers for 1D quantization.', 'error');
      return;
    }
    const values = parts.map(Number);
    try {
      const res = await api.post('/labs/quantization/array1d', { values });
      container.querySelector('#q-1d-out').innerHTML = `
        <div><strong>Input:</strong> [${res.input.join(', ')}]</div>
        <div><strong>3-bit (8 lvls):</strong> [${res.bit_3.join(', ')}]</div>
        <div><strong>2-bit (4 lvls):</strong> [${res.bit_2.join(', ')}]</div>
        <div><strong>1-bit (2 lvls):</strong> [${res.bit_1.join(', ')}]</div>
      `;
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  const debouncedRun = debounce(runImageQuant, 100);
  container.querySelector('#q-bits').addEventListener('input', (e) => {
    bits = Number(e.target.value);
    container.querySelector('#q-bits-val').textContent = `${bits} bit${bits > 1 ? 's' : ''} (${2 ** bits} levels)`;
    debouncedRun();
  });
  container.querySelector('#q-view-mode').addEventListener('change', (e) => {
    viewMode = e.target.value;
    runImageQuant();
  });
  container.querySelector('#q-1d-btn').addEventListener('click', run1D);

  runImageQuant();
  run1D();
}

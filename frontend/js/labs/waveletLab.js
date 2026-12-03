import { api, debounce } from '../api.js';
import { renderComparisonViewer } from '../components/comparisonViewer.js';
import { renderMetricStrip } from '../components/metricStrip.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

export function renderWaveletLab(container) {
  const { activeImage } = store.get();
  if (!activeImage) return;

  let state = {
    wavelet: 'db5',
    level: 1,
    threshold: 0,
    view_mode: 'grid',
  };

  container.innerHTML = `
    <section class="lab-header">
      <div>
        <div class="lab-eyebrow">Lab 8 • Discrete Wavelet Transform (DWT & IDWT)</div>
        <h1 class="lab-title">Haar & Daubechies (db5) Multi-Level Wavelet Lab</h1>
        <p class="lab-subtitle">
          Decompose images into Approximation (cA) and Detail (cH, cV, cD) sub-bands across levels 1–3, threshold detail
          coefficients, reconstruct via IDWT, and explore exact 2×2 Haar block math.
        </p>
      </div>
    </section>

    <div class="card">
      <div class="controls-grid">
        <div class="control-field">
          <label class="control-label" for="wv-family">Wavelet Family</label>
          <select id="wv-family" class="select-input">
            <option value="db5" selected>Daubechies 5 (db5 — 10-tap)</option>
            <option value="haar">Haar Wavelet (2-tap)</option>
          </select>
        </div>
        <div class="control-field">
          <label class="control-label">Decomposition Level <span class="control-value" id="wv-lvl-val">1</span></label>
          <input id="wv-lvl" type="range" min="1" max="3" step="1" value="1" />
        </div>
        <div class="control-field">
          <label class="control-label">Detail Threshold <span class="control-value" id="wv-th-val">0</span></label>
          <input id="wv-th" type="range" min="0" max="80" step="1" value="0" />
        </div>
        <div class="control-field">
          <label class="control-label" for="wv-view">Sub-band Layout</label>
          <select id="wv-view" class="select-input">
            <option value="grid" selected>4-Band Grid (cA, cH, cV, cD)</option>
            <option value="pyramid">Multi-Level Mallat Pyramid</option>
          </select>
        </div>
      </div>
    </div>

    <div id="wv-metrics"></div>

    <div class="card">
      <div class="card-title" style="margin-bottom:10px;">Wavelet Sub-bands Visualization</div>
      <div class="image-slot-body" style="border:1px solid var(--border-soft);border-radius:10px;">
        <img id="wv-subbands-img" alt="Wavelet subbands" />
      </div>
    </div>

    <div id="wv-viewer" style="margin-bottom:18px;"></div>

    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">2×2 Haar Block Sandbox</h2>
          <div class="card-caption">Inspect exact cA, cH, cV, cD values on a 2×2 pixel patch</div>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;">
          <button type="button" class="btn btn-sm btn-soft" data-h2="1,2,3,4">[[1,2],[3,4]]</button>
          <button type="button" class="btn btn-sm btn-soft" data-h2="9,9,0,0">Horiz Edge [[9,9],[0,0]]</button>
          <button type="button" class="btn btn-sm btn-soft" data-h2="9,0,9,0">Vert Edge [[9,0],[9,0]]</button>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(2,96px);gap:8px;margin-bottom:12px;">
        <input id="h2-00" type="number" class="num-input mono" value="1" />
        <input id="h2-01" type="number" class="num-input mono" value="2" />
        <input id="h2-10" type="number" class="num-input mono" value="3" />
        <input id="h2-11" type="number" class="num-input mono" value="4" />
      </div>
      <div id="h2-out" class="metrics-strip" style="margin-bottom:0;"></div>
    </div>
  `;

  async function runWavelet() {
    try {
      const res = await api.post('/labs/wavelet/process', {
        image_id: activeImage.image_id,
        ...state,
      });

      container.querySelector('#wv-subbands-img').src = res.subbands_image;
      const m = res.metrics;
      renderMetricStrip(container.querySelector('#wv-metrics'), [
        { label: 'Wavelet / Level', value: `${m.wavelet} · L${m.effective_level}`, tone: 'accent' },
        { label: 'cA Sub-band Size', value: `${m.subband_shape[1]}×${m.subband_shape[0]}`, tone: 'accent' },
        { label: 'Details Zeroed', value: `${m.details_zeroed_pct}%`, tone: 'accent' },
        { label: 'Reconstruction MSE', value: String(m.mse), tone: m.mse < 1e-4 ? 'success' : 'warning' },
        { label: 'PSNR', value: m.psnr_db === null ? '∞ dB' : `${m.psnr_db} dB`, tone: 'success' },
      ]);

      renderComparisonViewer(container.querySelector('#wv-viewer'), {
        originalSrc: res.original_image,
        processedSrc: res.reconstructed_image,
        originalLabel: 'Original Grayscale',
        processedLabel: `IDWT Reconstructed (${m.wavelet})`,
        downloadFilename: `pinkvision_dwt_${m.wavelet}_L${m.effective_level}.png`,
      });

      store.set({
        lastProcessedImage: res.reconstructed_image,
        lastProcessedFilename: `pinkvision_dwt_${m.wavelet}_L${m.effective_level}.png`,
        pythonCode: res.python_code,
      });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  async function runHaar2x2() {
    const matrix = [
      [Number(container.querySelector('#h2-00').value) || 0, Number(container.querySelector('#h2-01').value) || 0],
      [Number(container.querySelector('#h2-10').value) || 0, Number(container.querySelector('#h2-11').value) || 0],
    ];
    try {
      const res = await api.post('/labs/wavelet/haar2x2', { matrix });
      container.querySelector('#h2-out').innerHTML = `
        <div class="metric-card accent"><div class="metric-label">cA (Approx)</div><div class="metric-value mono">${res.cA}</div></div>
        <div class="metric-card accent"><div class="metric-label">cH (Horiz)</div><div class="metric-value mono">${res.cH}</div></div>
        <div class="metric-card accent"><div class="metric-label">cV (Vert)</div><div class="metric-value mono">${res.cV}</div></div>
        <div class="metric-card accent"><div class="metric-label">cD (Diag)</div><div class="metric-value mono">${res.cD}</div></div>
      `;
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  const debouncedRun = debounce(runWavelet, 110);
  container.querySelector('#wv-family').addEventListener('change', (e) => {
    state.wavelet = e.target.value;
    runWavelet();
  });
  container.querySelector('#wv-lvl').addEventListener('input', (e) => {
    state.level = Number(e.target.value);
    container.querySelector('#wv-lvl-val').textContent = e.target.value;
    debouncedRun();
  });
  container.querySelector('#wv-th').addEventListener('input', (e) => {
    state.threshold = Number(e.target.value);
    container.querySelector('#wv-th-val').textContent = e.target.value;
    debouncedRun();
  });
  container.querySelector('#wv-view').addEventListener('change', (e) => {
    state.view_mode = e.target.value;
    runWavelet();
  });

  ['h2-00', 'h2-01', 'h2-10', 'h2-11'].forEach((id) => {
    container.querySelector(`#${id}`).addEventListener('input', runHaar2x2);
  });
  container.querySelectorAll('[data-h2]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const [a, b, c, d] = btn.dataset.h2.split(',').map(Number);
      container.querySelector('#h2-00').value = a;
      container.querySelector('#h2-01').value = b;
      container.querySelector('#h2-10').value = c;
      container.querySelector('#h2-11').value = d;
      runHaar2x2();
    });
  });

  runWavelet();
  runHaar2x2();
}

import { api, debounce, triggerDataUriDownload } from '../api.js';
import { renderMetricStrip } from '../components/metricStrip.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

export function renderDctLab(container) {
  const { activeImage } = store.get();
  if (!activeImage) return;

  let threshold = 10;
  let blockRow = 4;
  let blockCol = 4;

  container.innerHTML = `
    <section class="lab-header">
      <div>
        <div class="lab-eyebrow">Lab 7 • Frequency Transform Compression</div>
        <h1 class="lab-title">8×8 Block DCT Spectrum & IDCT Reconstruction Lab</h1>
        <p class="lab-subtitle">
          Apply 2D 8×8 Discrete Cosine Transform, discard small high-frequency coefficients below Threshold T, and click
          any image block to inspect its 8×8 DCT matrix and reconstructed pixels.
        </p>
      </div>
    </section>

    <div class="card">
      <div class="card-header">
        <h2 class="card-title">Coefficient Threshold (T) & Compression Presets</h2>
        <div style="display:flex;flex-wrap:wrap;gap:6px;">
          <button type="button" class="btn btn-sm btn-soft" data-dct-t="0">T=0 (Lossless)</button>
          <button type="button" class="btn btn-sm btn-soft" data-dct-t="10">T=10 (Balanced)</button>
          <button type="button" class="btn btn-sm btn-soft" data-dct-t="40">T=40 (High Comp.)</button>
          <button type="button" class="btn btn-sm btn-soft" data-dct-t="90">T=90 (Heavy Loss)</button>
        </div>
      </div>
      <div class="control-field">
        <label class="control-label">Coefficient Threshold (T) <span class="control-value" id="dct-t-val">10</span></label>
        <input id="dct-t-slider" type="range" min="0" max="150" step="1" value="10" />
      </div>
    </div>

    <div id="dct-metrics"></div>

    <div class="grid-3" style="margin-bottom:18px;">
      <div class="card" style="margin-bottom:0;">
        <div class="card-header"><span class="card-title">1. Aligned Grayscale (÷8)</span><span class="card-caption">Click to inspect block</span></div>
        <canvas id="dct-c-orig" class="interactive-canvas"></canvas>
      </div>
      <div class="card" style="margin-bottom:0;">
        <div class="card-header"><span class="card-title">2. Log DCT Spectrum</span><span class="card-caption">log(|coeff|+1)</span></div>
        <canvas id="dct-c-spec" class="interactive-canvas"></canvas>
      </div>
      <div class="card" style="margin-bottom:0;">
        <div class="card-header"><span class="card-title">3. IDCT Reconstructed</span><button type="button" id="dct-save-btn" class="btn btn-sm btn-soft">↓ PNG</button></div>
        <canvas id="dct-c-rec" class="interactive-canvas"></canvas>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Interactive 8×8 Block Inspector</h2>
          <div class="card-caption mono" id="dct-block-caption">Row 4, Col 4</div>
        </div>
      </div>
      <div class="grid-2">
        <div>
          <div class="card-caption" style="font-weight:700;margin-bottom:6px;">Thresholded DCT Coefficients (8×8)</div>
          <div style="overflow-x:auto;"><table id="dct-tbl-coeff" class="matrix-table"></table></div>
        </div>
        <div>
          <div class="card-caption" style="font-weight:700;margin-bottom:6px;">Reconstructed Pixels (IDCT + 128)</div>
          <div style="overflow-x:auto;"><table id="dct-tbl-pix" class="matrix-table"></table></div>
        </div>
      </div>
    </div>
  `;

  let latestReconstructed = null;

  function drawCanvasWithBlock(canvasId, dataUri, r, c) {
    const canvas = container.querySelector(`#${canvasId}`);
    const ctx = canvas.getContext('2d');
    const img = new Image();
    img.onload = () => {
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      ctx.drawImage(img, 0, 0);
      ctx.strokeStyle = '#EC4899';
      ctx.lineWidth = 2;
      ctx.strokeRect(c * 8, r * 8, 8, 8);
    };
    img.src = dataUri;
  }

  function renderMatrixTable(tableId, matrix, highlightZero = false) {
    const tbl = container.querySelector(`#${tableId}`);
    tbl.innerHTML = matrix
      .map(
        (row) =>
          `<tr>${row
            .map((val) => {
              const bg = highlightZero && val === 0 ? 'background:var(--bg-subtle);color:var(--text-muted);' : '';
              return `<td style="${bg}">${val}</td>`;
            })
            .join('')}</tr>`
      )
      .join('');
  }

  async function run() {
    container.querySelector('#dct-t-val').textContent = String(threshold);
    container.querySelector('#dct-t-slider').value = String(threshold);
    try {
      const res = await api.post('/labs/dct/process', {
        image_id: activeImage.image_id,
        threshold,
        block_row: blockRow,
        block_col: blockCol,
      });

      const bd = res.block_data;
      blockRow = bd.row;
      blockCol = bd.col;
      latestReconstructed = res.reconstructed_image;

      drawCanvasWithBlock('dct-c-orig', res.original_aligned, bd.row, bd.col);
      drawCanvasWithBlock('dct-c-spec', res.spectrum_image, bd.row, bd.col);
      drawCanvasWithBlock('dct-c-rec', res.reconstructed_image, bd.row, bd.col);

      const m = res.metrics;
      renderMetricStrip(container.querySelector('#dct-metrics'), [
        { label: 'Aligned Size', value: `${m.aligned_shape[1]}×${m.aligned_shape[0]}`, tone: 'accent' },
        { label: 'Zeros (Before → After)', value: `${m.zeros_before} → ${m.zeros_after}`, tone: 'accent' },
        { label: 'Sparsity (Zeroed)', value: `${m.sparsity_pct}%`, tone: 'accent' },
        { label: 'MSE', value: String(m.mse), tone: m.mse === 0 ? 'success' : 'warning' },
        { label: 'PSNR', value: m.psnr_db === null ? '∞ dB' : `${m.psnr_db} dB`, tone: 'success' },
      ]);

      container.querySelector('#dct-block-caption').textContent =
        `Block Row ${bd.row}, Col ${bd.col} (Pixels y=${bd.pixel_bounds.y1}..${bd.pixel_bounds.y2}, x=${bd.pixel_bounds.x1}..${bd.pixel_bounds.x2})`;
      renderMatrixTable('dct-tbl-coeff', bd.dct_8x8, true);
      renderMatrixTable('dct-tbl-pix', bd.pixels_8x8, false);

      store.set({
        lastProcessedImage: res.reconstructed_image,
        lastProcessedFilename: `pinkvision_dct_T${threshold}.png`,
        pythonCode: res.python_code,
      });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  ['dct-c-orig', 'dct-c-spec', 'dct-c-rec'].forEach((id) => {
    container.querySelector(`#${id}`).addEventListener('click', (e) => {
      const canvas = e.currentTarget;
      const rect = canvas.getBoundingClientRect();
      const x = Math.floor(((e.clientX - rect.left) * canvas.width) / rect.width);
      const y = Math.floor(((e.clientY - rect.top) * canvas.height) / rect.height);
      blockRow = Math.floor(y / 8);
      blockCol = Math.floor(x / 8);
      run();
    });
  });

  const debouncedRun = debounce(run, 100);
  container.querySelector('#dct-t-slider').addEventListener('input', (e) => {
    threshold = Number(e.target.value);
    container.querySelector('#dct-t-val').textContent = String(threshold);
    debouncedRun();
  });

  container.querySelectorAll('[data-dct-t]').forEach((btn) => {
    btn.addEventListener('click', () => {
      threshold = Number(btn.dataset.dctT);
      run();
    });
  });

  container.querySelector('#dct-save-btn').addEventListener('click', () => {
    triggerDataUriDownload(latestReconstructed, `pinkvision_dct_T${threshold}.png`);
  });

  run();
}

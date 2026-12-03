import { api, debounce } from '../api.js';
import { drawHistogramChart } from '../components/chartCanvas.js';
import { renderMetricStrip } from '../components/metricStrip.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

export function renderHistogramLab(container) {
  const { activeImage } = store.get();
  if (!activeImage) return;

  let state = {
    mode: 'both',
    bins: 256,
    mask_preset: 'full',
    x1Pct: 20,
    x2Pct: 80,
  };

  container.innerHTML = `
    <section class="lab-header">
      <div>
        <div class="lab-eyebrow">Lab 4 • Image Histograms & ROI Masking</div>
        <h1 class="lab-title">Grayscale & RGB Histogram Analyzer</h1>
        <p class="lab-subtitle">
          Compute intensity histograms with cv2.calcHist, vary bin granularity (16–256), isolate Regions of Interest (ROI),
          and verify pixel-count conservation.
        </p>
      </div>
    </section>

    <div class="card">
      <div class="controls-grid">
        <div class="control-field">
          <label class="control-label" for="hist-mode">Histogram Channels</label>
          <select id="hist-mode" class="select-input">
            <option value="both">Grayscale + RGB Channels</option>
            <option value="grayscale">Grayscale Only</option>
            <option value="rgb">RGB Channels Only</option>
          </select>
        </div>
        <div class="control-field">
          <label class="control-label" for="hist-bins">Bin Count</label>
          <select id="hist-bins" class="select-input">
            <option value="256" selected>256 bins (Full 0–255)</option>
            <option value="64">64 bins</option>
            <option value="32">32 bins</option>
            <option value="16">16 bins</option>
          </select>
        </div>
        <div class="control-field">
          <label class="control-label" for="hist-mask">ROI Mask Preset</label>
          <select id="hist-mask" class="select-input">
            <option value="full">Full Image</option>
            <option value="center">Center ROI Square</option>
            <option value="top_half">Top Half</option>
            <option value="custom">Custom X-Range</option>
          </select>
        </div>
      </div>

      <div id="hist-custom-wrap" class="controls-grid" style="margin-top:14px;" hidden>
        <div class="control-field">
          <label class="control-label">Mask X Start <span class="control-value" id="hist-x1-val">20%</span></label>
          <input id="hist-x1" type="range" min="0" max="85" value="20" />
        </div>
        <div class="control-field">
          <label class="control-label">Mask X End <span class="control-value" id="hist-x2-val">80%</span></label>
          <input id="hist-x2" type="range" min="15" max="100" value="80" />
        </div>
      </div>
    </div>

    <div id="hist-metrics"></div>

    <div class="grid-2">
      <div class="card">
        <div class="card-title" style="margin-bottom:10px;">Source Image & Active ROI Overlay</div>
        <div class="image-slot-body" style="border:1px solid var(--border-soft);border-radius:10px;">
          <img id="hist-overlay-img" alt="Histogram ROI overlay" />
        </div>
      </div>
      <div class="card">
        <div class="card-header">
          <div class="card-title">Histogram Plot (cv2.calcHist)</div>
          <div class="card-caption">Purple: Gray · Red/Green/Blue: Channels</div>
        </div>
        <div class="chart-box">
          <canvas id="hist-chart-canvas" class="chart-canvas" style="height:260px;"></canvas>
        </div>
      </div>
    </div>
  `;

  function buildCustomRect() {
    const x1 = Math.floor((state.x1Pct / 100) * activeImage.width);
    const x2 = Math.max(x1 + 1, Math.floor((state.x2Pct / 100) * activeImage.width));
    const y1 = Math.floor(0.15 * activeImage.height);
    const y2 = Math.max(y1 + 1, Math.floor(0.85 * activeImage.height));
    return { x1, y1, x2, y2 };
  }

  async function run() {
    container.querySelector('#hist-custom-wrap').hidden = state.mask_preset !== 'custom';
    try {
      const res = await api.post('/labs/histogram/analyze', {
        image_id: activeImage.image_id,
        mode: state.mode,
        bins: state.bins,
        mask_preset: state.mask_preset,
        custom_rect: buildCustomRect(),
      });
      container.querySelector('#hist-overlay-img').src = res.overlay_image;
      drawHistogramChart(container.querySelector('#hist-chart-canvas'), res.hist_data);

      const m = res.metrics;
      renderMetricStrip(container.querySelector('#hist-metrics'), [
        { label: 'Total Pixels (H×W)', value: m.total_pixels.toLocaleString(), tone: 'accent' },
        { label: 'Masked Pixels', value: m.masked_pixels.toLocaleString(), tone: 'accent' },
        { label: 'hist.sum() Check', value: `${m.hist_sum} (${m.conservation_ok ? 'Match ✓' : 'Mismatch'})`, tone: m.conservation_ok ? 'success' : 'danger' },
        { label: 'Mean Intensity', value: String(m.mean_intensity), tone: 'accent' },
      ]);

      store.set({
        lastProcessedImage: res.overlay_image,
        lastProcessedFilename: 'pinkvision_histogram_roi.png',
        pythonCode: res.python_code,
      });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  const debouncedRun = debounce(run, 100);
  container.querySelector('#hist-mode').addEventListener('change', (e) => {
    state.mode = e.target.value;
    run();
  });
  container.querySelector('#hist-bins').addEventListener('change', (e) => {
    state.bins = Number(e.target.value);
    run();
  });
  container.querySelector('#hist-mask').addEventListener('change', (e) => {
    state.mask_preset = e.target.value;
    run();
  });

  const x1Sl = container.querySelector('#hist-x1');
  const x2Sl = container.querySelector('#hist-x2');
  x1Sl.addEventListener('input', () => {
    state.x1Pct = Math.min(Number(x1Sl.value), state.x2Pct - 5);
    x1Sl.value = state.x1Pct;
    container.querySelector('#hist-x1-val').textContent = `${state.x1Pct}%`;
    debouncedRun();
  });
  x2Sl.addEventListener('input', () => {
    state.x2Pct = Math.max(Number(x2Sl.value), state.x1Pct + 5);
    x2Sl.value = state.x2Pct;
    container.querySelector('#hist-x2-val').textContent = `${state.x2Pct}%`;
    debouncedRun();
  });

  run();
}

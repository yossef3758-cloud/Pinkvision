import { api, debounce } from '../api.js';
import { renderComparisonViewer } from '../components/comparisonViewer.js';
import { renderMetricStrip } from '../components/metricStrip.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

export function renderImageBasicsLab(container) {
  const { activeImage } = store.get();
  if (!activeImage) return;

  let state = {
    mode: 'grayscale',
    threshold: 127,
    scale_pct: 50,
    angle: 90,
    crop: {
      x1: Math.round(activeImage.width * 0.15),
      y1: Math.round(activeImage.height * 0.15),
      x2: Math.round(activeImage.width * 0.85),
      y2: Math.round(activeImage.height * 0.85),
    },
  };

  container.innerHTML = `
    <section class="lab-header">
      <div>
        <div class="lab-eyebrow">Lab 3 • Digital Image Processing Basics</div>
        <h1 class="lab-title">Grayscale, Binary Threshold, Crop, Resize & Rotate</h1>
        <p class="lab-subtitle">
          Experiment with fundamental spatial and intensity transformations in OpenCV, including the classic BGR/RGB channel swap trap.
        </p>
      </div>
    </section>

    <div class="card">
      <div class="card-header">
        <h2 class="card-title">Operation & Contextual Parameters</h2>
      </div>
      <div class="controls-grid">
        <div class="control-field">
          <label class="control-label" for="ib-mode">Operation</label>
          <select id="ib-mode" class="select-input">
            <option value="grayscale">RGB to Grayscale</option>
            <option value="threshold">Binary Threshold</option>
            <option value="crop">Image Cropping</option>
            <option value="resize">Image Resizing</option>
            <option value="rotate">Image Rotation</option>
            <option value="bgr_trap">OpenCV BGR Channel Trap</option>
          </select>
        </div>

        <div class="control-field" id="ib-thresh-wrap" hidden>
          <label class="control-label">Threshold (T) <span class="control-value" id="ib-thresh-val">127</span></label>
          <input id="ib-thresh" type="range" min="0" max="255" value="127" />
        </div>

        <div class="control-field" id="ib-scale-wrap" hidden>
          <label class="control-label">Scale (%) <span class="control-value" id="ib-scale-val">50%</span></label>
          <input id="ib-scale" type="range" min="10" max="150" step="5" value="50" />
        </div>

        <div class="control-field" id="ib-angle-wrap" hidden>
          <label class="control-label" for="ib-angle">Rotation Angle</label>
          <select id="ib-angle" class="select-input">
            <option value="0">0° (Original)</option>
            <option value="90" selected>90° Clockwise</option>
            <option value="180">180°</option>
            <option value="270">270° (90° CCW)</option>
          </select>
        </div>
      </div>

      <div id="ib-crop-wrap" style="margin-top:14px;" hidden>
        <div class="controls-grid">
          <div class="control-field"><label class="control-label">Crop X1</label><input id="ib-x1" type="number" class="num-input" value="${state.crop.x1}" min="0" max="${activeImage.width - 1}" /></div>
          <div class="control-field"><label class="control-label">Crop Y1</label><input id="ib-y1" type="number" class="num-input" value="${state.crop.y1}" min="0" max="${activeImage.height - 1}" /></div>
          <div class="control-field"><label class="control-label">Crop X2</label><input id="ib-x2" type="number" class="num-input" value="${state.crop.x2}" min="1" max="${activeImage.width}" /></div>
          <div class="control-field"><label class="control-label">Crop Y2</label><input id="ib-y2" type="number" class="num-input" value="${state.crop.y2}" min="1" max="${activeImage.height}" /></div>
        </div>
      </div>
    </div>

    <div id="ib-metrics"></div>
    <div id="ib-viewer"></div>
  `;

  function syncVisibility() {
    container.querySelector('#ib-thresh-wrap').hidden = state.mode !== 'threshold';
    container.querySelector('#ib-scale-wrap').hidden = state.mode !== 'resize';
    container.querySelector('#ib-angle-wrap').hidden = state.mode !== 'rotate';
    container.querySelector('#ib-crop-wrap').hidden = state.mode !== 'crop';
  }

  async function run() {
    syncVisibility();
    try {
      const res = await api.post('/labs/image-basics/process', {
        image_id: activeImage.image_id,
        ...state,
      });
      const metrics = [
        { label: 'Input Shape', value: `(${res.input_shape.join(', ')})`, tone: 'accent' },
        { label: 'Output Shape', value: `(${res.output_shape.join(', ')})`, tone: 'success' },
      ];
      if (res.metrics.foreground_pct !== undefined) {
        metrics.push({ label: 'White Pixels', value: `${res.metrics.foreground_pct}%`, tone: 'accent' });
      }
      if (res.metrics.pixel_ratio_pct !== undefined) {
        metrics.push({ label: 'Area Ratio', value: `${res.metrics.pixel_ratio_pct}%`, tone: 'accent' });
      }
      renderMetricStrip(container.querySelector('#ib-metrics'), metrics);
      renderComparisonViewer(container.querySelector('#ib-viewer'), {
        originalSrc: res.original_image,
        processedSrc: res.processed_image,
        originalLabel: 'Original RGB',
        processedLabel: `Mode: ${res.mode}`,
        originalMeta: `${res.input_shape[1]}×${res.input_shape[0]}`,
        processedMeta: `${res.output_shape[1]}×${res.output_shape[0]}`,
        downloadFilename: `pinkvision_${res.mode}.png`,
      });
      store.set({
        lastProcessedImage: res.processed_image,
        lastProcessedFilename: `pinkvision_${res.mode}.png`,
        pythonCode: res.python_code,
      });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  const debouncedRun = debounce(run, 110);
  container.querySelector('#ib-mode').addEventListener('change', (e) => {
    state.mode = e.target.value;
    run();
  });
  container.querySelector('#ib-thresh').addEventListener('input', (e) => {
    state.threshold = Number(e.target.value);
    container.querySelector('#ib-thresh-val').textContent = e.target.value;
    debouncedRun();
  });
  container.querySelector('#ib-scale').addEventListener('input', (e) => {
    state.scale_pct = Number(e.target.value);
    container.querySelector('#ib-scale-val').textContent = `${e.target.value}%`;
    debouncedRun();
  });
  container.querySelector('#ib-angle').addEventListener('change', (e) => {
    state.angle = Number(e.target.value);
    run();
  });
  ['x1', 'y1', 'x2', 'y2'].forEach((k) => {
    container.querySelector(`#ib-${k}`).addEventListener('change', (e) => {
      state.crop[k] = Number(e.target.value);
      run();
    });
  });

  run();
}

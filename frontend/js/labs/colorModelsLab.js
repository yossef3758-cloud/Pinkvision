import { api } from '../api.js';
import { renderComparisonViewer } from '../components/comparisonViewer.js';
import { renderMetricStrip } from '../components/metricStrip.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

export function renderColorModelsLab(container) {
  const { activeImage } = store.get();
  if (!activeImage) return;

  let mode = 'cmyk';
  let plateStyle = 'tinted';

  container.innerHTML = `
    <section class="lab-header">
      <div>
        <div class="lab-eyebrow">Lab 5 • Color Models (CMY, CMYK & HSV)</div>
        <h1 class="lab-title">Subtractive Ink Separation, HSV Channels & Pixel Calculator</h1>
        <p class="lab-subtitle">
          Compare additive RGB against subtractive CMY/CMYK plates, verify lossless CMYK→RGB roundtrip, inspect cylindrical HSV,
          and convert individual RGB pixels live.
        </p>
      </div>
    </section>

    <div class="card">
      <div class="controls-grid">
        <div class="control-field">
          <label class="control-label" for="cm-mode">Color Model View</label>
          <select id="cm-mode" class="select-input">
            <option value="cmyk">RGB → CMYK (4 Ink Plates)</option>
            <option value="cmy">RGB → CMY (1 - RGB Negative)</option>
            <option value="reconstruct_cmyk">Verify: Reconstruct RGB from CMYK</option>
            <option value="hsv">RGB → HSV (Hue, Saturation, Value)</option>
          </select>
        </div>
        <div class="control-field" id="cm-style-wrap">
          <label class="control-label" for="cm-plate-style">CMYK Plate Visualization</label>
          <select id="cm-plate-style" class="select-input">
            <option value="tinted">Ink-Tinted Plates (C/M/Y/K)</option>
            <option value="ink_density">Ink Density Grayscale</option>
          </select>
        </div>
      </div>
    </div>

    <div id="cm-metrics"></div>
    <div id="cm-viewer" style="margin-bottom:18px;"></div>

    <div class="card">
      <div class="card-title" style="margin-bottom:12px;">Individual Channel Plates</div>
      <div id="cm-plates" class="grid-4"></div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">RGB Pixel Calculator</h2>
          <div class="card-caption">Pick a color or enter R, G, B (0–255) to compute CMY, CMYK, and HSV</div>
        </div>
        <input id="px-picker" type="color" value="#EC4899" style="width:48px;height:36px;border:none;background:none;cursor:pointer;" />
      </div>
      <div class="controls-grid" style="margin-bottom:14px;">
        <div class="control-field"><label class="control-label">Red (R)</label><input id="px-r" type="number" class="num-input" min="0" max="255" value="236" /></div>
        <div class="control-field"><label class="control-label">Green (G)</label><input id="px-g" type="number" class="num-input" min="0" max="255" value="72" /></div>
        <div class="control-field"><label class="control-label">Blue (B)</label><input id="px-b" type="number" class="num-input" min="0" max="255" value="153" /></div>
      </div>
      <div id="px-output" class="metrics-strip" style="margin-bottom:0;"></div>
    </div>
  `;

  async function runConversion() {
    container.querySelector('#cm-style-wrap').hidden = mode !== 'cmyk' && mode !== 'reconstruct_cmyk';
    try {
      const res = await api.post('/labs/color-models/convert', {
        image_id: activeImage.image_id,
        mode,
        plate_style: plateStyle,
      });

      const m = res.metrics;
      renderMetricStrip(container.querySelector('#cm-metrics'), [
        { label: 'Avg Cyan (C)', value: `${m.avg_c_pct}%`, tone: 'accent' },
        { label: 'Avg Magenta (M)', value: `${m.avg_m_pct}%`, tone: 'accent' },
        { label: 'Avg Yellow (Y)', value: `${m.avg_y_pct}%`, tone: 'accent' },
        { label: 'Avg Black (K)', value: `${m.avg_k_pct}%`, tone: 'accent' },
        { label: 'CMYK→RGB Max Error', value: String(m.max_recon_error), tone: m.max_recon_error <= 1 ? 'success' : 'warning' },
      ]);

      renderComparisonViewer(container.querySelector('#cm-viewer'), {
        originalSrc: res.original_image,
        processedSrc: res.main_image,
        originalLabel: 'Original RGB',
        processedLabel: mode.toUpperCase(),
        downloadFilename: `pinkvision_${mode}.png`,
      });

      container.querySelector('#cm-plates').innerHTML = res.plates
        .map(
          (p) => `
          <div class="image-slot">
            <div class="image-slot-header"><span>${p.label}</span></div>
            <div class="image-slot-body" style="min-height:140px;"><img src="${p.image}" alt="${p.label}" /></div>
          </div>
        `
        )
        .join('');

      store.set({
        lastProcessedImage: res.main_image,
        lastProcessedFilename: `pinkvision_${mode}.png`,
        pythonCode: res.python_code,
      });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  async function calcPixel() {
    const r = Math.max(0, Math.min(255, Number(container.querySelector('#px-r').value) || 0));
    const g = Math.max(0, Math.min(255, Number(container.querySelector('#px-g').value) || 0));
    const b = Math.max(0, Math.min(255, Number(container.querySelector('#px-b').value) || 0));
    try {
      const res = await api.post('/labs/color-models/pixel', { r, g, b });
      container.querySelector('#px-picker').value = res.hex_color;
      container.querySelector('#px-output').innerHTML = `
        <div class="metric-card accent"><div class="metric-label">HEX</div><div class="metric-value mono">${res.hex_color}</div></div>
        <div class="metric-card accent"><div class="metric-label">CMY (%)</div><div class="metric-value mono">${res.cmy.c}, ${res.cmy.m}, ${res.cmy.y}</div></div>
        <div class="metric-card accent"><div class="metric-label">CMYK (%)</div><div class="metric-value mono">${res.cmyk.c}, ${res.cmyk.m}, ${res.cmyk.y}, ${res.cmyk.k}</div></div>
        <div class="metric-card success"><div class="metric-label">HSV</div><div class="metric-value mono">${res.hsv.h}°, ${res.hsv.s}%, ${res.hsv.v}%</div></div>
      `;
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  container.querySelector('#cm-mode').addEventListener('change', (e) => {
    mode = e.target.value;
    runConversion();
  });
  container.querySelector('#cm-plate-style').addEventListener('change', (e) => {
    plateStyle = e.target.value;
    runConversion();
  });

  container.querySelector('#px-picker').addEventListener('input', (e) => {
    const hex = e.target.value;
    container.querySelector('#px-r').value = parseInt(hex.slice(1, 3), 16);
    container.querySelector('#px-g').value = parseInt(hex.slice(3, 5), 16);
    container.querySelector('#px-b').value = parseInt(hex.slice(5, 7), 16);
    calcPixel();
  });
  ['px-r', 'px-g', 'px-b'].forEach((id) => {
    container.querySelector(`#${id}`).addEventListener('input', calcPixel);
  });

  runConversion();
  calcPixel();
}

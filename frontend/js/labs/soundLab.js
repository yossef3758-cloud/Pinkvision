import { api, debounce } from '../api.js';
import { drawSignalPlot } from '../components/chartCanvas.js';
import { renderMetricStrip } from '../components/metricStrip.js';
import { showToast } from '../components/toast.js';
import { store } from '../state.js';

let audioCtx = null;

function playAudioTone({ freq, fs, gain, bits, mode }) {
  const AudioCtor = window.AudioContext || window.webkitAudioContext;
  if (!AudioCtor) {
    showToast('Web Audio API is unavailable in this browser.', 'error');
    return;
  }
  if (!audioCtx) audioCtx = new AudioCtor();
  if (audioCtx.state === 'suspended') audioCtx.resume();

  const sr = audioCtx.sampleRate;
  const duration = 1.2;
  const totalSamples = Math.floor(sr * duration);
  const buffer = audioCtx.createBuffer(1, totalSamples, sr);
  const data = buffer.getChannelData(0);
  const audibleFreq = freq * 60;
  const effectiveFs = fs * 60;
  const holdStep = Math.max(1, Math.round(sr / effectiveFs));
  const levels = Math.pow(2, bits);

  for (let i = 0; i < totalSamples; i++) {
    const t = mode === 'original' ? i / sr : (Math.floor(i / holdStep) * holdStep) / sr;
    let sample = Math.max(-1, Math.min(1, gain * Math.sin(2 * Math.PI * audibleFreq * t)));
    if (mode !== 'original') {
      const qIdx = Math.round(((sample + 1) / 2) * (levels - 1));
      sample = (qIdx / Math.max(1, levels - 1)) * 2 - 1;
    }
    data[i] = sample * 0.25;
  }

  const src = audioCtx.createBufferSource();
  src.buffer = buffer;
  src.connect(audioCtx.destination);
  src.start();
}

export function renderSoundLab(container) {
  let params = { freq: 5, fs: 25, gain: 1.0, bits: 3 };
  let lastSeries = null;

  container.innerHTML = `
    <section class="lab-header">
      <div>
        <div class="lab-eyebrow">Lab 2 • Digital Audio & Signal Processing</div>
        <h1 class="lab-title">Digital Sound, Nyquist Theorem, Aliasing & DAC Lab</h1>
        <p class="lab-subtitle">
          Synthesize a continuous sine signal, scale gain, sample at Fs, quantize into 2^b amplitude levels, and observe
          Zero-Order Hold DAC reconstruction with real-time Web Audio playback.
        </p>
      </div>
    </section>

    <div class="card">
      <div class="card-header">
        <h2 class="card-title">Signal Parameters & Audio Controls</h2>
        <div style="display:flex;flex-wrap:wrap;gap:8px;">
          <button type="button" id="snd-play-orig" class="btn btn-sm btn-soft">▶ Play Original (×60 Hz)</button>
          <button type="button" id="snd-play-quant" class="btn btn-sm btn-primary">▶ Play Sampled + Quantized</button>
          <button type="button" id="snd-aliasing" class="btn btn-sm">Aliasing Demo (f=12, Fs=15)</button>
          <button type="button" id="snd-reset" class="btn btn-sm">Reset Defaults</button>
          <a id="snd-wav-link" class="btn btn-sm" download>↓ Download WAV</a>
        </div>
      </div>

      <div class="controls-grid">
        <div class="control-field">
          <label class="control-label">Signal Frequency (f) <span class="control-value" id="val-freq">5 Hz</span></label>
          <input id="sl-freq" type="range" min="1" max="30" step="1" value="5" />
        </div>
        <div class="control-field">
          <label class="control-label">Sampling Rate (Fs) <span class="control-value" id="val-fs">25 Hz</span></label>
          <input id="sl-fs" type="range" min="4" max="80" step="1" value="25" />
        </div>
        <div class="control-field">
          <label class="control-label">Gain (Amplitude) <span class="control-value" id="val-gain">1.0×</span></label>
          <input id="sl-gain" type="range" min="0.2" max="2.2" step="0.1" value="1.0" />
        </div>
        <div class="control-field">
          <label class="control-label">Quantization Bit Depth <span class="control-value" id="val-bits">3 bits</span></label>
          <input id="sl-bits" type="range" min="1" max="8" step="1" value="3" />
        </div>
      </div>
    </div>

    <div id="snd-banner"></div>
    <div id="snd-metrics"></div>

    <div class="grid-2">
      <div class="card"><div class="card-title" style="margin-bottom:8px;">1. Analog Sine Wave & Gain</div><div class="chart-box"><canvas id="chart-analog" class="chart-canvas"></canvas></div></div>
      <div class="card"><div class="card-title" style="margin-bottom:8px;">2. Time-Axis Sampling (at Fs)</div><div class="chart-box"><canvas id="chart-sampling" class="chart-canvas"></canvas></div></div>
      <div class="card"><div class="card-title" style="margin-bottom:8px;">3. Amplitude Quantization (2^b levels)</div><div class="chart-box"><canvas id="chart-quant" class="chart-canvas"></canvas></div></div>
      <div class="card"><div class="card-title" style="margin-bottom:8px;">4. DAC Reconstruction (Zero-Order Hold)</div><div class="chart-box"><canvas id="chart-dac" class="chart-canvas"></canvas></div></div>
    </div>
  `;

  const slFreq = container.querySelector('#sl-freq');
  const slFs = container.querySelector('#sl-fs');
  const slGain = container.querySelector('#sl-gain');
  const slBits = container.querySelector('#sl-bits');

  function syncLabels() {
    slFreq.value = params.freq;
    slFs.value = params.fs;
    slGain.value = params.gain;
    slBits.value = params.bits;
    container.querySelector('#val-freq').textContent = `${params.freq} Hz`;
    container.querySelector('#val-fs').textContent = `${params.fs} Hz`;
    container.querySelector('#val-gain').textContent = `${Number(params.gain).toFixed(1)}×`;
    container.querySelector('#val-bits').textContent = `${params.bits} bits (${2 ** params.bits} lvls)`;
    container.querySelector('#snd-wav-link').href = api.soundWavUrl({ ...params, mode: 'quantized' });
  }

  async function runSim() {
    syncLabels();
    try {
      const res = await api.post('/labs/sound/simulate', params);
      lastSeries = res.series;

      const banner = container.querySelector('#snd-banner');
      if (res.is_aliasing) {
        banner.className = 'status-banner danger';
        banner.innerHTML = `<span>⚠ ALIASING DETECTED: Fs (${res.fs} Hz) ≤ 2f (${res.nyquist_min} Hz)</span><span>Apparent Folded Frequency: ${res.apparent_freq} Hz</span>`;
      } else if (res.clipping_detected) {
        banner.className = 'status-banner warning';
        banner.innerHTML = `<span>⚠ AMPLITUDE CLIPPING: Gain ${res.gain}× exceeds ±1.0 headroom</span><span>Nyquist OK: Fs (${res.fs}) > 2f (${res.nyquist_min})</span>`;
      } else {
        banner.className = 'status-banner success';
        banner.innerHTML = `<span>✓ Nyquist Satisfied: Fs (${res.fs} Hz) > 2f (${res.nyquist_min} Hz)</span><span>Clean reconstruction without aliasing</span>`;
      }

      renderMetricStrip(container.querySelector('#snd-metrics'), [
        { label: 'Quant Levels (2^b)', value: String(res.levels), tone: 'accent' },
        { label: 'Nyquist Min (2f)', value: `${res.nyquist_min} Hz`, tone: res.is_aliasing ? 'danger' : 'success' },
        { label: 'Quantization MSE', value: res.mse.toFixed(4), tone: 'accent' },
        { label: 'SQNR (dB)', value: res.sqnr_db === null ? '∞ dB' : `${res.sqnr_db} dB`, tone: 'accent' },
      ]);

      drawSignalPlot(container.querySelector('#chart-analog'), { series: lastSeries, stage: 'analog' });
      drawSignalPlot(container.querySelector('#chart-sampling'), { series: lastSeries, stage: 'sampling' });
      drawSignalPlot(container.querySelector('#chart-quant'), { series: lastSeries, stage: 'quantization' });
      drawSignalPlot(container.querySelector('#chart-dac'), { series: lastSeries, stage: 'dac' });

      store.set({ pythonCode: res.python_code, lastProcessedImage: null });
    } catch (err) {
      showToast(err.message, 'error');
    }
  }

  const debouncedRun = debounce(runSim, 80);
  [
    [slFreq, 'freq', Number],
    [slFs, 'fs', Number],
    [slGain, 'gain', Number],
    [slBits, 'bits', (v) => parseInt(v, 10)],
  ].forEach(([el, key, cast]) => {
    el.addEventListener('input', () => {
      params[key] = cast(el.value);
      syncLabels();
      debouncedRun();
    });
  });

  container.querySelector('#snd-play-orig').addEventListener('click', () => playAudioTone({ ...params, mode: 'original' }));
  container.querySelector('#snd-play-quant').addEventListener('click', () => playAudioTone({ ...params, mode: 'quantized' }));
  container.querySelector('#snd-aliasing').addEventListener('click', () => {
    params = { ...params, freq: 12, fs: 15 };
    runSim();
  });
  container.querySelector('#snd-reset').addEventListener('click', () => {
    params = { freq: 5, fs: 25, gain: 1.0, bits: 3 };
    runSim();
  });

  runSim();
}

import { api } from './api.js';
import { renderCodeDrawer } from './components/codeDrawer.js';
import { renderSidebar } from './components/sidebar.js';
import { showToast } from './components/toast.js';
import { renderTopbar } from './components/topbar.js';
import { renderColorModelsLab } from './labs/colorModelsLab.js';
import { renderDctLab } from './labs/dctLab.js';
import { renderHistogramLab } from './labs/histogramLab.js';
import { renderImageBasicsLab } from './labs/imageBasicsLab.js';
import { renderOopLab } from './labs/oopLab.js';
import { renderOverviewLab } from './labs/overview.js';
import { renderPinkVisionLab } from './labs/pinkvisionLab.js';
import { renderQuantizationLab } from './labs/quantizationLab.js';
import { renderSoundLab } from './labs/soundLab.js';
import { renderWaveletLab } from './labs/waveletLab.js';
import { store } from './state.js';

const LAB_RENDERERS = {
  overview: renderOverviewLab,
  oop: renderOopLab,
  sound: renderSoundLab,
  'image-basics': renderImageBasicsLab,
  histogram: renderHistogramLab,
  'color-models': renderColorModelsLab,
  quantization: renderQuantizationLab,
  dct: renderDctLab,
  wavelet: renderWaveletLab,
  pinkvision: renderPinkVisionLab,
};

function renderShell() {
  renderSidebar(navigateTo);
  renderTopbar({
    onUploadFile: handleUpload,
    onSelectSample: handleSampleSelect,
  });
  renderCodeDrawer();
}

function renderActiveLab() {
  const mainEl = document.getElementById('lab-main');
  const { activeLab, activeImage } = store.get();
  if (!activeImage && activeLab !== 'sound' && activeLab !== 'overview') {
    mainEl.innerHTML = `<div class="card">Loading sample workspace image…</div>`;
    return;
  }
  const fn = LAB_RENDERERS[activeLab] || renderOverviewLab;
  fn(mainEl, { onNavigate: navigateTo });
}

export function navigateTo(labId) {
  store.set({ activeLab: labId, lastProcessedImage: null });
  window.location.hash = labId;
  renderActiveLab();
}

async function handleUpload(file) {
  try {
    const res = await api.uploadImage(file);
    store.set({
      activeImage: res,
      lastProcessedImage: null,
    });
    showToast(`Loaded "${res.filename}" (${res.width}×${res.height})`, 'success');
    renderActiveLab();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

function handleSampleSelect(sampleId) {
  const sample = store.get().samples.find((s) => s.id === sampleId);
  if (!sample) return;
  store.set({
    activeImage: {
      image_id: sample.id,
      filename: sample.name,
      width: sample.width,
      height: sample.height,
      channels: sample.channels,
      shape: sample.shape,
      preview_base64: sample.preview_base64,
      is_sample: true,
    },
    lastProcessedImage: null,
  });
  renderActiveLab();
}

store.subscribe((_, patch) => {
  if (
    'activeLab' in patch ||
    'activeImage' in patch ||
    'samples' in patch ||
    'lastProcessedImage' in patch ||
    'codeDrawerOpen' in patch ||
    'mobileSidebarOpen' in patch ||
    'pythonCode' in patch
  ) {
    renderShell();
  }
});

async function bootstrap() {
  const hashLab = window.location.hash.replace('#', '');
  const initialLab = LAB_ROUTES_VALID(hashLab) ? hashLab : 'overview';
  store.set({ activeLab: initialLab });
  renderShell();

  try {
    const samples = await api.getSamples();
    const first = samples[0];
    store.set({
      samples,
      activeImage: first
        ? {
            image_id: first.id,
            filename: first.name,
            width: first.width,
            height: first.height,
            channels: first.channels,
            shape: first.shape,
            preview_base64: first.preview_base64,
            is_sample: true,
          }
        : null,
    });
    renderActiveLab();
  } catch (err) {
    showToast(`Failed to connect to backend: ${err.message}`, 'error');
  }
}

function LAB_ROUTES_VALID(id) {
  return Boolean(LAB_RENDERERS[id]);
}

bootstrap();

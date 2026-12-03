import { LAB_ROUTES } from '../router.js';
import { store } from '../state.js';

export function renderOverviewLab(container, { onNavigate }) {
  const { activeImage } = store.get();
  const shapeText = activeImage
    ? `(${activeImage.height}, ${activeImage.width}, ${activeImage.channels})`
    : 'Loading…';

  store.set({
    pythonCode:
      "import cv2\nimport numpy as np\n\n"
      + "# Active studio image loaded in FastAPI backend\n"
      + `img_shape = ${shapeText}\n`
      + "img_rgb = cv2.cvtColor(cv2.imread('image.png'), cv2.COLOR_BGR2RGB)\n"
      + "gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)",
  });

  const labs = LAB_ROUTES.filter((r) => r.id !== 'overview');

  container.innerHTML = `
    <section class="lab-header signature">
      <div>
        <div class="lab-eyebrow">Multimedia Processing SaaS Workspace</div>
        <h1 class="lab-title">Welcome to PinkVision Multimedia Studio</h1>
        <p class="lab-subtitle">
          Interactive Python-powered laboratories for Digital Sound, NumPy & OOP Pipelines, Color Models, Histograms,
          Quantization, 8×8 DCT Compression, Wavelet Transforms, plus the dedicated 11-Operation PinkVision Classic Studio.
        </p>
      </div>
    </section>

    <div class="metrics-strip">
      <div class="metric-card accent">
        <div class="metric-label">Active Image Shape</div>
        <div class="metric-value mono">${shapeText}</div>
      </div>
      <div class="metric-card success">
        <div class="metric-label">Interactive Labs</div>
        <div class="metric-value">9 Studios</div>
      </div>
      <div class="metric-card accent">
        <div class="metric-label">Python Engine</div>
        <div class="metric-value">OpenCV · PyWavelets</div>
      </div>
      <div class="metric-card accent">
        <div class="metric-label">Classic Notebook Ops</div>
        <div class="metric-value">11 / 11 Preserved</div>
      </div>
    </div>

    <div class="grid-3">
      ${labs
        .map(
          (lab) => `
        <article class="overview-card ${lab.featured ? 'featured' : ''}">
          <div>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
              <span class="nav-badge">${lab.badge}</span>
              <span class="nav-icon">${lab.icon}</span>
            </div>
            <h2 class="card-title" style="font-size:16px;margin-bottom:6px;">${lab.title}</h2>
            <p class="card-caption" style="margin:0;line-height:1.5;">${lab.description}</p>
          </div>
          <button type="button" class="btn ${lab.featured ? 'btn-primary' : 'btn-soft'}" data-open-lab="${lab.id}">
            Open Studio →
          </button>
        </article>
      `
        )
        .join('')}
    </div>
  `;

  container.querySelectorAll('[data-open-lab]').forEach((btn) => {
    btn.addEventListener('click', () => onNavigate(btn.dataset.openLab));
  });
}

import { triggerDataUriDownload } from '../api.js';

/**
 * Reusable Original vs. Processed viewer supporting Side-by-Side, Split-Curtain, and Single view.
 */
export function renderComparisonViewer(
  container,
  {
    originalSrc,
    processedSrc,
    originalLabel = 'Original Image',
    processedLabel = 'Processed Output',
    originalMeta = '',
    processedMeta = '',
    downloadFilename = 'pinkvision_result.png',
    mode = 'side-by-side',
  }
) {
  if (!container) return;
  let currentMode = mode;
  let splitPct = 50;

  function draw() {
    let bodyHtml = '';
    if (currentMode === 'split') {
      bodyHtml = `
        <div class="split-stage">
          <img class="split-base" src="${processedSrc}" alt="${processedLabel}" />
          <div class="split-overlay" style="clip-path: inset(0 ${100 - splitPct}% 0 0);">
            <img src="${originalSrc}" alt="${originalLabel}" />
          </div>
          <div class="split-divider" style="left:${splitPct}%;">
            <div class="split-knob">⇆</div>
          </div>
          <input type="range" min="0" max="100" value="${splitPct}" class="split-range-overlay" aria-label="Comparison split slider" />
        </div>
        <div style="display:flex;justify-content:space-between;max-width:680px;margin:8px auto 0;font-size:12px;font-weight:700;color:var(--text-muted);">
          <span>◀ ${originalLabel} ${originalMeta ? `(${originalMeta})` : ''}</span>
          <span>${processedLabel} ${processedMeta ? `(${processedMeta})` : ''} ▶</span>
        </div>
      `;
    } else if (currentMode === 'single') {
      bodyHtml = `
        <div class="image-slot">
          <div class="image-slot-header">
            <span>${processedLabel}</span>
            <span class="mono">${processedMeta}</span>
          </div>
          <div class="image-slot-body">
            <img src="${processedSrc}" alt="${processedLabel}" />
          </div>
        </div>
      `;
    } else {
      bodyHtml = `
        <div class="comparison-grid">
          <div class="image-slot">
            <div class="image-slot-header">
              <span>${originalLabel}</span>
              <span class="mono">${originalMeta}</span>
            </div>
            <div class="image-slot-body">
              <img src="${originalSrc}" alt="${originalLabel}" />
            </div>
          </div>
          <div class="image-slot">
            <div class="image-slot-header">
              <span>${processedLabel}</span>
              <span class="mono">${processedMeta}</span>
            </div>
            <div class="image-slot-body">
              <img src="${processedSrc}" alt="${processedLabel}" />
            </div>
          </div>
        </div>
      `;
    }

    container.innerHTML = `
      <div class="comparison-frame">
        <div class="card-header" style="margin-bottom:12px;">
          <div class="segmented" role="tablist">
            <button type="button" class="seg-btn ${currentMode === 'side-by-side' ? 'active' : ''}" data-cmode="side-by-side">Side by Side</button>
            <button type="button" class="seg-btn ${currentMode === 'split' ? 'active' : ''}" data-cmode="split">Split Slider</button>
            <button type="button" class="seg-btn ${currentMode === 'single' ? 'active' : ''}" data-cmode="single">Output Only</button>
          </div>
          <button type="button" class="btn btn-sm btn-soft" data-dl-btn>↓ Save PNG</button>
        </div>
        ${bodyHtml}
      </div>
    `;

    container.querySelectorAll('[data-cmode]').forEach((btn) => {
      btn.addEventListener('click', () => {
        currentMode = btn.dataset.cmode;
        draw();
      });
    });

    container.querySelector('[data-dl-btn]')?.addEventListener('click', () => {
      triggerDataUriDownload(processedSrc, downloadFilename);
    });

    const slider = container.querySelector('.split-range-overlay');
    if (slider) {
      slider.addEventListener('input', (e) => {
        splitPct = Number(e.target.value);
        const overlay = container.querySelector('.split-overlay');
        const divider = container.querySelector('.split-divider');
        if (overlay) overlay.style.clipPath = `inset(0 ${100 - splitPct}% 0 0)`;
        if (divider) divider.style.left = `${splitPct}%`;
      });
    }
  }

  draw();
}

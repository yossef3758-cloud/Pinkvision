import { triggerDataUriDownload } from '../api.js';
import { store } from '../state.js';

export function renderTopbar({ onUploadFile, onSelectSample }) {
  const topbar = document.getElementById('topbar');
  const { activeImage, samples, lastProcessedImage, lastProcessedFilename, codeDrawerOpen } = store.get();

  const imgBadge = activeImage
    ? `
      <div class="active-image-pill" title="${activeImage.filename}">
        <img src="${activeImage.preview_base64}" alt="${activeImage.filename}" />
        <div class="active-image-meta">
          <span class="active-image-name">${activeImage.filename}</span>
          <span class="active-image-dims tabular">${activeImage.height} × ${activeImage.width} × ${activeImage.channels}</span>
        </div>
      </div>
    `
    : `<span class="card-caption">Loading image…</span>`;

  const sampleOptions = samples
    .map(
      (s) =>
        `<option value="${s.id}" ${activeImage?.image_id === s.id ? 'selected' : ''}>${s.name} (${s.width}×${s.height})</option>`
    )
    .join('');

  topbar.innerHTML = `
    <div class="topbar-left">
      <button type="button" id="btn-mobile-menu" class="mobile-menu-btn" aria-label="Open navigation">☰</button>
      ${imgBadge}
    </div>
    <div class="topbar-right">
      <label class="control-field" style="flex-direction:row;align-items:center;gap:6px;">
        <select id="sample-select" class="select-input" aria-label="Sample image preset">
          ${activeImage && !activeImage.is_sample ? `<option value="" selected>Custom: ${activeImage.filename}</option>` : ''}
          ${sampleOptions}
        </select>
      </label>
      <input type="file" id="global-upload-input" accept="image/png,image/jpeg,image/webp,image/bmp" hidden />
      <button type="button" id="btn-upload-image" class="btn btn-soft">↑ Upload Image</button>
      <button type="button" id="btn-download-result" class="btn btn-primary" ${lastProcessedImage ? '' : 'disabled'}>↓ Download Result</button>
      <button type="button" id="btn-toggle-code" class="btn">${codeDrawerOpen ? '⟨/⟩ Hide Code' : '⟨/⟩ Python Code'}</button>
    </div>
  `;

  topbar.querySelector('#btn-mobile-menu')?.addEventListener('click', () => {
    store.set({ mobileSidebarOpen: !store.get().mobileSidebarOpen });
  });

  const fileInput = topbar.querySelector('#global-upload-input');
  topbar.querySelector('#btn-upload-image')?.addEventListener('click', () => fileInput?.click());
  fileInput?.addEventListener('change', (e) => {
    const file = e.target.files?.[0];
    if (file) onUploadFile(file);
  });

  topbar.querySelector('#sample-select')?.addEventListener('change', (e) => {
    if (e.target.value) onSelectSample(e.target.value);
  });

  topbar.querySelector('#btn-download-result')?.addEventListener('click', () => {
    triggerDataUriDownload(store.get().lastProcessedImage, lastProcessedFilename);
  });

  topbar.querySelector('#btn-toggle-code')?.addEventListener('click', () => {
    store.set({ codeDrawerOpen: !store.get().codeDrawerOpen });
  });
}

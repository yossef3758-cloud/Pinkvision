import { store } from '../state.js';
import { showToast } from './toast.js';

export function renderCodeDrawer() {
  const drawer = document.getElementById('code-drawer');
  const { pythonCode, codeDrawerOpen } = store.get();

  drawer.classList.toggle('collapsed', !codeDrawerOpen);

  drawer.innerHTML = `
    <div class="code-drawer-header">
      <div>
        <div class="card-title">Equivalent Python Code</div>
        <div class="card-caption">Synced with current parameters</div>
      </div>
      <div style="display:flex;gap:6px;">
        <button type="button" id="btn-copy-code" class="btn btn-sm btn-soft">Copy</button>
        <button type="button" id="btn-close-code" class="btn btn-sm">✕</button>
      </div>
    </div>
    <div class="code-drawer-body">
      <pre class="code-pre"><code id="python-code-block"></code></pre>
    </div>
  `;

  drawer.querySelector('#python-code-block').textContent = pythonCode || '';

  drawer.querySelector('#btn-copy-code')?.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(store.get().pythonCode || '');
      const btn = drawer.querySelector('#btn-copy-code');
      if (btn) btn.textContent = 'Copied ✓';
      showToast('Python snippet copied to clipboard', 'success');
      setTimeout(() => {
        if (btn) btn.textContent = 'Copy';
      }, 1400);
    } catch {
      showToast('Clipboard copy failed', 'error');
    }
  });

  drawer.querySelector('#btn-close-code')?.addEventListener('click', () => {
    store.set({ codeDrawerOpen: false });
  });
}

import { LAB_ROUTES } from '../router.js';
import { store } from '../state.js';

export function renderSidebar(onSelectLab) {
  const sidebar = document.getElementById('sidebar');
  const backdrop = document.getElementById('sidebar-backdrop');
  const { activeLab, mobileSidebarOpen } = store.get();

  sidebar.classList.toggle('open', mobileSidebarOpen);
  if (backdrop) {
    backdrop.hidden = !mobileSidebarOpen;
  }

  const groups = ['Workspace', 'Foundations', 'Analysis & Color', 'Compression & Transforms', 'Signature Studio'];
  const groupsHtml = groups
    .map((group) => {
      const items = LAB_ROUTES.filter((r) => r.group === group);
      return `
        <div class="nav-group">
          <div class="nav-group-label">${group}</div>
          ${items
            .map(
              (item) => `
              <button
                type="button"
                class="nav-item ${item.id === activeLab ? 'active' : ''}"
                data-lab-id="${item.id}"
              >
                <span class="nav-item-main">
                  <span class="nav-icon">${item.icon}</span>
                  <span>${item.shortTitle}</span>
                </span>
                <span class="nav-badge">${item.badge}</span>
              </button>
            `
            )
            .join('')}
        </div>
      `;
    })
    .join('');

  sidebar.innerHTML = `
    <div class="sidebar-brand">
      <img src="/assets/logo.svg" alt="PinkVision Logo" />
      <div>
        <div class="brand-title">PinkVision</div>
        <div class="brand-sub">Multimedia Studio</div>
      </div>
    </div>
    <nav class="sidebar-scroll" aria-label="Multimedia Laboratories">
      ${groupsHtml}
    </nav>
  `;

  sidebar.querySelectorAll('[data-lab-id]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.labId;
      store.set({ mobileSidebarOpen: false });
      onSelectLab(id);
    });
  });

  if (backdrop && !backdrop.dataset.bound) {
    backdrop.dataset.bound = '1';
    backdrop.addEventListener('click', () => store.set({ mobileSidebarOpen: false }));
  }
}

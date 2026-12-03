/**
 * Renders KPI metric strip from an array of { label, value, tone }.
 */
export function renderMetricStrip(container, items) {
  if (!container) return;
  container.className = 'metrics-strip';
  container.innerHTML = items
    .map(
      (m) => `
      <div class="metric-card ${m.tone || 'accent'}">
        <div class="metric-label">${m.label}</div>
        <div class="metric-value">${m.value}</div>
      </div>
    `
    )
    .join('');
}

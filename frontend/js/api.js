/**
 * Centralized REST API client communicating with the FastAPI backend.
 */
const API_BASE = '/api/v1';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (typeof err.detail === 'string') {
        message = err.detail;
      } else if (Array.isArray(err.detail) && err.detail.length > 0) {
        message = err.detail.map((d) => `${d.loc?.slice(-1)[0] || 'input'}: ${d.msg}`).join('; ');
      }
    } catch {
      // ignore json parse failure
    }
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  getSamples() {
    return request('/samples');
  },

  uploadImage(file) {
    const fd = new FormData();
    fd.append('file', file);
    return request('/images/upload', { method: 'POST', body: fd });
  },

  post(path, payload) {
    return request(path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  },

  get(path) {
    return request(path);
  },

  soundWavUrl(params) {
    const qs = new URLSearchParams(params).toString();
    return `${API_BASE}/labs/sound/export-wav?${qs}`;
  },
};

export function debounce(fn, delay = 140) {
  let timer = null;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}

export function triggerDataUriDownload(dataUri, filename = 'pinkvision_result.png') {
  if (!dataUri) return;
  const link = document.createElement('a');
  link.href = dataUri;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
}

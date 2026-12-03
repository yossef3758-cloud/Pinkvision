/**
 * Reactive central state store for PinkVision Multimedia Studio.
 */
const initialState = {
  activeLab: 'overview',
  samples: [],
  activeImage: null, // { image_id, filename, width, height, channels, shape, preview_base64, is_sample }
  lastProcessedImage: null, // data URI for global Download button
  lastProcessedFilename: 'pinkvision_result.png',
  pythonCode: '# Select a lab or adjust parameters to inspect the equivalent Python code.',
  codeDrawerOpen: typeof window !== 'undefined' ? window.innerWidth > 1280 : true,
  mobileSidebarOpen: false,
};

const listeners = new Set();

export const store = {
  get() {
    return initialState;
  },
  set(patch) {
    Object.assign(initialState, patch);
    listeners.forEach((fn) => fn(initialState, patch));
  },
  subscribe(fn) {
    listeners.add(fn);
    return () => listeners.delete(fn);
  },
};

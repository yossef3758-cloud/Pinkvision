/**
 * High-DPI Canvas 2D chart renderers for histograms and digital sound waveforms.
 */

function prepCanvas(canvas) {
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(300, Math.floor(rect.width || 560));
  const h = Math.max(180, Math.floor(rect.height || 210));
  canvas.width = w * dpr;
  canvas.height = h * dpr;
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  return { ctx, w, h };
}

export function drawHistogramChart(canvas, histData) {
  const { ctx, w, h } = prepCanvas(canvas);
  const pad = { top: 18, right: 16, bottom: 28, left: 48 };
  const plotW = w - pad.left - pad.right;
  const plotH = h - pad.top - pad.bottom;

  const { mode, bins, gray, r, g, b } = histData;
  const series = [];
  if (mode === 'grayscale' || mode === 'both') {
    series.push({ data: gray, stroke: '#4C1D95', fill: 'rgba(124, 58, 237, 0.16)', label: 'Gray' });
  }
  if (mode === 'rgb' || mode === 'both') {
    series.push({ data: r, stroke: '#E11D48', fill: 'rgba(225, 29, 72, 0.12)', label: 'R' });
    series.push({ data: g, stroke: '#059669', fill: 'rgba(5, 150, 105, 0.12)', label: 'G' });
    series.push({ data: b, stroke: '#2563EB', fill: 'rgba(37, 99, 235, 0.12)', label: 'B' });
  }

  let maxY = 1;
  series.forEach((s) => {
    s.data.forEach((v) => {
      if (v > maxY) maxY = v;
    });
  });

  // Grid lines
  ctx.strokeStyle = '#EDE4F5';
  ctx.lineWidth = 1;
  ctx.font = '11px "JetBrains Mono", monospace';
  ctx.fillStyle = '#6B5A82';
  for (let i = 0; i <= 4; i++) {
    const gy = pad.top + (plotH * i) / 4;
    ctx.beginPath();
    ctx.moveTo(pad.left, gy);
    ctx.lineTo(pad.left + plotW, gy);
    ctx.stroke();
    const val = Math.round(maxY * (1 - i / 4));
    ctx.fillText(String(val), 4, gy + 4);
  }

  // Draw curves/bars
  series.forEach((s) => {
    ctx.beginPath();
    const stepX = plotW / Math.max(1, bins);
    ctx.moveTo(pad.left, pad.top + plotH);
    s.data.forEach((val, idx) => {
      const x = pad.left + idx * stepX + stepX / 2;
      const y = pad.top + plotH - (val / maxY) * plotH;
      ctx.lineTo(x, y);
    });
    ctx.lineTo(pad.left + plotW, pad.top + plotH);
    ctx.closePath();
    ctx.fillStyle = s.fill;
    ctx.fill();

    ctx.beginPath();
    s.data.forEach((val, idx) => {
      const x = pad.left + idx * stepX + stepX / 2;
      const y = pad.top + plotH - (val / maxY) * plotH;
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = s.stroke;
    ctx.lineWidth = 2;
    ctx.stroke();
  });

  // X ticks
  ctx.fillStyle = '#6B5A82';
  [0, 64, 128, 192, 255].forEach((tick) => {
    const tx = pad.left + (tick / 255) * plotW;
    ctx.fillText(String(tick), tx - 8, h - 8);
  });
}

export function drawSignalPlot(canvas, { series, stage }) {
  const { ctx, w, h } = prepCanvas(canvas);
  const pad = { top: 14, right: 14, bottom: 22, left: 40 };
  const plotW = w - pad.left - pad.right;
  const plotH = h - pad.top - pad.bottom;

  const toX = (t) => pad.left + t * plotW;
  const toY = (y) => pad.top + ((1.15 - y) / 2.3) * plotH;

  // Axes & horizontal grid (-1, 0, +1)
  ctx.strokeStyle = '#EDE4F5';
  ctx.lineWidth = 1;
  ctx.font = '10.5px "JetBrains Mono", monospace';
  ctx.fillStyle = '#6B5A82';
  [-1, 0, 1].forEach((lvl) => {
    const gy = toY(lvl);
    ctx.beginPath();
    ctx.moveTo(pad.left, gy);
    ctx.lineTo(pad.left + plotW, gy);
    ctx.stroke();
    ctx.fillText(lvl.toFixed(0), 10, gy + 3);
  });

  if (stage === 'quantization') {
    ctx.strokeStyle = 'rgba(124, 58, 237, 0.22)';
    ctx.setLineDash([4, 4]);
    series.quant_levels.forEach((ql) => {
      const gy = toY(ql);
      ctx.beginPath();
      ctx.moveTo(pad.left, gy);
      ctx.lineTo(pad.left + plotW, gy);
      ctx.stroke();
    });
    ctx.setLineDash([]);
  }

  // Reference analog sine
  ctx.beginPath();
  series.t_analog.forEach((t, i) => {
    const x = toX(t);
    const y = toY(series.y_analog[i]);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.strokeStyle = stage === 'analog' ? '#EC4899' : 'rgba(236, 72, 153, 0.35)';
  ctx.lineWidth = stage === 'analog' ? 2.4 : 1.5;
  ctx.stroke();

  if (stage === 'sampling') {
    series.t_sampled.forEach((t, i) => {
      const x = toX(t);
      const y = toY(series.y_sampled[i]);
      ctx.strokeStyle = '#7C3AED';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(x, toY(0));
      ctx.lineTo(x, y);
      ctx.stroke();
      ctx.fillStyle = '#7C3AED';
      ctx.beginPath();
      ctx.arc(x, y, 3.6, 0, Math.PI * 2);
      ctx.fill();
    });
  } else if (stage === 'quantization') {
    series.t_sampled.forEach((t, i) => {
      const x = toX(t);
      const yS = toY(series.y_sampled[i]);
      const yQ = toY(series.y_quantized[i]);
      ctx.strokeStyle = '#D97706';
      ctx.beginPath();
      ctx.moveTo(x, yS);
      ctx.lineTo(x, yQ);
      ctx.stroke();
      ctx.fillStyle = '#BE185D';
      ctx.beginPath();
      ctx.arc(x, yQ, 3.8, 0, Math.PI * 2);
      ctx.fill();
    });
  } else if (stage === 'dac') {
    ctx.beginPath();
    series.t_dac.forEach((t, i) => {
      const x = toX(t);
      const y = toY(series.y_dac[i]);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = '#7C3AED';
    ctx.lineWidth = 2.3;
    ctx.stroke();
  }
}

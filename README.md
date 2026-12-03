# PinkVision Multimedia Studio

An interactive educational multimedia processing web studio built with **FastAPI** (Python), **OpenCV**, **NumPy**, **Pillow**, **PyWavelets**, and a custom **Pink, Purple & White SaaS** frontend (**HTML5 / CSS3 / Vanilla ES6+ JavaScript**).

It provides **9 interactive laboratories** — including a dedicated **PinkVision 11-Operation Classic Studio** that preserves every algorithm from `PinkVision_Image_Processing_Studio.ipynb.txt` verbatim.

---

## Features & Laboratories

1. **Studio Overview** — Workspace summary, active image shape, and quick launcher for all 9 studios.
2. **Lab 1 — Python & OOP Lab** — Interactive NumPy `[y, x]` pixel RGB/BGR inspector and polymorphic `ImageFilter` (`GrayscaleFilter`, `InvertFilter`, `ThresholdFilter`, `RotateFilter`, `QuantizeFilter`) pipeline builder.
3. **Lab 2 — Digital Sound Lab** — Sine wave synthesis, gain/clipping, time-axis sampling (`Fs`), Nyquist theorem & aliasing detection, uniform bit-depth quantization (`MSE`, `SQNR`), Zero-Order Hold DAC reconstruction, Web Audio playback, and `.wav` download.
4. **Lab 3 — Digital Image Processing Lab** — RGB to Grayscale, Binary Thresholding, Cropping, Resizing, Rotation (`0° / 90° / 180° / 270°`), and OpenCV BGR channel-swap demonstration.
5. **Lab 4 — Histogram Lab** — Grayscale and RGB histograms (`cv2.calcHist`), adjustable bins (`16 / 32 / 64 / 256`), ROI region masking, and `hist.sum() == masked_pixels` conservation check.
6. **Lab 5 — Color Models Lab** — RGB to CMY, CMYK (ink-tinted & density plates), lossless CMYK→RGB verification, HSV channel separation, and a live single-pixel RGB calculator.
7. **Lab 6 — Image Quantization Lab** — Adjustable bit depth (`1-bit` to `8-bit`), 6-depth visual grid, `MSE` & `PSNR`, and a 1D array quantization sandbox.
8. **Lab 7 — DCT & IDCT Lab** — 8×8 block 2D DCT spectrum, adjustable coefficient threshold `T`, sparsity/`MSE`/`PSNR` metrics, IDCT reconstruction, and a clickable 8×8 block inspector.
9. **Lab 8 — Wavelet Transform Lab** — Single and multi-level 2D DWT/IDWT (`db5` & `haar`), detail coefficient thresholding, 4-band & Mallat pyramid views, and a 2×2 Haar block sandbox.
10. **Lab 9 — PinkVision 11-Op Classic Studio** — Preserves all 11 original operations from `PinkVision_Image_Processing_Studio.ipynb.txt`:
    - `RGB to CMY`
    - `RGB to CMYK`
    - `RGB to HSV`
    - `DWT Decomposition`
    - `DWT Reconstruction`
    - `Multi-Level DWT`
    - `Multi-Level Reconstruction`
    - `Image Cropping`
    - `Image Resizing` (`1/5` grayscale)
    - `Image Rescaling` (`25% / 50% / 75%` grayscale)
    - `Image Quantization` (`32 / 16 / 8 / 4` levels)

Every lab supports image uploads, built-in sample presets, Side-by-Side / Split-Curtain comparison views, PNG/WAV downloads, and a live parameter-synced **Equivalent Python Code** drawer.

---

## Project Structure

```text
pinkvision/
├── PinkVision_Image_Processing_Studio.ipynb.txt   # Original Colab notebook (unmodified)
├── PROJECT_ANALYSIS.md                            # Reference & notebook analysis
├── ARCHITECTURE.md                                # Architecture, UI/UX & roadmap
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py                                # FastAPI app & static frontend mount
│   │   ├── config.py
│   │   ├── processing/                            # Pure Python DSP & image modules
│   │   ├── routers/                               # /api/v1 REST endpoints
│   │   ├── schemas/                               # Pydantic validation models
│   │   ├── samples/                               # Built-in sample PNG presets
│   │   └── utils/                                 # Image I/O, LRU cache, metrics, codegen
│   └── tests/                                     # Pytest unit & API test suite
└── frontend/
    ├── index.html
    ├── assets/logo.svg
    ├── css/                                       # Pink/Purple/White SaaS design tokens & layout
    └── js/                                        # State store, API client, components & 9 labs
```

---

## Quick Start (Windows PowerShell)

### 1. First-Time Setup (if `.venv` does not exist yet)

```powershell
cd c:\Users\Nour\Desktop\pinkvision
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

### 2. Run the Application

```powershell
cd c:\Users\Nour\Desktop\pinkvision
$env:PYTHONPATH = "c:\Users\Nour\Desktop\pinkvision\backend"
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then open in your browser:
- **Studio UI:** http://127.0.0.1:8000
- **API Swagger Docs:** http://127.0.0.1:8000/docs

---

## Running Tests

```powershell
cd c:\Users\Nour\Desktop\pinkvision
$env:PYTHONPATH = "c:\Users\Nour\Desktop\pinkvision\backend"
backend\.venv\Scripts\python.exe -m pytest backend\tests -v
```

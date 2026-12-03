# PinkVision Multimedia Studio — Technical Architecture & UI/UX Plan

> **Scope of this Document:** Complete technical blueprint covering (1) Frontend & Backend Architecture, folder structure, REST API contracts, processing modules, and data flow; (2) Original SaaS Pink/Purple/White UI/UX Design System; and (3) Phased Implementation & Testing Roadmap.
>
> **Status:** Planning Phase Only — no application source code has been created yet.

---

## 1. Technical Architecture

### 1.1 Architectural Overview

PinkVision Multimedia Studio follows a decoupled **Client–Server REST Architecture**:

- **Backend (`FastAPI` + Python 3.10+):** Owns all numerical computation, image processing (`OpenCV`, `NumPy`, `Pillow`, `PyWavelets`), 1D audio DSP simulation (`NumPy`), OOP filter execution, metric calculation (`MSE`, `PSNR`, `SQNR`, sparsity, histogram conservation), and deterministic Equivalent Python Code generation.
- **Frontend (Vanilla HTML5 + CSS3 + Modular ES6+ JavaScript):** Owns the original Pink/Purple/White SaaS dashboard shell, state store, responsive sidebar navigation, interactive canvases/charts, Web Audio API tone playback, split-curtain image comparison viewer, and REST communication via `fetch`.
- **Serving Strategy:** During development and production, FastAPI can expose `/api/v1/...` endpoints with CORS configured and optionally serve the static `frontend/` bundle from a single Uvicorn origin, or run independently alongside a static dev server.

### 1.2 Required Libraries & Technical Justifications

#### Backend Dependencies (`backend/requirements.txt`)

| Library | Role | Justification |
|---|---|---|
| `fastapi` | REST API framework, OpenAPI docs, Pydantic validation | Requested backend framework |
| `uvicorn[standard]` | ASGI server to run FastAPI | Standard production/dev runner for FastAPI |
| `python-multipart` | Parses `multipart/form-data` image uploads | **Technically necessary:** FastAPI requires `python-multipart` to accept `UploadFile` binary uploads |
| `pydantic` | Request/response schemas & explicit parameter validation | Bundled with FastAPI; prevents silent parsing bugs |
| `numpy` | Matrix operations, quantization, DCT/audio DSP, clipping | Requested core library |
| `opencv-python-headless` | Color conversions, `calcHist`, `resize`, `rotate`, `dct`/`idct`, `threshold` | Requested core library (`-headless` avoids GUI/X11 server overhead) |
| `pillow` | Robust image decoding (`BytesIO` -> RGB `uint8`) & PNG encoding | Requested core library |
| `PyWavelets` (`pywt`) | `dwt2`, `idwt2`, `wavedec2`, `waverec2` (`haar`, `db5`) | Requested core library |
| `pytest` + `httpx` *(dev/test)* | Automated unit tests for algorithms & FastAPI endpoint tests | **Technically necessary** to verify every operation and HTTP status code |

> **Why `matplotlib`, `ipywidgets`, and `google.colab` are NOT in `requirements.txt`:** Server-side plotting introduces heavy memory/rendering latency. Instead, the backend returns crisp PNG image bytes (base64/download) and raw JSON numerical arrays (`bins`, `counts`, `waveform_samples`, `8x8` matrices) so the frontend renders sharp, responsive HTML5 Canvas/SVG visualizations.

#### Frontend Dependencies
- **Zero external npm build step required** (pure HTML5, CSS3, ES6 Modules) — guarantees instant startup, zero bundler fragility, and full adherence to HTML/CSS/JS requirements.
- Browser-native **HTML5 Canvas 2D**, **SVG**, and **Web Audio API** (`AudioContext`, `AudioBufferSourceNode`) handle all interactive plots, pixel/block hover inspection, and audible sine/quantized audio playback.

---

### 1.3 Scalable Folder & File Structure

```text
pinkvision/
├── PinkVision_Image_Processing_Studio.ipynb.txt   # Original notebook (UNMODIFIED)
├── PROJECT_ANALYSIS.md                            # Phase 0 analysis document
├── ARCHITECTURE.md                                # Phase 0 architecture & UI/UX plan
│
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                                # FastAPI app factory, CORS, exception handlers, static mount
│   │   ├── config.py                              # App settings (max upload MB, allowed MIME, sample dir)
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── common.py                          # ImageMeta, ProcessingMetrics, ErrorResponse
│   │   │   ├── oop.py                             # PixelInspectRequest, PipelineStep, PipelineResponse
│   │   │   ├── sound.py                           # SoundSimRequest, SoundSimResponse
│   │   │   ├── image_basics.py                    # ImageBasicsRequest, ImageBasicsResponse
│   │   │   ├── histogram.py                       # HistogramRequest, HistogramResponse
│   │   │   ├── color_models.py                    # ColorModelRequest, PixelCalcRequest, ColorModelResponse
│   │   │   ├── quantization.py                    # QuantizeRequest, Array1DRequest, QuantizeResponse
│   │   │   ├── dct.py                             # DctRequest, DctBlockRequest, DctResponse
│   │   │   ├── wavelet.py                         # WaveletRequest, Haar2x2Request, WaveletResponse
│   │   │   └── pinkvision.py                      # PinkVisionOpRequest, PinkVisionOpResponse
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   ├── image_io.py                        # Decode UploadFile/sample -> RGB uint8; encode RGB -> PNG base64/bytes
│   │   │   ├── image_store.py                     # Bounded in-memory LRU cache (image_id -> RGB ndarray) + sample loader
│   │   │   ├── metrics.py                         # Shared MSE, PSNR, SQNR, sparsity calculators
│   │   │   └── codegen.py                         # Deterministic Equivalent Python Code builders per lab
│   │   ├── processing/
│   │   │   ├── __init__.py
│   │   │   ├── oop_filters.py                     # Real ImageFilter ABC + subclasses (Grayscale, Invert, Threshold, Rotate, Quantize)
│   │   │   ├── sound_dsp.py                       # Sine synth, gain/clipping, sampling, aliasing, quantization, ZOH DAC, WAV export
│   │   │   ├── image_basics.py                    # Grayscale, Binary Threshold, Crop, Resize, Rotate, BGR Trap
│   │   │   ├── histogram_ops.py                   # Grayscale/RGB calcHist, ROI mask generator, conservation check
│   │   │   ├── color_models.py                    # CMY, CMYK, HSV channel generators, CMYK->RGB verify, pixel calculator
│   │   │   ├── quantization.py                    # 1..8-bit image quantizer + 1D np.linspace/digitize array quantizer
│   │   │   ├── dct_ops.py                         # 8x8 block align, -128 shift, cv2.dct/idct, log spectrum, block inspector
│   │   │   ├── wavelet_ops.py                     # Haar/db5 single & multi-level DWT/IDWT, detail thresholding, 2x2 Haar math
│   │   │   └── pinkvision_classic.py              # Verbatim 11 notebook operations + wavelet_display + channels_grid
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── assets.py                          # /samples, /images/upload, /images/{image_id}/download
│   │   │   ├── oop.py                             # /labs/oop/*
│   │   │   ├── sound.py                           # /labs/sound/*
│   │   │   ├── image_basics.py                    # /labs/image-basics/*
│   │   │   ├── histogram.py                       # /labs/histogram/*
│   │   │   ├── color_models.py                    # /labs/color-models/*
│   │   │   ├── quantization.py                    # /labs/quantization/*
│   │   │   ├── dct.py                             # /labs/dct/*
│   │   │   ├── wavelet.py                         # /labs/wavelet/*
│   │   │   └── pinkvision.py                      # /labs/pinkvision/*
│   │   └── samples/                               # Generated or curated built-in sample PNGs (flowers/harbor/lake/grid)
│   └── tests/
│       ├── conftest.py
│       ├── test_pinkvision_classic.py             # Exact mathematical parity tests for all 11 notebook operations
│       ├── test_labs_processing.py                # Unit tests for Labs 1–8 algorithms & edge cases
│       └── test_api_endpoints.py                  # FastAPI TestClient integration + validation error tests
│
└── frontend/
    ├── index.html                                 # App shell mount point
    ├── assets/
    │   └── logo.svg                               # Original PinkVision SVG mark
    ├── css/
    │   ├── tokens.css                             # Pink/purple/white CSS variables, typography, shadows, radii
    │   ├── base.css                               # Reset, typography scale, scrollbars, focus states
    │   ├── layout.css                             # SaaS shell: collapsible sidebar, workspace topbar, grid, drawers
    │   ├── components.css                         # Cards, sliders, segmented controls, pills, comparison slider, code drawer
    │   └── responsive.css                         # Tablet/mobile breakpoints & touch ergonomics
    └── js/
        ├── main.js                                # Bootstrap app, load samples, bind global events
        ├── state.js                               # Reactive pub/sub store (activeImageId, activeLab, pythonCode, theme/sidebar)
        ├── api.js                                 # Centralized fetch wrapper, FormData upload, error normalization
        ├── router.js                              # Hash/state view switcher across Overview + 9 Labs
        ├── components/
        │   ├── sidebar.js                         # Collapsible grouped navigation
        │   ├── topbar.js                          # Image upload, sample dropdown, dimensions pill, download, code toggle
        │   ├── comparisonViewer.js                # Side-by-side, split-curtain slider, & zoomable single view
        │   ├── chartCanvas.js                     # High-DPI Canvas renderer for histograms & 4-stage audio waveforms
        │   ├── metricStrip.js                     # Reusable KPI metric cards
        │   ├── codeDrawer.js                      # Equivalent Python Code viewer with syntax tinting & Copy button
        │   └── toast.js                           # Non-intrusive error/success notifications
        └── labs/
            ├── overview.js                        # Studio home dashboard & 9 lab cards
            ├── oopLab.js                          # Lab 1: Pixel RGB/BGR click inspector + OOP filter pipeline builder
            ├── soundLab.js                        # Lab 2: Sliders, 4 waveform plots, Nyquist banner, Web Audio playback
            ├── imageBasicsLab.js                  # Lab 3: Grayscale, Binary Threshold, Crop, Resize, Rotate
            ├── histogramLab.js                    # Lab 4: Grayscale/RGB histograms, bins, ROI mask overlay
            ├── colorModelsLab.js                  # Lab 5: CMY/CMYK/HSV channels + single-pixel calculator
            ├── quantizationLab.js                 # Lab 6: 1–8 bit slider, depth grid, MSE/PSNR + 1D array sandbox
            ├── dctLab.js                          # Lab 7: 8x8 DCT spectrum, threshold T, clickable 8x8 block tables
            ├── waveletLab.js                      # Lab 8: Haar/db5, level 1–3, threshold, 4-band/pyramid + 2x2 Haar
            └── pinkvisionLab.js                   # Lab 9: Dedicated 11-Operation Classic Notebook Studio
```

---

### 1.4 Backend Processing Modules & Responsibilities

1. **`utils/image_io.py` & `utils/image_store.py`:**
   - Accepts uploaded PNG/JPG/WEBP files (size-capped, e.g., 15 MB), converts safely to `RGB uint8` via `Image.open(BytesIO(data)).convert("RGB")`.
   - Assigns an `image_id` in a bounded LRU cache (e.g., max 32 active images in memory) so interactive slider drags don't re-upload multi-megabyte image bytes on every request! Every lab endpoint accepts `image_id` (or optional direct file fallback).
   - Encodes processed `np.ndarray` to base64 PNG data URI for instant UI preview and raw PNG bytes for downloads.
2. **`processing/pinkvision_classic.py`:**
   - Contains `wavelet_display`, `channels_grid`, and the exact 11 operations from `PinkVision_Image_Processing_Studio.ipynb.txt` with zero algorithmic alteration.
   - Enforces exact crop bounds, DWT `max_level` checks, `cv2.INTER_AREA`, `1e-10` CMYK guard, and returns `(processed_rgb, metadata)` plus matching Python code.
3. **`processing/oop_filters.py`:**
   - Defines an abstract base class `ImageFilter(ABC)` with `@abstractmethod def apply(self, img: np.ndarray) -> np.ndarray` and concrete subclasses (`GrayscaleFilter`, `InvertFilter`, `ThresholdFilter`, `RotateFilter`, `QuantizeFilter`).
   - Executes pipelines step-by-step, logging exact intermediate `.shape` and `.dtype` (e.g., `(H, W)` for grayscale vs `(H, W, 3)` for RGB) and returning final displayable RGB PNG.
4. **`processing/sound_dsp.py`:**
   - Generates continuous reference curve (`t_analog`, `y_analog`), sampled instants (`t_sampled`, `y_sampled`), quantized values (`y_quantized`), ZOH staircase (`t_dac`, `y_dac`), aliasing frequency `abs(f - round(f / fs) * fs)`, `MSE`, and `SQNR (dB)`.
   - Provides a `/labs/sound/export-wav` endpoint to download a real synthesized `.wav` file using Python's built-in `wave` module.
5. **`processing/image_basics.py`, `histogram_ops.py`, `color_models.py`, `quantization.py`, `dct_ops.py`, `wavelet_ops.py`:**
   - Clean, single-responsibility pure functions returning typed result dictionaries (processed image arrays, sub-band/channel arrays, real metric numbers, and plot series).

---

### 1.5 REST API Endpoints Specification

Base Prefix: `/api/v1`

| Group | Method & Path | Request Payload | Response Payload |
|---|---|---|---|
| **Health** | `GET /health` | — | `{ status: "ok", version }` |
| **Assets** | `GET /samples` | — | List of sample presets `{ id, name, category, shape, thumbnail_url }` |
| **Assets** | `POST /images/upload` | `multipart/form-data` (`file`) | `{ image_id, filename, width, height, channels, preview_base64 }` |
| **Assets** | `GET /images/{image_id}/original` | — | Raw PNG image stream |
| **Lab 1: OOP** | `POST /labs/oop/inspect` | `{ image_id, x, y }` | `{ shape, dtype, coords: [y, x], rgb: [r,g,b], bgr: [b,g,r], python_code }` |
| **Lab 1: OOP** | `POST /labs/oop/pipeline` | `{ image_id, steps: [{type, params}] }` | `{ processed_image, trace: [{step, class_name, shape, dtype}], python_code }` |
| **Lab 2: Sound** | `POST /labs/sound/simulate` | `{ freq, fs, gain, bits }` | `{ nyquist_min, is_aliasing, apparent_freq, levels, mse, sqnr_db, series: {...}, python_code }` |
| **Lab 2: Sound** | `GET /labs/sound/export-wav` | Query: `freq, fs, gain, bits, mode` | `audio/wav` downloadable stream |
| **Lab 3: Basics** | `POST /labs/image-basics/process` | `{ image_id, mode, threshold, scale_pct, angle, crop: {x1,y1,x2,y2} }` | `{ processed_image, input_shape, output_shape, metrics, python_code }` |
| **Lab 4: Histogram** | `POST /labs/histogram/analyze` | `{ image_id, mode, bins, mask_preset, mask_rect }` | `{ overlay_image, hist_data: {bin_edges, gray, r, g, b}, metrics: {total_pixels, masked_pixels, hist_sum, mean_intensity}, python_code }` |
| **Lab 5: Color** | `POST /labs/color-models/convert` | `{ image_id, mode, plate_style }` | `{ main_image, plates: [{label, image}], metrics: {avg_c, avg_m, avg_y, avg_k, max_recon_error}, python_code }` |
| **Lab 5: Color** | `POST /labs/color-models/pixel` | `{ r, g, b }` | `{ cmy, cmyk, hsv, hex }` |
| **Lab 6: Quantization** | `POST /labs/quantization/process` | `{ image_id, bits, view_mode }` | `{ processed_image, grid_images?, metrics: {bits, levels, bit_reduction_pct, mse, psnr_db}, python_code }` |
| **Lab 6: Quantization** | `POST /labs/quantization/array1d` | `{ values: number[] }` | `{ input, bit_3, bit_2, bit_1 }` (with strict HTTP 422 validation) |
| **Lab 7: DCT** | `POST /labs/dct/process` | `{ image_id, threshold, block_row, block_col }` | `{ original_aligned, spectrum_image, reconstructed_image, block_data: {dct_8x8, pixels_8x8}, metrics: {aligned_shape, zeros_before, zeros_after, sparsity_pct, mse, psnr_db}, python_code }` |
| **Lab 8: Wavelet** | `POST /labs/wavelet/process` | `{ image_id, wavelet, level, threshold, view_mode }` | `{ grid_image, reconstructed_image, pyramid_image?, metrics: {wavelet, subband_shape, details_zeroed_pct, mse, psnr_db}, python_code }` |
| **Lab 8: Wavelet** | `POST /labs/wavelet/haar2x2` | `{ matrix: [[a,b],[c,d]] }` | `{ cA, cH, cV, cD }` |
| **Lab 9: PinkVision** | `GET /labs/pinkvision/operations` | — | Metadata schema for all 11 notebook operations & parameter definitions |
| **Lab 9: PinkVision** | `POST /labs/pinkvision/process` | `{ image_id, operation, crop: {x1,y1,x2,y2}, scale, levels }` | `{ original_image, processed_image, operation, metadata: {input_shape, output_shape, ...}, python_code }` |

---

### 1.6 Frontend–Backend Data Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as "Frontend Lab View & Controls"
    participant Store as "State Store (image_id, params)"
    participant API as "FastAPI Router (/api/v1/...)"
    participant Proc as "Python Processing Module"

    User->>UI: Upload image or pick Sample Preset
    UI->>API: POST /api/v1/images/upload (or GET /samples)
    API-->>Store: Returns image_id + dimensions + preview
    User->>UI: Adjust slider / select operation
    Note over UI: Debounced (120–180ms) for smooth dragging
    UI->>API: POST /api/v1/labs/{lab}/{action} with {image_id, params}
    API->>Proc: Validate Pydantic schema & fetch RGB array from cache
    Proc-->>API: Return processed ndarray + metrics + synced Python code
    API-->>UI: JSON { processed_image (PNG base64), metrics, python_code }
    UI->>UI: Update Comparison Viewer, Charts, Metric Cards & Code Drawer
```

---

## 2. Original UI/UX Design System (Pink, Purple & White SaaS)

> **Design Identity:** A crisp, modern educational SaaS studio built from scratch—**not** modeled on the reference site's layout, dark/teal theme, or horizontal week-tab bar.

### 2.1 Visual Identity & Color Palette

| Token | Hex | Usage |
|---|---|---|
| `--bg-canvas` | `#FAF8FC` | Main app background (soft tinted white-lavender) |
| `--bg-surface` | `#FFFFFF` | Cards, panels, comparison frame, code drawer |
| `--bg-subtle` | `#F4EDF9` | Secondary cards, sidebar active hover, metric chips |
| `--border-soft` | `#E9DDF3` | Crisp 1px card & divider borders |
| `--pink-primary` | `#EC4899` | Primary CTAs, active slider thumbs, PinkVision badges |
| `--pink-deep` | `#BE185D` | Hover states, high-contrast pink accents |
| `--purple-primary` | `#7C3AED` | Secondary accents, transform highlights, active nav indicator |
| `--purple-deep` | `#4C1D95` | Deep brand anchor, sidebar header badge |
| `--brand-gradient` | `linear-gradient(135deg, #EC4899 0%, #7C3AED 100%)` | Hero accent strip, primary action pills, progress indicators |
| `--text-primary` | `#1E1030` | High-contrast plum-charcoal headings & body text |
| `--text-muted` | `#6B5A82` | Labels, captions, helper hints |
| `--status-success` | `#10B981` | Nyquist OK, verification checks passed |
| `--status-warning` | `#F59E0B` | Aliasing / clipping / high-distortion alerts |
| `--status-danger` | `#E11D48` | Invalid parameters / crop boundary errors |

### 2.2 Typography

- **UI Sans:** `'Plus Jakarta Sans', 'Inter', system-ui, -apple-system, sans-serif` — clean geometric proportions, tabular numbers (`font-variant-numeric: tabular-nums`) on all metrics and slider readouts.
- **Code & Matrices:** `'JetBrains Mono', 'Fira Code', ui-monospace, monospace` — used in the Equivalent Python Code drawer, pixel `[y, x]` coordinates, and the 8×8 DCT coefficient tables.

### 2.3 Main Dashboard & Sidebar Layout

```text
+-------------------+-------------------------------------------------------------+
|  PINKVISION       |  Top Workspace Bar: [Active Image Pill] [Upload] [Samples v]|
|  Multimedia Studio|  [Download Result] [Python Code Drawer Toggle]              |
+-------------------+------------------------------------+------------------------+
|  SIDEBAR NAV      |  LAB WORKBENCH (Scrollable Main)   |  EQUIVALENT PYTHON     |
|  - Studio Home    |                                    |  CODE DRAWER           |
|                   |  +------------------------------+  |  (Collapsible)         |
|  FOUNDATIONS      |  | Lab Header & Concept Brief   |  |                        |
|  - Python & OOP   |  +------------------------------+  |  import cv2            |
|  - Digital Sound  |  | Parameter Controls Card      |  |  import pywt           |
|  - Image Basics   |  | (Only relevant inputs shown) |  |  ...                   |
|                   |  +------------------------------+  |  [Copy Code]           |
|  ANALYSIS & COLOR |  | Interactive Canvas /         |  |                        |
|  - Histogram      |  | Split-Curtain Comparison     |  |                        |
|  - Color Models   |  +------------------------------+  |                        |
|                   |  | Live Metrics KPI Strip       |  |                        |
|  TRANSFORMS       |  +------------------------------+  |                        |
|  - Quantization   |                                    |                        |
|  - DCT & IDCT     |                                    |                        |
|  - Wavelet (DWT)  |                                    |                        |
|                   |                                    |                        |
|  SIGNATURE STUDIO |                                    |                        |
|  * PinkVision 11  |                                    |                        |
+-------------------+------------------------------------+------------------------+
```

### 2.4 Reusable Components & Individual Lab Blueprints

1. **Image Comparison Interface (`comparisonViewer.js`):**
   - Three toggleable inspection modes: **Side-by-Side**, **Interactive Split-Curtain Slider** (drag handle across original vs. processed), and **Single Processed View**.
   - Supports **Download PNG** directly from the viewer toolbar and displays exact `H × W × C` badges under each frame.
2. **Charts & Visualizations (`chartCanvas.js`):**
   - **Histogram Lab:** Smooth filled translucent curves/bars (`#6B5A82` for Gray, `#EF4444`/`#10B981`/`#3B82F6` for R/G/B) with hover tooltip showing bin range and exact pixel count.
   - **Digital Sound Lab:** 4 stacked crisp signal charts (Continuous Sine + Clipping bounds, Discrete Sample Stem Plot, Quantization Staircase Levels, Zero-Order Hold DAC Reconstruction) with Web Audio Play buttons and WAV download.
3. **Contextual Lab Layouts:**
   - **Python & OOP Lab:** Split canvas (clickable pixel crosshair + magnified RGB/BGR swatch card) paired with a drag/click OOP Pipeline Stack builder showing live shape transitions per filter step.
   - **Digital Image Processing Lab:** Contextual control drawer—Crop sliders/inputs only appear when `Crop` is active; Threshold slider only when `Binary Threshold` is active; Angle buttons only when `Rotate` is active.
   - **Color Models Lab:** Top comparison + 4-card ink/channel plate grid + bottom **Live RGB Pixel Calculator** card with color swatch, sliders/inputs, and CMY/CMYK/HSV pills.
   - **Image Quantization Lab:** 1–8 bit step slider + toggle between Comparison Slider and 6-Card Bit-Depth Matrix (`8, 5, 4, 3, 2, 1-bit`) + 1D Array Quantizer micro-lab.
   - **DCT & IDCT Lab:** 3-panel visual row (`Aligned Original`, `Log DCT Spectrum`, `IDCT Reconstructed`) with synchronized hover/click block highlight driving a side-by-side 8×8 numerical heatmap table.
   - **Wavelet Transform Lab:** Wavelet family pill (`db5` / `Haar`), level stepper (`1 / 2 / 3`), detail threshold slider, 4-band / Pyramid visual viewer, reconstructed comparison, and 2×2 Haar block math widget.
   - **PinkVision Classic Studio (11 Notebook Ops):** Hero gradient badge honoring *"Multimedia El Ghalaba • PinkVision"*, clean 11-operation selector grouped by category (Color Models, Wavelets, Geometry & Quantization), contextual Crop/Scale/Levels controls matching the exact notebook defaults (`50, 50, min(300, W), min(300, H)`, `Scale: 25/50/75%`, `Levels: 32/16/8/4`), and Side-by-Side Comparison + Download.

### 2.5 Responsive Behavior

- **Desktop (`>= 1200px`):** Fixed `260px` left sidebar + fluid central workbench + optional `360px` collapsible right-hand Python Code drawer.
- **Tablet (`768px – 1199px`):** Sidebar collapses to an icon rail or slide-over drawer; Python Code drawer opens as a bottom/modal sheet to keep image canvases wide.
- **Mobile (`< 768px`):** Top bar condenses into compact action row + hamburger drawer; comparison viewer defaults to Split-Curtain or tabbed Original/Processed toggle; sliders enlarge to `44px` touch targets; no horizontal tab overflow or sticky header occlusion.

---

## 3. Phased Implementation Roadmap

### Phase 1: Project Scaffold, Core Utilities & PinkVision 11-Op Engine
- **Dependencies:** None (Phase 0 analysis & architecture approved).
- **Tasks:**
  1. Create `backend/` package structure, `requirements.txt`, `config.py`, and `main.py` with CORS and structured JSON error handling.
  2. Implement `utils/image_io.py`, `utils/image_store.py`, `utils/metrics.py`, and generate/store the 4 sample preset images in `backend/app/samples/`.
  3. Port all 11 operations from `PinkVision_Image_Processing_Studio.ipynb.txt` verbatim into `processing/pinkvision_classic.py` + `routers/pinkvision.py` + `routers/assets.py`.
- **Files to Create:** `backend/requirements.txt`, `backend/app/main.py`, `backend/app/config.py`, `backend/app/utils/*`, `backend/app/schemas/common.py`, `backend/app/schemas/pinkvision.py`, `backend/app/processing/pinkvision_classic.py`, `backend/app/routers/assets.py`, `backend/app/routers/pinkvision.py`.
- **Expected Results:** Running FastAPI server at `/docs` capable of uploading images, serving samples, and executing all 11 PinkVision notebook operations cleanly.
- **Testing Requirements:** `pytest` suite (`test_pinkvision_classic.py`) verifying mathematical equivalence of all 11 operations against the notebook formulas, crop bounds validation errors, and DWT small-image error handling.

### Phase 2: Backend Labs 1–8 Processing Modules & REST Routers
- **Dependencies:** Phase 1 (`image_io`, `image_store`, `metrics`, `main.py`).
- **Tasks:**
  1. Implement `processing/oop_filters.py`, `sound_dsp.py`, `image_basics.py`, `histogram_ops.py`.
  2. Implement `processing/color_models.py`, `quantization.py`, `dct_ops.py`, `wavelet_ops.py`.
  3. Implement `utils/codegen.py` so every lab returns accurate, parameter-synced Python code.
  4. Wire all Pydantic schemas and FastAPI routers (`oop.py`, `sound.py`, `image_basics.py`, `histogram.py`, `color_models.py`, `quantization.py`, `dct.py`, `wavelet.py`).
- **Files to Create:** All remaining files under `backend/app/schemas/`, `backend/app/processing/`, `backend/app/routers/`, and `backend/app/utils/codegen.py`.
- **Expected Results:** Complete backend API covering Overview + all 9 labs with strict validation (`HTTP 422/400` on bad inputs).
- **Testing Requirements:** `test_labs_processing.py` & `test_api_endpoints.py` verifying MSE/PSNR/SQNR calculations, `hist.sum() == masked_pixels`, `CMYK -> RGB` zero reconstruction error, DCT `T=0` lossless roundtrip, Haar/db5 reconstruction, and WAV export.

### Phase 3: Frontend Design System, App Shell & Reusable Components
- **Dependencies:** Phase 1 `/samples` & `/images/upload` endpoints available.
- **Tasks:**
  1. Build `frontend/index.html` and CSS design system (`tokens.css`, `base.css`, `layout.css`, `components.css`, `responsive.css`) with Pink/Purple/White SaaS theme.
  2. Build `api.js`, `state.js`, `router.js`, `sidebar.js`, `topbar.js`, and `overview.js`.
  3. Build reusable components: `comparisonViewer.js` (Side-by-Side + Split-Curtain), `chartCanvas.js`, `metricStrip.js`, `codeDrawer.js`, `toast.js`.
- **Files to Create:** `frontend/index.html`, `frontend/assets/logo.svg`, `frontend/css/*`, `frontend/js/main.js`, `frontend/js/state.js`, `frontend/js/api.js`, `frontend/js/router.js`, `frontend/js/components/*`, `frontend/js/labs/overview.js`.
- **Expected Results:** Responsive SaaS dashboard shell where users can navigate labs, upload images, switch sample presets, and toggle the Python Code drawer.
- **Testing Requirements:** Verify layout at desktop (`1440px`), laptop (`1280px`), tablet (`900px`), and mobile (`390px`) with zero horizontal overflow or header overlap.

### Phase 4: Frontend Interactive Labs — Foundations & PinkVision Studio
- **Dependencies:** Phases 1, 2, and 3.
- **Tasks:**
  1. Build `pinkvisionLab.js` (Lab 9 — dedicated 11-operation studio with contextual Crop/Scale/Levels controls, preview, download, and synced code).
  2. Build `oopLab.js` (Lab 1 — clickable pixel RGB/BGR inspector + OOP filter pipeline stack).
  3. Build `soundLab.js` (Lab 2 — 4 sliders, aliasing/reset presets, 4 real-time signal plots, Web Audio playback, WAV download).
  4. Build `imageBasicsLab.js` (Lab 3 — Grayscale, Binary Threshold, Crop, Resize, Rotate with contextual controls).
- **Files to Create:** `frontend/js/labs/pinkvisionLab.js`, `oopLab.js`, `soundLab.js`, `imageBasicsLab.js`.
- **Expected Results:** Labs 1, 2, 3, and 9 fully interactive end-to-end against the FastAPI backend.
- **Testing Requirements:** Functional verification of every slider, button, canvas click, audio playback trigger, error toast, and PNG/WAV download.

### Phase 5: Frontend Interactive Labs — Analysis, Color & Transforms
- **Dependencies:** Phases 2 and 3.
- **Tasks:**
  1. Build `histogramLab.js` (Lab 4 — Grayscale/RGB histogram charts, bins selector, ROI mask overlay & conservation check).
  2. Build `colorModelsLab.js` (Lab 5 — CMY/CMYK/HSV modes, channel grid, live RGB pixel calculator).
  3. Build `quantizationLab.js` (Lab 6 — 1–8 bit depth slider, comparison + all-depths grid, MSE/PSNR, 1D array lab).
  4. Build `dctLab.js` (Lab 7 — 8×8 DCT spectrum, threshold slider/presets, clickable 8×8 block inspector tables).
  5. Build `waveletLab.js` (Lab 8 — Haar/db5, level 1–3, detail threshold, 4-band/pyramid view, 2×2 Haar sandbox).
- **Files to Create:** `frontend/js/labs/histogramLab.js`, `colorModelsLab.js`, `quantizationLab.js`, `dctLab.js`, `waveletLab.js`.
- **Expected Results:** All 9 labs + Overview complete and communicating cleanly with FastAPI.
- **Testing Requirements:** Verify every interactive control produces real backend outputs, accurate code snippets, and valid downloads.

### Phase 6: End-to-End QA, Edge-Case Hardening & Final Verification
- **Dependencies:** Phases 1–5 complete.
- **Tasks:**
  1. Run full `pytest` backend suite after final edits.
  2. Test custom user image uploads (large JPG, small PNG, non-multiple-of-8 dimensions, tiny images triggering DWT guard) in browser.
  3. Audit all labs for zero fake/dead buttons, zero console errors, responsive behavior, and accurate Equivalent Python Code matching backend output.
- **Files to Update:** Any bug fixes uncovered during QA + `README.md` run instructions (if requested).
- **Expected Results:** Production-quality, verified **PinkVision Multimedia Studio** ready for educational use.

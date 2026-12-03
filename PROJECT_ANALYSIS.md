# PinkVision Multimedia Studio — Project Analysis

> **Scope of this Document:** Complete factual analysis of (1) the reference website (`https://buka16xg.github.io/constella-multimedia-lab/`), (2) the existing Google Colab notebook (`PinkVision_Image_Processing_Studio.ipynb.txt`), and (3) a comprehensive feature-mapping matrix bridging both sources with all newly requested capabilities for **PinkVision Multimedia Studio**.
>
> **Important Constraint:** The reference website was inspected strictly for educational concepts, interactive experiments, and functional behaviors. Its UI, layout, colors, component styling, and visual identity will **not** be copied.

---

## 1. Reference Website Analysis

**Inspected URL:** `https://buka16xg.github.io/constella-multimedia-lab/`  
**Page Title:** `Constella Multimedia Lab — Interactive Studio (Weeks 1–9)`  
**Accessibility Status:** Loaded cleanly (`HTTP 200`). Zero inaccessible sections, dead routes, or JavaScript console errors were encountered across all 9 navigation tabs.  
**Single-Page Behavior:** Implemented as a client-side SPA with zero external `<a>` links and no footer; switching tabs updates `<main>` in place while maintaining a persistent top bar and an `Equivalent Python Code` side panel. Default load state is Arabic (RTL) with an English/Arabic language toggle.

### 1.1 Global Controls & Navigation Observed

| Control / Element | Observed Behavior | Tested Result |
|---|---|---|
| **Upload Image** (`<input type="file" accept="image/*">`) | Present and enabled in header | Verified present in DOM; custom local file upload was **not executed** during inspection (noted as untested edge case) |
| **Sample Image Selector** | 4 presets: `Garden Flowers (flowers.jpg)` (`(288, 384, 3)` default), `Old Town Harbor`, `Alpine Lake`, `High-Frequency Grid` | Switching presets immediately updated canvases and pixel/metric readouts across labs |
| **Save Result** | Downloads PNG snapshot of active view | Tested on Overview: downloaded `constella_overview_result.png` (`1572 bytes`) |
| **Language Switch** | Toggles all UI labels/headings between Arabic (RTL) and English (LTR) | Verified full English switch across all tabs |
| **Python Code Toggle** | Shows/hides the `Equivalent Python Code` panel + `Copy` button | Tested `Copy`: button feedback changed to `Copied` |
| **Theme Toggle** | Toggles theme attribute (tested `light` state) | Verified functional |
| **Navigation Bar (`Course Weeks`)** | 9 tabs: `Overview`, `W1–2 Python & OOP`, `W3 Digital Sound`, `W4 Digital Images`, `W5 Histogram`, `W6 CMY / CMYK / HSV`, `W7 Quantization`, `W8 DCT & IDCT`, `W9 Wavelet (DWT)` | All 9 tabs clicked and verified functional |

### 1.2 Available Sections, Educational Concepts & Tested Interactive Experiments

#### 0. Overview
- **Concepts:** High-level course summary showing active image shape `(288, 384, 3)`, 9-week coverage metrics, and 8 lab launcher cards (`Open Lab`) routing to W1–2 through W9.
- **Default Python Panel:** Displays basic `cv2.imread`, `BGR2RGB`, `BGR2GRAY`, and `.shape` printout.

#### 1. W1–2 Python & OOP (*Image Matrix Representation & OOP Filter Pipeline*)
- **Educational Concepts:** 3D NumPy image tensors (`uint8`, `H × W × C`), `[y, x]` row/column indexing, RGB vs. OpenCV BGR channel ordering, and Object-Oriented Programming (`ImageFilter` base class, inheritance, `.apply()` polymorphism, sequential pipeline composition).
- **Interactive Controls & Tested Behavior:**
  - **Live NumPy Array Pixel Inspector:** Clicking canvas updated coordinate from default `[80, 80]` (`RGB: [195, 3, 10]`, `BGR: [10, 3, 195]`) to `[109, 164]` (`RGB: [239, 23, 24]`, `BGR: [24, 23, 239]`) and updated the Python snippet's selected pixel comment.
  - **OOP Filter Pipeline Builder:** Buttons for `+ GrayscaleFilter()`, `+ InvertFilter()`, `+ ThresholdFilter(127)`, `+ RotateFilter(90°)`, `+ QuantizeFilter(4-bit)`, `Clear Pipeline`, and per-pill `×` removal. Testing `Clear Pipeline` emptied the stack; adding `InvertFilter`, `RotateFilter(90°)`, and `QuantizeFilter(4-bit)` updated the execution log (`RotateFilter(90°).apply() -> shape (384, 288, 3)`), output canvas, and Python `pipeline = [...]` list.

#### 2. W3 Digital Sound (*Digital Sound Synthesis, Sampling, Nyquist Theorem, Quantization & DAC*)
- **Educational Concepts:** Continuous-time sine synthesis, gain/amplitude scaling, discrete time sampling (`Fs`), Nyquist theorem (`Fs > 2f`) and aliasing (`|f - k*Fs|`), uniform amplitude quantization (`2^bits` levels, MSE, theoretical SQNR in dB), and Zero-Order Hold (ZOH) DAC reconstruction.
- **Interactive Controls & Tested Behavior:**
  - **4 Sliders:** Signal Frequency `f` (`1–30 Hz`, default `5`), Sampling Rate `Fs` (`4–80 Hz`, default `25`), Gain (`0.2–2.2×`, default `1.0`), Bit Depth (`1–8 bits`, default `3`).
  - **4 Buttons:** `Play Original Tone (Audible ×60)`, `Play Sampled + Quantized`, `Aliasing Demo (f=12, Fs=15)`, `Reset Defaults (f=5, Fs=25)`.
  - **4 Canvases + Metrics:** 4 synchronized signal plots + Nyquist status banner + `Levels`, `Nyquist Min (2f)`, `Quantization MSE`, `Theoretical SQNR`.
  - **Tested Runs:**
    - Default (`f=5, Fs=25, 3-bit`): `Nyquist OK: Fs (25) > 2f (10)`, `Levels=8`, `MSE=0.0114`, `SQNR=19.8 dB`.
    - Modified (`f=10, Fs=40, Gain=1.5, 2-bit`): `Levels=4`, `Nyquist Min=20 Hz`, `MSE=0.0556`, `SQNR=13.8 dB`.
    - `Aliasing Demo`: set `f=12, Fs=15`, showed `ALIASING! Fs (15) <= 2f (24) -> Apparent f = 3 Hz`.
    - Both Web Audio playback buttons executed cleanly without console errors.

#### 3. W4 Digital Images (*Digital Image Basics*)
- **Educational Concepts:** OpenCV BGR channel-swap trap, RGB-to-grayscale, binary thresholding, NumPy slicing crop `[y1:y2, x1:x2]`, image resizing/rescaling, and 90°/180°/270° rotation.
- **Interactive Controls & Tested Behavior:**
  - `Operation` selector (7 modes: `Full Operations Grid (4-in-1)`, `OpenCV BGR Trap`, `Grayscale Conversion`, `Binary Thresholding`, `Image Crop`, `Image Resize / Rescale`, `Image Rotate`).
  - Sliders/Selectors: `Binary Threshold (T)` (`0–255`, default `127`), `Scale (%)` (`10–100%`, step `5`, default `50%`), `Rotation Angle` (`0°`, `90° CW`, `180°`, `270° / 90° CCW`), and percentage `Crop X1/Y1` (`0–90%`) + `Crop X2/Y2` (`10–100%`).
  - **Tested Runs:** Verified all 7 modes updated output canvas & `Output Shape` (e.g., Grayscale/Binary -> `(288, 384, 1)`, Crop `25%–75%` -> `(144, 192, 3)`, Scale `75%` -> `(216, 288, 3)`, Rotate `270°` -> `(384, 288, 3)`).

#### 4. W5 Histogram (*Image Histogram & ROI Region Masking*)
- **Educational Concepts:** Pixel intensity distributions (`cv2.calcHist`), bin granularity (`16–256`), binary ROI masking (`0/255` `uint8` masks), and conservation check `hist.sum() == masked_pixel_count`.
- **Interactive Controls & Tested Behavior:**
  - `Histogram Mode` (`Grayscale + RGB Channels`, `Grayscale Only`, `RGB Color Channels`), `Bin Count` (`256`, `64`, `32`, `16`), `Mask Preset (ROI)` (`Full Image`, `Center ROI Square`, `Top Half`, `Custom Slider Range`), and `Mask X Range` dual sliders (`0–90%` min, `10–100%` max).
  - **Tested Runs:** Verified pixel count & mean intensity updates across all 4 mask presets (`Full Image`: `110592 == 110592`, Mean `91.6`; `Center ROI Square`: `27648 == 27648`, Mean `101.7`; `Top Half`: `55296 == 55296`, Mean `109.7`; `Custom` `10%–60%`: `38784 == 38784`, Mean `91.5`) plus `16 bins` and `Grayscale Only`.

#### 5. W6 CMY / CMYK / HSV (*Color Models*)
- **Educational Concepts:** Subtractive CMY (`1 - RGB`), 4-plate CMYK separation with Black/Key (`K = 1 - max(R,G,B)`) and zero-division guard, lossless RGB reconstruction from CMYK, and cylindrical HSV (`Hue`, `Saturation`, `Value`).
- **Interactive Controls & Tested Behavior:**
  - `Display Mode` (`4-Channel CMYK Ink Plates`, `CMY Model`, `Verify: Reconstruct RGB from CMYK`, `HSV Model`), `CMYK Plate Style` (`Ink-Tinted Plates`, `Ink Density (gray_r)`), and a **Single-Pixel Converter** (color picker + `R, G, B` inputs).
  - **Tested Runs:** Default flowers image gave `Avg C: 22.1%`, `M: 15.0%`, `Y: 71.0%`, `K: 52.3%`, `RGB Reconstruction Max Error: 0`. Single-pixel converter verified `(0, 128, 255)` -> `CMYK=(100.0%, 49.8%, 0.0%, 0.0%) | HSV=(210°, 100%, 100%)` and `(0, 0, 0)` -> `CMYK=(0.0%, 0.0%, 0.0%, 100.0%) | HSV=(0°, 0%, 0%)`.

#### 6. W7 Quantization (*Bit-Depth Reduction: 1-bit to 8-bit*)
- **Educational Concepts:** Uniform bit-depth reduction (`2^b` levels), false contouring/banding, bit reduction %, MSE & PSNR distortion metrics, and 1D uniform quantization (`np.linspace` + `np.digitize`).
- **Interactive Controls & Tested Behavior:**
  - `Bit Depth` slider (`1–8 bits`), `View Mode` (`Side-by-Side` vs. `All Depths Grid: 8, 5, 4, 3, 2, 1-bit`), and `1D Array Lab` text input.
  - **Tested Runs:** 1-bit (`Levels=2`, `Bit Reduction=87.5%`, `MSE=9990.99`, `PSNR=8.13 dB`), 3-bit (`Levels=8`, `MSE=398.36`, `PSNR=22.13 dB`), 4-bit (`Levels=16`, `MSE=79.71`, `PSNR=29.12 dB`), 8-bit (`Levels=256`, `MSE=0.00`, `PSNR=∞`). `All Depths Grid` rendered all 6 panels. `1D Array Lab` tested with `10, 64, 128, 192, 250`.

#### 7. W8 DCT & IDCT (*2D 8×8 Block DCT & IDCT Compression*)
- **Educational Concepts:** Multiple-of-8 alignment, `-128` level shift, forward 2D 8×8 block DCT, log magnitude spectrum (`log(|coeff| + 1)`), hard coefficient thresholding (`|coeff| < T -> 0`), sparsity %, inverse 2D IDCT + `128` restoration, MSE & PSNR.
- **Interactive Controls & Tested Behavior:**
  - `Coefficient Threshold (T)` slider (`0–150`, default `10`) + 4 preset buttons (`T=0 Lossless`, `T=10 Course`, `T=40 High Comp.`, `T=90 Heavy Loss`).
  - 3 clickable canvases (`Original Aligned`, `DCT Spectrum`, `Reconstructed After IDCT`) driving an **8×8 Block Inspector** displaying two live 8×8 tables (thresholded DCT coefficients and reconstructed pixels).
  - **Tested Runs:** Verified `T=0` (`Sparsity 0.0%`, `MSE 0.00`, `PSNR ∞ dB`), `T=10` (`70.9%`, `4.07`, `42.04 dB`), `T=25` (`86.4%`, `48.86`, `31.24 dB`), `T=40` (`91.8%`, `102.98`, `28.00 dB`), `T=90` (`96.8%`, `283.59`, `23.60 dB`), and clicking canvas updated block coordinates from `(4, 4)` to `(15, 20)`.

#### 8. W9 Wavelet (DWT) (*Haar & db5 2D DWT / IDWT*)
- **Educational Concepts:** Single-level (`dwt2`/`idwt2`) and multi-level (`wavedec2`/`waverec2`) 2D DWT, sub-bands (`cA`, `cH`, `cV`, `cD`), Haar (2-tap) vs. `db5` (10-tap) filters, detail coefficient thresholding, and 2×2 Haar block math.
- **Interactive Controls & Tested Behavior:**
  - `Wavelet Family` (`db5`, `Haar`), `Decomposition Level` (`1–3`), `Detail Threshold` (`0–80`), `View Mode` (`4-Band Grid + Reconstruction`, `Multi-Level Pyramid View`), and a **2×2 Haar Block Sandbox** (4 numeric inputs + 3 presets).
  - **Tested Runs:** Verified `db5` L1 T=0 (`Sub-band 192×144`, `Details Zeroed 0.0%`, `MSE 4.86e-28`, `PSNR ∞`), `Haar` L2 T=20 (`Sub-band 96×72`, `Details Zeroed 83.4%`, `MSE 4.35e+1`, `PSNR 31.74 dB`), `Haar` L3 T=20 (`48×36`, `80.8%`, `31.58 dB`), and all 2×2 Haar presets + custom `[10, 20, 30, 40]`.

### 1.3 Observed Discrepancies & Issues in Reference Site (To Avoid in PinkVision)

1. **Code-to-Output Mismatch (W4):** Adjusting `Scale (%)` in W4 updated the image and `Output Shape`, but the `Equivalent Python Code` panel displayed stale dimensions in `cv2.resize(...)`. *PinkVision fix:* Generate Python code deterministically from the exact backend processing parameters/output dimensions returned by the API.
2. **OOP Naming & Shape-Log Inconsistency (W1–2):** `pipeline = [...]` rendered lowercase function-like names (`grayscaleFilter()`) instead of the PascalCase classes (`GrayscaleFilter()`), and logged `(H, W, 3)` after `cv2.COLOR_RGB2GRAY` (which returns `(H, W)`). *PinkVision fix:* Execute real Python OOP classes on the FastAPI backend and report exact NumPy `.shape` and matching class names.
3. **Silent Invalid Input Handling (W7 1D Array):** Entering `abc, -5, 999` silently dropped `abc` without feedback and clamped bounds unexpectedly. *PinkVision fix:* Explicit inline validation errors and HTTP 422 structured validation messages.
4. **Always-Visible Irrelevant Controls (W5, W6):** Sliders/dropdowns remained visible and active when inapplicable to the selected mode (e.g., `CMYK Plate Style` visible in `HSV Model`). *PinkVision fix:* Conditional contextual control groups.
5. **Navigation Overflow & Sticky Header Occlusion (1280×900):** Horizontal week tabs clipped offscreen on the right (`W8`, `W9`) and the sticky header overlapped scrolled `<main>` controls. *PinkVision fix:* Dedicated collapsible left sidebar navigation + clean non-occluding workspace header.

### 1.4 Reference Concepts Worth Adopting Conceptually

- Persistent, parameter-synced **Equivalent Python Code** drawer with one-click copy.
- Built-in **sample preset images** alongside custom user upload so every lab works immediately on first visit.
- Interactive **canvas-click inspectors** (pixel `[y, x]` RGB/BGR inspector in OOP Lab; 8×8 block inspector in DCT Lab).
- Real **Web Audio API tone playback** for Digital Sound experiments (original vs. sampled+quantized).
- Hands-on **micro-sandboxes** (1D quantization array lab, 2×2 Haar block math sandbox, single-pixel color calculator).
- Quantitative verification metrics (`MSE`, `PSNR`, `SQNR`, `Sparsity %`, `hist.sum() == masked_pixels`).

---

## 2. Existing Notebook Analysis (`PinkVision_Image_Processing_Studio.ipynb.txt`)

**File Located:** `c:\Users\Nour\Desktop\pinkvision\PinkVision_Image_Processing_Studio.ipynb.txt` (757 lines, nbformat `4.5`, Colab title: `Multimedia El Ghalaba - PinkVision`).

### 2.1 Notebook Dependencies & Environment Coupling

| Library / Import | Purpose in Notebook | Web Backend Disposition |
|---|---|---|
| `cv2` (`opencv-python-headless`) | Color conversions, normalization, resize (`INTER_AREA`), text overlay, image composition | **Keep & Reuse** |
| `pywt` (`PyWavelets`) | `dwt2`, `idwt2`, `wavedec2`, `waverec2`, `dwtn_max_level` with `"db5"` | **Keep & Reuse** |
| `numpy` | Array math, clipping, floor quantization, channel stacking (`hstack`/`vstack`) | **Keep & Reuse** |
| `PIL.Image` + `io.BytesIO` | Decode uploaded image bytes to RGB (`convert("RGB")`), encode PNG output | **Keep & Reuse** |
| `google.colab` (`files`, `output`) | `files.upload()`, `files.download()`, widget manager | **Remove** (replaced by FastAPI `UploadFile` & download endpoint) |
| `ipywidgets`, `IPython.display` | Colab form inputs (`Dropdown`, `IntText`, `Button`, `Output`, inline CSS/HTML) | **Remove** (replaced by HTML/CSS/JS frontend & Pydantic API schemas) |
| `matplotlib.pyplot` | Side-by-side figure display in Colab cell output | **Remove** (frontend comparison viewer renders original vs. processed directly) |

### 2.2 Complete Inventory of All 11 Existing Operations

All 11 operations are defined in `operations` (lines 130–142) and implemented inside `run_conversion` (lines 271–663), supported by two helper functions: `wavelet_display(cA, cH, cV, cD)` (lines 65–107) and `channels_grid(tiles, names)` (lines 112–123).

| # | Operation Name | Inputs / Parameters | Exact Mathematical & Processing Logic | Output Format |
|---|---|---|---|---|
| **1** | `RGB to CMY` | `rgb` (`uint8` RGB) | `image = rgb.astype(np.float32) / 255.0`; `C = 1 - R`, `M = 1 - G`, `Y = 1 - B`; `cv2.merge([C, M, Y])`; `(cmy * 255).clip(0, 255).astype(np.uint8)` | `H × W × 3` `uint8` RGB |
| **2** | `RGB to CMYK` | `rgb` (`uint8` RGB) | `image = rgb.astype(np.float32) / 255.0`; `K = 1 - np.maximum(np.maximum(R, G), B)`; `denom = np.maximum(1 - K, 1e-10)`; `C = (1 - R - K) / denom`, `M = (1 - G - K) / denom`, `Y = (1 - B - K) / denom`. Builds 4 ink-tinted RGB tiles (`[1-C,1,1]`, `[1,1-M,1]`, `[1,1,1-Y]`, `[1-K,1-K,1-K]`) scaled `×255` and assembled via `channels_grid` | `2H × 2W × 3` `uint8` 2×2 labeled grid (`C (Cyan)`, `M (Magenta)`, `Y (Yellow)`, `K (Black)`) |
| **3** | `RGB to HSV` | `rgb` (`uint8` RGB) | `hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)`; `H, S, V = cv2.split(hsv)`; `h_colored = cvtColor([H, 255, 255], COLOR_HSV2RGB)`; `s_gray = GRAY2RGB(S)`; `v_gray = GRAY2RGB(V)`; assembled with `rgb` via `channels_grid` | `2H × 2W × 3` `uint8` 2×2 labeled grid (`Original`, `H (Hue)`, `S (Saturation)`, `V (Value)`) |
| **4** | `DWT Decomposition` | `bgr` -> `gray` | `gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)`; `cA, (cH, cV, cD) = pywt.dwt2(gray, "db5")`; passed to `wavelet_display` (each band min-max normalized `0..255`, resized to `(300, 200)`, labeled `Approximation`, `Horizontal`, `Vertical`, `Diagonal`, 2×2 stacked, `GRAY2RGB`) | `400 × 600 × 3` `uint8` RGB grid |
| **5** | `DWT Reconstruction` | `bgr` -> `gray` | `coefficients = pywt.dwt2(gray, "db5")`; `reconstructed = pywt.idwt2(coefficients, "db5")`; cropped to `[:gray.shape[0], :gray.shape[1]]`; `np.clip(..., 0, 255).astype(np.uint8)`; `GRAY2RGB` | `H × W × 3` `uint8` grayscale-in-RGB |
| **6** | `Multi-Level DWT` | `bgr` -> `gray` | `max_level = pywt.dwtn_max_level(gray.shape, "db5")`; `level = min(3, max_level)`; raises `ValueError("Image is too small for DWT.")` if `level < 1`; `coefficients = pywt.wavedec2(gray, "db5", level=level)`; `cA = coefficients[0]`; `cH, cV, cD = coefficients[1]`; `wavelet_display(cA, cH, cV, cD)` | `400 × 600 × 3` `uint8` RGB grid (deepest level sub-bands) |
| **7** | `Multi-Level Reconstruction` | `bgr` -> `gray` | Same `max_level` and `level = min(3, max_level)` guard; `coefficients = pywt.wavedec2(gray, "db5", level=level)`; `reconstructed = pywt.waverec2(coefficients, "db5")`; cropped `[:gray.shape[0], :gray.shape[1]]`; clipped `[0, 255]` `uint8`; `GRAY2RGB` | `H × W × 3` `uint8` grayscale-in-RGB |
| **8** | `Image Cropping` | `rgb`, `x1, y1, x2, y2` (int) | Validates `0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height` (raises `ValueError` with image dimensions otherwise); `rgb[y1:y2, x1:x2].copy()` | `(y2-y1) × (x2-x1) × 3` `uint8` RGB |
| **9** | `Image Resizing` | `bgr` -> `gray` | `rows, columns = gray.shape`; `cv2.resize(gray, (max(1, columns // 5), max(1, rows // 5)), interpolation=cv2.INTER_AREA)`; `GRAY2RGB` (fixed 1/5th grayscale downsize) | `(H//5) × (W//5) × 3` `uint8` grayscale-in-RGB |
| **10** | `Image Rescaling` | `bgr` -> `gray`, `scale` (`0.25`, `0.5`, `0.75`) | `rows, columns = gray.shape`; `cv2.resize(gray, (max(1, int(columns * scale)), max(1, int(rows * scale))), interpolation=cv2.INTER_AREA)`; `GRAY2RGB` | `int(H*scale) × int(W*scale) × 3` `uint8` grayscale-in-RGB |
| **11** | `Image Quantization` | `rgb`, `levels` (`32, 16, 8, 4`) | `step = 256.0 / levels`; `(np.floor(rgb.astype(np.float32) / step) * step).clip(0, 255).astype(np.uint8)` | `H × W × 3` `uint8` RGB |

### 2.3 Reusable Helper Functions & Refactoring Needed for FastAPI

1. **Reusable Helpers to Extract Verbatim into `backend/app/processing/pinkvision_classic.py`:**
   - `wavelet_display(cA, cH, cV, cD)` — exact `cv2.normalize(..., NORM_MINMAX)`, `(300, 200)` resize, `cv2.putText` labels, 2×2 stack, `GRAY2RGB`.
   - `channels_grid(tiles, names)` — exact double-stroke text overlay (`(0,0,0)` thickness 4 + `(255,255,255)` thickness 2) and 2×2 `hstack`/`vstack`.
2. **Required Modifications for FastAPI Integration (with Justification):**
   - **Remove global mutable state (`original_image`, `processed_image`):** Web servers handle concurrent/stateless HTTP requests. Each operation function must become pure and stateless: `run_pinkvision_operation(rgb: np.ndarray, operation: str, params: PinkVisionParams) -> OperationResult`.
   - **Decouple widget reads (`x1_widget.value`, `scale_menu.value`, `quant_menu.value`):** Replace `ipywidgets` references with typed Pydantic request parameters validated per request.
   - **Dynamic crop defaults & bounds validation:** The notebook initialized `x2_widget` and `y2_widget` once when the upload cell ran (`min(300, width/height)`). In the web API, `x1, y1, x2, y2` must be validated dynamically against the current request's uploaded/selected image `(width, height)`, returning a structured `HTTP 422 / 400` error message if invalid.
   - **Color space consistency (`rgb` vs `bgr`):** The notebook converts `rgb -> bgr` only to convert `bgr -> gray` in ops 4–7 and 9–10. That produces identical grayscale output to `COLOR_RGB2GRAY`, and we will preserve the exact conversion chain (`rgb -> bgr -> gray`) or verify bit-for-bit identity so mathematical equivalence is 100% maintained.
   - **Separate Metadata Return (Non-Invasive):** Without altering the processed pixel output of any of the 11 operations, the FastAPI service will compute and return supplementary metadata alongside the PNG image (input/output shape, DWT level chosen & `max_level`, quantization `step` & `MSE/PSNR`, crop dimensions) so the SaaS UI can display rich educational metrics and downloadable PNG results.
   - **Preservation Notice for Ops 9 & 10:** Notice that in the notebook, Operation 9 (`Image Resizing`) specifically performs a `1/5` (`// 5`) grayscale downsample, while Operation 10 (`Image Rescaling`) performs `0.25 / 0.5 / 0.75` grayscale scaling. Both will be preserved **exactly as written** inside the dedicated **PinkVision Studio (11 Classic Operations)** section, separate from the general **Digital Image Processing Lab** (which supports color/custom scale, rotation, and thresholding).

---

## 3. Feature Mapping Matrix

| Feature / Capability | Reference Website (`Constella`) | Existing Notebook (`PinkVision`) | Requested in New Project | Implementation Strategy in PinkVision Studio |
|---|---|---|---|---|
| **Image Upload & Sample Presets** | Header upload + 4 sample presets | Colab `files.upload()` only (no presets) | Upload images + immediate interactive studio | Global Workspace Bar with drag/click upload + 4–5 built-in sample images cached via backend |
| **Download Processed Result** | Header `Save Result` PNG snapshot | `files.download("processed_image.png")` | Download processed results per operation | Backend returns base64/URL + dedicated PNG/WAV download stream per lab |
| **Equivalent Python Code Viewer** | Persistent side panel synced to tab/params | Not present (code was in Colab cell) | Display equivalent Python code for each experiment | Collapsible right-hand / bottom Code Drawer synced accurately to backend parameters + Copy button |
| **Lab 1: Python & OOP Lab** | `W1–2` (JS canvas inspector + OOP pipeline; had class-name & gray-shape bugs) | Not present | NumPy inspector, RGB/BGR values, OOP pipeline, inheritance demo | Real Python backend `ImageFilter` ABC + subclasses (`GrayscaleFilter`, `InvertFilter`, `ThresholdFilter`, `RotateFilter`, `QuantizeFilter`) + click inspector |
| **Lab 2: Digital Sound Lab** | `W3` (4 sliders, aliasing demo, 4 plots, Web Audio playback) | Not present | Sine wave, gain, sampling, Nyquist, aliasing, quantization, DAC | Python NumPy DSP endpoint computes exact waveforms, aliasing, MSE, SQNR; Web Audio API plays buffers; Canvas renders 4 charts + WAV export |
| **Lab 3: Digital Image Processing** | `W4` (RGB/BGR trap, gray, binary, crop, resize, rotate) | Partial (`Cropping`, `Resizing //5`, `Rescaling` only; no Grayscale-only, Binary, or Rotate) | RGB to Grayscale, Binary Threshold, Crop, Resize, Rotate | Dedicated FastAPI OpenCV module with real-time sliders, coordinate inputs, and angle selector |
| **Lab 4: Histogram Lab** | `W5` (Grayscale/RGB hist, bins 16–256, ROI mask presets & slider) | Not present | Grayscale/RGB histograms, adjustable bins, ROI masking | `cv2.calcHist` + binary mask backend returning real bin arrays, `hist.sum() == masked_pixels` check, interactive Canvas chart |
| **Lab 5: Color Models Lab** | `W6` (CMY, CMYK plates + density, CMYK->RGB verify, HSV, pixel converter) | Partial (`RGB to CMY`, `RGB to CMYK` tinted grid, `RGB to HSV` grid) | RGB->CMY/CMYK/HSV, individual channel visualization, RGB pixel calculator | Backend computes separate channel images + metrics + single-pixel calculator; notebook's exact 2×2 grid logic preserved in PinkVision Lab |
| **Lab 6: Image Quantization Lab** | `W7` (1–8 bit depth slider, 6-depth grid, MSE/PSNR, 1D array lab) | Partial (`levels` dropdown `32, 16, 8, 4` only; no 1-bit/2-bit, no MSE/PSNR) | 1-bit to 8-bit quantization, comparison, MSE & PSNR | Backend `1..8 bit` uniform quantizer + MSE/PSNR/bit-reduction + optional 1D `np.linspace`/`np.digitize` sandbox; notebook's `32/16/8/4` preserved in PinkVision Lab |
| **Lab 7: DCT & IDCT Lab** | `W8` (8×8 block DCT, log spectrum, threshold T, IDCT, clickable 8×8 block inspector) | Not present | 8×8 block processing, DCT spectrum, threshold, IDCT, block inspector | Backend `cv2.dct`/`cv2.idct` per 8×8 block, sparsity/MSE/PSNR metrics, clickable canvas fetching real 8×8 coeff & pixel matrices |
| **Lab 8: Wavelet Transform Lab** | `W9` (Haar & db5, levels 1–3, detail threshold, 4-band & pyramid views, 2×2 Haar) | Partial (`db5` single & multi-level DWT/IDWT only; no Haar, no detail threshold, no MSE/PSNR) | DWT/IDWT, Haar & db5, multi-level, cA/cH/cV/cD view, detail threshold, reconstruction | Backend `pywt` supporting both `haar` & `db5`, levels `1..3`, soft/hard detail thresholding, MSE/PSNR + 2×2 Haar sandbox |
| **Lab 9: PinkVision 11-Op Studio** | **Not present** | **All 11 Operations** (`pinkvision_classic`) | Dedicated section preserving all 11 existing algorithms | Dedicated **PinkVision Studio** view exposing all 11 exact notebook operations (`wavelet_display`, `channels_grid`, exact math) |
| **SaaS Pink/Purple/White UI & UX** | **Not present** (Reference uses its own layout/theme — explicitly NOT copied) | Basic pink Colab widgets (`ipywidgets`) | Modern SaaS dashboard, pink/purple/white identity, sidebar nav, responsive, interactive comparisons | Brand-new original design system with collapsible sidebar, split-curtain comparison viewer, responsive cards, smooth transitions |

### Summary of Missing / Newly Added Capabilities
- **Not in Reference Site:** Dedicated PinkVision 11-Operation Studio, real server-side Python execution (`FastAPI` + `OpenCV` + `PyWavelets` + `NumPy`), side-by-side split-curtain comparison slider, non-overflowing sidebar navigation, and bug-free synchronized code generation.
- **Not in Existing Notebook:** Labs 1–4 & 7 (`Python & OOP`, `Digital Sound`, `Binary Threshold`/`Rotate`, `Histogram & ROI`), `1–8 bit` quantization with MSE/PSNR, `Haar` wavelet + detail thresholding, single-pixel calculator, sample image presets, Equivalent Python Code viewer, and multi-lab SaaS architecture.

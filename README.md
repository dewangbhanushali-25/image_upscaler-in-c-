# image_upscaler-in-c
This project is a form-scratch implementation of image upscaling algorithms in C.The goal is to understand image interpolation at pixel level, ,memory layout
The goal is to understand image interpolation at the pixel level, memory layout, and the trade-offs between floating-point and fixed-point arithmetic,especially in the context of embedded and camera systems

 ## motivation
 i just wanted to practice my c skill and overall image processing understanding , i wanted a cool wallpaper for my laptop , but all my favourite wallpaper had low resolution ,I searched for some and wanted to understand the engineering  behind that , further i am gonna add some gen ai elements or kind of diffusion model to increase the resoultion of the image
 
this project deals with image resizing actually work at pixel level , including coordinate mapping , boundary mapping , boundary handling and numerical precision 
this proejct also explores fixed pint arithmetic to better understand constraints commonly found in embedded and high speed camera systems


## Features

- Nearest Neighbor interpolation
- Bilinear interpolation (floating-point)
- Bilinear interpolation (fixed-point, Q16.16)
- Bicubic interpolation
- Explicit boundary handling
- PNG / JPG image loading and saving using stb_image

## Resizing Algorithms

### Nearest Neighbor
The simplest resizing method. Each output pixel copies the value
of the closest source pixel. This method is fast but produces
blocky artifacts.

### Bilinear Interpolation
Bilinear interpolation uses four neighboring pixels to compute
each output pixel as a weighted average. This produces smoother
results but requires more computation.

### Fixed-Point Bilinear Interpolation
To avoid floating-point arithmetic, bilinear interpolation was
reimplemented using fixed-point math (Q16.16 format). This approach
is deterministic and more suitable for embedded systems where
floating-point hardware may be limited or unavailable.

### Bicubic Interpolation
Bicubic interpolation uses a 4×4 neighborhood of pixels and
higher-order interpolation to produce sharper results, at the
cost of increased computation.


## Fixed-Point Arithmetic

Fixed-point arithmetic represents fractional values using integers.
In this project, a Q16.16 format is used, where the upper 16 bits
represent the integer part and the lower 16 bits represent the
fractional part.

This approach allows interpolation to be performed without
floating-point operations, making the implementation more suitable
for real-time and embedded image processing pipelines.

## Building and Running

Requirements:
- C compiler (GCC or Clang)
- CMake

Build:
```bash
mkdir build
cd build
cmake ..
make

./test_image
## Project Structure

```text
image_upscaler-in-c-/
│
├── app.py
├── CMakeLists.txt
├── README.md
├── libupscaler.so
│
├── build/
│   ├── build.ninja
│   ├── CMakeCache.txt
│   └── ...
│
├── examples/
│   ├── diddy.png
│   ├── test.c
│   ├── test_image.c
│   ├── test_real_image.py
│   ├── bilinear_compare.py
│   ├── quality.py
│   ├── quality/
│   │   ├── nearest.png
│   │   ├── bilinear.png
│   │   ├── bilinear_fixed.png
│   │   ├── bicubic.png
│   │   ├── low_resolution.png
│   │   └── quality_metrics.csv
│   └── real_test_outputs/
│       ├── nearest.png
│       ├── bilinear.png
│       ├── bilinear_fixed.png
│       └── bicubic.png
│
├── include/
│   ├── upsr_boundary.h
│   ├── upsr_image.h
│   ├── upsr_io.h
│   └── upsr_resize.h
│
├── python/
│   ├── test_engine.py
│   └── upscaler/
│       ├── __init__.py
│       └── cengine.py
│
├── src/
│   ├── image.c
│   ├── io_stb.c
│   ├── resize_nn.c
│   ├── resize_bilinear.c
│   ├── resize_bilinear_fixed.c
│   ├── resize_bicubic.c
│   └── tree.txt
│
└── third_party/
    └── stb/
        ├── stb_image.h
        └── stb_image_write.h
```

**Note:** `build/`, `__pycache__/`, and the compiled `libupscaler.so` are generated artifacts. They generally should not be committed to Git. The shared library should be rebuilt in the target environment.

---

## Architecture

```text
                  USER
                   |
                   v
             STREAMLIT UI
                 app.py
                   |
                   v
            PYTHON APPLICATION
                   |
                   v
             ctypes WRAPPER
           python/upscaler/
                   |
                   v
             libupscaler.so
                   |
          +--------+--------+
          |        |        |
          v        v        v
        Nearest  Bilinear  Bicubic
                 / Fixed
                   |
                   v
              OUTPUT IMAGE
```

The C engine handles the core interpolation operations. Python provides the interface between the native library and the Streamlit application.

---

## Building the C Shared Library

### Requirements

- GCC or Clang
- CMake
- Ninja (if using the Ninja generator)
- Python 3.12 or compatible version
- NumPy
- Pillow
- Streamlit

### Build using GCC

Run from the repository root:

```bash
gcc -shared -fPIC -O3 -Wall -Wextra -std=c11 \
    -Iinclude \
    src/image.c \
    src/resize_nn.c \
    src/resize_bilinear.c \
    src/resize_bilinear_fixed.c \
    src/resize_bicubic.c \
    -lm \
    -o libupscaler.so
```

### Verify exported symbols

```bash
nm -D libupscaler.so | grep -E 'upsr_image_free|upsr_resize_'
```

---

## Running the Python Engine

Install dependencies:

```bash
pip install numpy pillow
```

Run the engine tests:

```bash
PYTHONPATH=python python python/test_engine.py
```

Run the real-image test:

```bash
PYTHONPATH=python python examples/test_real_image.py
```

---

## Running the Streamlit Application

Install Streamlit:

```bash
pip install streamlit
```

Launch the application from the repository root:

```bash
streamlit run app.py
```

The application provides:

- Image upload.
- Algorithm selection.
- 2×, 3× and 4× scaling.
- Comparison of interpolation algorithms.
- Processing-time measurements.
- Output image previews.
- PNG downloads.

---

## Benchmarking

The project contains two useful evaluation scripts:

| Script | Purpose |
|---|---|
| `examples/bilinear_compare.py` | Compares floating-point and fixed-point bilinear implementations |
| `examples/quality.py` | Evaluates image reconstruction quality using PSNR and SSIM |

The quality evaluation uses a low-resolution image generated from the original image, then compares the upscaled output against the original reference.

### Preliminary Results

| Algorithm | PSNR (dB) | SSIM |
|---|---:|---:|
| Nearest Neighbour | 31.88 | 0.97186 |
| Bilinear | 33.52 | 0.98421 |
| Fixed-point Bilinear | 33.44 | 0.98354 |
| Bicubic | 33.03 | 0.98474 |

These results represent the current single-image benchmark, not a general ranking of interpolation algorithms.

---
## Project Demo

[![Image Upscaler Demo](https://img.youtube.com/vi/IGRcbKf474w/maxresdefault.jpg)](https://youtu.be/IGRcbKf474w)

*Watch the complete demonstration of the image upscaling engine, algorithm comparison, and application interface.*

## Repository Hygiene

Recommended `.gitignore`:

```gitignore
# Build artifacts
build/
*.so
*.o
*.a

# Python
__pycache__/
*.py[cod]
.venv/
venv/

# IDE
.vscode/
.idea/

# OS
.DS_Store
```

Keep source code, test scripts, benchmark CSV files, and selected demonstration images in Git. Avoid committing generated build files or Python bytecode.

---

## Future Development

1. Improve memory safety and input validation in the C engine.
2. Expand benchmarking to multiple image datasets and scaling factors.
3. Profile runtime and memory consumption.
4. Explore SIMD acceleration.
5. Integrate ESPCN as the first neural super-resolution model.
6. Compare classical interpolation against neural super-resolution.
7. Deploy the Streamlit application using a reproducible build process.



---

## 8️⃣ Debugging & Lessons

This section is *huge* for credibility.

```md
## Debugging Lessons Learned

During development, several non-obvious bugs were encountered,
including issues related to build configuration, image loading,
and fixed-point arithmetic.

One notable issue resulted in smooth gradient artifacts in the output
image, which was eventually traced back to incorrect loop bounds and
image I/O integration rather than interpolation math itself.

This experience highlighted the importance of verifying assumptions
at every layer, from image loading to numerical computation.


## Limitations and Future Work

- No SIMD optimizations
- No GPU or CUDA backend
- No color space conversions
- Performance not yet benchmarked

Future work could include separable filtering, SIMD acceleration,
or integration into a real-time camera pipeline.


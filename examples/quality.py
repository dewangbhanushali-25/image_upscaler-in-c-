
from pathlib import Path
import numpy as np
import pandas as pd

from PIL import Image
from skimage.metrics import peak_signal_noise_ratio
from skimage.metrics import structural_similarity

from upscaler.cengine import resize


# Configuration
INPUT_IMAGE = Path("examples/diddy.png")
OUTPUT_DIR = Path("examples/quality")

SCALE = 2

METHODS = [
    "nearest",
    "bilinear",
    "bilinear_fixed",
    "bicubic"
]


# Load original image
if not INPUT_IMAGE.exists():
    raise FileNotFoundError(INPUT_IMAGE)

original = Image.open(INPUT_IMAGE).convert("RGB")
reference = np.asarray(original, dtype=np.uint8)

print("Original image:", reference.shape)


# Generate low-resolution image
low_width = original.width // SCALE
low_height = original.height // SCALE

low_res_image = original.resize(
    (low_width, low_height),
    Image.Resampling.LANCZOS
)

low_res = np.asarray(low_res_image, dtype=np.uint8)

print("Low-resolution image:", low_res.shape)


# Prepare output directory
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

low_res_image.save(OUTPUT_DIR / "low_resolution.png")

results = []


# Evaluate every algorithm
for method in METHODS:

    print(f"\nEvaluating {method}...")

    reconstructed = resize(
        low_res,
        scale=SCALE,
        method=method
    )

    # Verify output dimensions
    assert reconstructed.shape == reference.shape

    # Save reconstructed image
    Image.fromarray(reconstructed).save(
        OUTPUT_DIR / f"{method}.png"
    )

    # PSNR
    psnr = peak_signal_noise_ratio(
        reference,
        reconstructed,
        data_range=255
    )

    # SSIM
    ssim = structural_similarity(
        reference,
        reconstructed,
        channel_axis=2,
        data_range=255
    )

    results.append({
        "Method": method,
        "PSNR (dB)": psnr,
        "SSIM": ssim
    })

    print(f"PSNR: {psnr:.4f} dB")
    print(f"SSIM: {ssim:.6f}")


# Display and save results
df = pd.DataFrame(results)

print("\n========== QUALITY RESULTS ==========")
print(df.to_string(index=False))

df.to_csv(
    OUTPUT_DIR / "quality_metrics.csv",
    index=False
)

print("\nResults saved to:", OUTPUT_DIR)

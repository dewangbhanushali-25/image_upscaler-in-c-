
from PIL import Image
import numpy as np
from pathlib import Path
from upscaler.cengine import resize

# Configuration
INPUT_IMAGE = Path("examples/diddy.png")
SCALE = 2

METHODS = [
    "nearest",
    "bilinear",
    "bilinear_fixed",
    "bicubic"
]

# Load image
if not INPUT_IMAGE.exists():
    raise FileNotFoundError(f"Image not found: {INPUT_IMAGE}")

image = Image.open(INPUT_IMAGE).convert("RGB")
input_array = np.asarray(image, dtype=np.uint8)

print("=" * 50)
print("REAL IMAGE UPSCALING TEST")
print("=" * 50)

print("Input dimensions:", image.size)
print("Input array shape:", input_array.shape)
print("Input dtype:", input_array.dtype)

# Output directory
output_dir = Path("examples/real_test_outputs")
output_dir.mkdir(exist_ok=True)

# Run each algorithm
for method in METHODS:

    print(f"\nTesting {method}...")

    output = resize(
        input_array,
        scale=SCALE,
        method=method
    )

    expected_shape = (
        input_array.shape[0] * SCALE,
        input_array.shape[1] * SCALE,
        3
    )

    assert output.shape == expected_shape, (
        f"Incorrect dimensions: {output.shape}"
    )

    assert output.dtype == np.uint8
    assert np.isfinite(output).all()

    # Save output
    output_image = Image.fromarray(output)
    output_path = output_dir / f"{method}.png"
    output_image.save(output_path)

    print("Output dimensions:", output_image.size)
    print("Output dtype:", output.dtype)
    print("Minimum pixel:", output.min())
    print("Maximum pixel:", output.max())
    print("Saved:", output_path)

print("\nAll real-image tests passed!")

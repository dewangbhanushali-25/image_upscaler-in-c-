import numpy as np
from upscaler.cengine import resize

image = np.zeros((64, 64, 3), dtype=np.uint8)
image[:32, :32] = [255, 0, 0]
image[:32, 32:] = [0, 255, 0]
image[32:, :32] = [0, 0, 255]
image[32:, 32:] = [255, 255, 255]

for method in [
    "nearest",
    "bilinear",
    "bilinear_fixed",
    "bicubic"
]:
    output = resize(image, scale=2, method=method)

    assert output.shape == (128, 128, 3)
    assert output.dtype == np.uint8

    print(f"{method}: {output.shape} - PASS")

print("All tests passed!")
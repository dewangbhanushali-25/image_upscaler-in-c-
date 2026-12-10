
import numpy as np
from skimage.metrics import peak_signal_noise_ratio
from skimage.metrics import structural_similarity
from upscaler.cengine import resize

image = np.random.default_rng(42).integers(
    0, 256, (425, 425, 3), dtype=np.uint8
)

normal = resize(image, 2, "bilinear")
fixed = resize(image, 2, "bilinear_fixed")

difference = np.abs(
    normal.astype(np.int16) - fixed.astype(np.int16)
)

print("Maximum pixel difference:", difference.max())
print("Mean pixel difference:", difference.mean())
print("Different channel values:", np.count_nonzero(difference))
print("PSNR between implementations:",
      peak_signal_noise_ratio(normal, fixed, data_range=255))
print("SSIM between implementations:",
      structural_similarity(normal, fixed, channel_axis=2, data_range=255))

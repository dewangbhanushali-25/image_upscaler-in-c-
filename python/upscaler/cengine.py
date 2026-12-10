
import ctypes
import numpy as np
from pathlib import Path

class UpsrImage(ctypes.Structure):
    _fields_ = [
        ("width", ctypes.c_int),
        ("height", ctypes.c_int),
        ("channels", ctypes.c_int),
        ("data", ctypes.POINTER(ctypes.c_uint8)),
    ]


LIBRARY_PATH = Path(__file__).resolve().parents[2] / "libupscaler.so"
lib = ctypes.CDLL(str(LIBRARY_PATH))

# C function signatures
lib.upsr_image_free.argtypes = [ctypes.POINTER(UpsrImage)]
lib.upsr_image_free.restype = None

RESIZERS = {
    "nearest": lib.upsr_resize_nn,
    "bilinear": lib.upsr_resize_bilinear,
    "bilinear_fixed": lib.upsr_resize_bilinear_fixed,
    "bicubic": lib.upsr_resize_bicubic,
}

for function in RESIZERS.values():
    function.argtypes = [
        ctypes.POINTER(UpsrImage),
        ctypes.c_int,
        ctypes.c_int,
    ]
    function.restype = ctypes.POINTER(UpsrImage)


def resize(image, scale=2, method="bicubic"):
    image = np.ascontiguousarray(image, dtype=np.uint8)

    if image.ndim == 2:
        image = image[:, :, None]

    if image.ndim != 3:
        raise ValueError("Expected grayscale or HWC image")

    height, width, channels = image.shape

    if width <= 0 or height <= 0 or channels <= 0:
        raise ValueError("Invalid image dimensions")

    if not 1 <= scale <= 8:
        raise ValueError("Scale must be between 1 and 8")

    if method not in RESIZERS:
        raise ValueError(f"Unknown method: {method}")

    dst_width = width * scale
    dst_height = height * scale

    # Keep the NumPy buffer alive while C uses its pointer.
    source = UpsrImage(
        width,
        height,
        channels,
        image.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8))
    )

    output_ptr = RESIZERS[method](
        ctypes.byref(source),
        dst_width,
        dst_height
    )

    if not output_ptr:
        raise MemoryError("C resizing failed")

    try:
        output = output_ptr.contents

        if not output.data:
            raise RuntimeError("C returned an invalid image buffer")

        result = np.ctypeslib.as_array(
            output.data,
            shape=(output.height * output.width * output.channels,)
        ).copy()

        return result.reshape(
            output.height,
            output.width,
            output.channels
        )

    finally:
        lib.upsr_image_free(output_ptr)

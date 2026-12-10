
import io
import sys
import time
from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image, ImageOps

# --------------------------------------------------
# Project configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent
PYTHON_DIR = ROOT / "python"

if str(PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(PYTHON_DIR))

from upscaler.cengine import resize

# --------------------------------------------------
# Streamlit page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Image Upscaler",
    page_icon="🖼️",
    layout="wide"
)

st.title("Image Upscaler")
st.markdown(
    "### Classical Image Processing Engine"
)
st.write(
    "A C-based image upscaling engine integrated "
    "with Python using ctypes."
)

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

st.sidebar.title("Configuration")

algorithm = st.sidebar.selectbox(
    "Select Algorithm",
    [
        "Nearest Neighbour",
        "Bilinear",
        "Fixed-point Bilinear",
        "Bicubic"
    ]
)

method_mapping = {
    "Nearest Neighbour": "nearest",
    "Bilinear": "bilinear",
    "Fixed-point Bilinear": "bilinear_fixed",
    "Bicubic": "bicubic"
}

scale = st.sidebar.selectbox(
    "Upscaling Factor",
    [2, 3, 4],
    index=0
)

compare_all = st.sidebar.checkbox(
    "Compare all algorithms",
    value=False
)

# --------------------------------------------------
# Image upload
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload an image",
    type=["png", "jpg", "jpeg", "bmp", "webp"]
)

if uploaded_file is not None:

    image = Image.open(uploaded_file)
    image = ImageOps.exif_transpose(image).convert("RGB")

    image_array = np.array(image, dtype=np.uint8)

    height, width, channels = image_array.shape

    if width * height > 12_000_000:
        st.error("Image is too large. Maximum supported input is 12 megapixels.")
        st.stop()

    st.subheader("Original Image")

    col1, col2 = st.columns(2)

    with col1:
        st.image(
            image,
            caption="Original Image",
            use_container_width=True
        )

    with col2:
        st.metric("Width", f"{width} px")
        st.metric("Height", f"{height} px")
        st.metric("Channels", channels)
        st.metric("Scale", f"{scale}x")

    # --------------------------------------------------
    # Upscaling function
    # --------------------------------------------------

    def upscale(method):

        start_time = time.perf_counter()

        output = resize(
            image_array,
            scale=scale,
            method=method
        )

        elapsed = time.perf_counter() - start_time

        return np.asarray(output), elapsed

    # --------------------------------------------------
    # Run upscaling
    # --------------------------------------------------

    if st.button("Upscale Image", type="primary"):

        try:

            if compare_all:

                methods = method_mapping

                results = {}

                progress = st.progress(0)

                for index, (name, method) in enumerate(
                    methods.items()
                ):

                    output, elapsed = upscale(method)

                    results[name] = (output, elapsed)

                    progress.progress(
                        (index + 1) / len(methods)
                    )

                st.session_state["results"] = results

            else:

                output, elapsed = upscale(
                    method_mapping[algorithm]
                )

                st.session_state["results"] = {
                    algorithm: (output, elapsed)
                }

        except Exception as error:

            st.error("Upscaling failed.")
            st.exception(error)

    # --------------------------------------------------
    # Display results
    # --------------------------------------------------

    if "results" in st.session_state:

        st.divider()

        st.subheader("Upscaled Results")

        results = st.session_state["results"]

        for name, (output, elapsed) in results.items():

            st.markdown(f"### {name}")

            col1, col2 = st.columns(2)

            with col1:

                st.image(
                    image,
                    caption="Original",
                    use_container_width=True
                )

            with col2:

                st.image(
                    output,
                    caption="Upscaled",
                    use_container_width=True
                )

            output_height, output_width, _ = output.shape

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                "Processing Time",
                f"{elapsed * 1000:.2f} ms"
            )

            metric2.metric(
                "Output Width",
                f"{output_width} px"
            )

            metric3.metric(
                "Output Height",
                f"{output_height} px"
            )

            # Download output

            buffer = io.BytesIO()

            Image.fromarray(output).save(
                buffer,
                format="PNG"
            )

            st.download_button(
                label=f"Download {name}",
                data=buffer.getvalue(),
                file_name=f"{name}_{scale}x.png",
                mime="image/png",
                key=f"download_{method_mapping.get(name, name)}"
            )

            st.divider()

else:

    st.info("Upload an image to begin.")

# --------------------------------------------------
# Footer
# --------------------------------------------------

st.caption(
    "Powered by C11, Python, ctypes and Streamlit."
)

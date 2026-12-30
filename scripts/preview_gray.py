"""Make a grayscale preview PNG from one JWST FITS file."""

import sys
from pathlib import Path

import numpy as np
from astropy.io import fits
from PIL import Image
from scipy import ndimage

BLACK_PERCENTILE = 1
WHITE_PERCENTILE = 99.5
ASINH_SOFTENING = 0.1
PREVIEW_WIDTH = 2000


def find_star_holes(data):
    """Return NaN pixels fully enclosed by data: saturated star cores"""
    missing = np.isnan(data)
    return ndimage.binary_fill_holes(~missing) & missing


def stretch(data):
    black, white = np.nanpercentile(data, [BLACK_PERCENTILE, WHITE_PERCENTILE])
    scaled = np.clip((data - black) / (white - black), 0, 1)
    curved = np.arcsinh(scaled / ASINH_SOFTENING) / np.arcsinh(1 / ASINH_SOFTENING)
    curved = np.nan_to_num(curved)
    curved[find_star_holes(data)] = 1
    return curved


def main(input_path, output_path):
    data = fits.getdata(input_path, "SCI").astype(np.float32)
    pixels = (stretch(data) * 255).astype(np.uint8)
    image = Image.fromarray(np.flipud(pixels))
    height = round(image.height * PREVIEW_WIDTH / image.width)
    image = image.resize((PREVIEW_WIDTH, height), Image.Resampling.LANCZOS)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path)
    print("Saved", output_path, image.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

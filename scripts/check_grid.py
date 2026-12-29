"""Check that JWST FITS images share the same pixel grid."""

import sys

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS


def read_grid(path):
    header = fits.getheader(path, "SCI")
    shape = (header["NAXIS2"], header["NAXIS1"])
    return shape, WCS(header)


def corner_offset(reference, other, shape):
    """Largest distance in pixels between the same corners on two grids."""
    height, width = shape
    x = np.array([0, width - 1, 0, width - 1])
    y = np.array([0, 0, height - 1, height - 1])
    x_ref, y_ref = reference.world_to_pixel(other.pixel_to_world(x, y))
    return np.hypot(x_ref - x, y_ref - y).max()


def main(paths):
    ref_shape, ref_wcs = read_grid(paths[0])
    print("Reference:", paths[0], ref_shape)
    for path in paths[1:]:
        shape, wcs = read_grid(path)
        offset = corner_offset(ref_wcs, wcs, ref_shape)
        print(path, shape, f"max offset: {offset:.3f} px")


if __name__ == "__main__":
    main(sys.argv[1:])

"""Print basic facts about the science image in a JWST FITS file"""

import sys

import numpy as np
from astropy.io import fits


def main(path):
    with fits.open(path) as hdul:
        primary = hdul[0].header
        sci = hdul["SCI"]
        data = sci.data

        print("Filter:", primary["FILTER"], "/ pupil:", primary["PUPIL"])
        print("Unit:", sci.header["BUNIT"])
        print("Shape:", data.shape, data.dtype)
        print(f"Memory: {data.nbytes / 1e6:.0f} MB")
        print(f"NaN pixels: {np.isnan(data).mean():.1%}")

        percentiles = [0, 1, 50, 99, 100]
        values = np.nanpercentile(data, percentiles)
        for p, value in zip(percentiles, values, strict=True):
            print(f"  {p:>3}th percentile: {value:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])

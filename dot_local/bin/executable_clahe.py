#!/usr/bin/env python3
import os, sys
os.environ["OPENCV_IO_MAX_IMAGE_PIXELS"] = str(2**40)   # allow very large mosaics
import cv2, numpy as np

src, dst = sys.argv[1:3]
img = cv2.imread(src)                                   # BGR, uint8
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB); del img
L, a, b = cv2.split(lab); del lab

# 1) Local brightness contrast. Tile ≈ 50 µm (0.062 µm/px → ~800 px)
tile_px = 800
grid = (max(1, L.shape[1] // tile_px), max(1, L.shape[0] // tile_px))
L = cv2.createCLAHE(clipLimit=2.0, tileGridSize=grid).apply(L)

# 2) Colour stretch: push a/b away from the die's mean colour (via a lookup table, so it uses little memory)
def stretch(ch, gain=3.0):
    m = float(ch[::16, ::16].mean())
    lut = np.clip((np.arange(256) - m) * gain + 128, 0, 255).astype(np.uint8)
    return cv2.LUT(ch, lut)
a, b = stretch(a), stretch(b)

out = cv2.cvtColor(cv2.merge([L, a, b]), cv2.COLOR_LAB2BGR)
cv2.imwrite(dst, out)

"""Smoke test for an installed vc_reader wheel: import every module, then read a crop of open scroll data."""
import tempfile

import numpy as np

from vc_reader import _catalog, _reader, _thinning, _transforms, _views  # noqa: F401
from vc_reader import Catalog

scroll = next(s for s in Catalog.load().scrolls if s.id == "PHerc0800")
volume = list(scroll.volumes)[0]
# The reader keeps its cache database open, so the folder is left for the runner to clean up.
reader = volume.open(level=3, cache_dir=tempfile.mkdtemp())
z, y, x = (n // 2 for n in reader.shape)
crop = np.asarray(reader[z:z + 1, y - 128:y + 128, x - 128:x + 128])
print(scroll.id, "level 3", reader.shape, "crop", crop.shape, crop.dtype, "mean", round(float(crop.mean()), 2))
assert crop.shape == (1, 256, 256) and crop.max() > 0

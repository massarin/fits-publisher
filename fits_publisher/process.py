import io
import re
import numpy as np
from pathlib import Path
from astropy.io import fits
from astropy.nddata import block_reduce
from PIL import Image

MAX_MB = 45  # GitHub's recommended per-file limit is 50 MB


def _slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"[\s_]+", "-", text)


def _update_wcs(header, factor: int):
    for k in ("CRPIX1", "CRPIX2"):
        if k in header:
            header[k] = (header[k] - 0.5) / factor + 0.5
    for k in ("CD1_1", "CD1_2", "CD2_1", "CD2_2", "CDELT1", "CDELT2"):
        if k in header:
            header[k] = header[k] * factor
    return header


_GENERIC = {"data", "unknown", "none", "", None}


def _extract_meta(header, data, filename: str = "") -> dict:
    obj = header.get("OBJECT", "")
    name = (
        obj if obj.lower() not in _GENERIC
        else header.get("TARGNAME")
        or (Path(filename).stem if filename else None)
        or header.get("REGION")
        or "Unknown"
    )
    meta = {
        "object": name.strip(),
        "slug": _slugify(name.strip()),
        "telescope": header.get("TELESCOP", ""),
        "instrument": header.get("INSTRUME", ""),
        "date_obs": header.get("DATE-OBS", ""),
        "filter": header.get("FILTER") or header.get("BANDPASS", ""),
        "shape": list(data.shape),
        "ra": None,
        "dec": None,
        "fov_deg": 0.5,
    }
    if "CRVAL1" in header and "CRVAL2" in header:
        meta["ra"] = round(float(header["CRVAL1"]), 6)
        meta["dec"] = round(float(header["CRVAL2"]), 6)
    if "CD1_1" in header and "CD1_2" in header:
        scale_deg = float(np.sqrt(header["CD1_1"] ** 2 + header["CD1_2"] ** 2))
        meta["fov_deg"] = round(scale_deg * max(data.shape) * 1.1, 4)
    elif "CDELT1" in header:
        meta["fov_deg"] = round(abs(float(header["CDELT1"])) * max(data.shape) * 1.1, 4)
    return meta


def _make_preview(data, size: int = 400) -> bytes:
    arr = data.astype(np.float32)
    vmin, vmax = np.nanpercentile(arr, [1, 99])
    arr = np.clip((arr - vmin) / max(vmax - vmin, 1e-9), 0, 1)
    arr = (np.flipud(arr) * 255).astype(np.uint8)
    img = Image.fromarray(arr).resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return buf.getvalue()


def process(fits_path, max_mb: float = MAX_MB) -> tuple[bytes, bytes, dict]:
    """Return (fits_bytes, preview_bytes, meta) ready for upload."""
    fits_path = Path(fits_path)
    with fits.open(fits_path) as hdl:
        hdu = hdl[0]
        data = hdu.data.copy()
        header = hdu.header.copy()

    meta = _extract_meta(header, data, filename=fits_path.name)
    size_mb = fits_path.stat().st_size / 1e6

    if size_mb > max_mb:
        factor = max(2, int(np.ceil(max(data.shape) / 4096)))
        data = block_reduce(data.astype(np.float32), factor, func=np.mean)
        header = _update_wcs(header, factor)
        header["HISTORY"] = f"Downsampled x{factor} for web publishing"
        buf = io.BytesIO()
        fits.HDUList([fits.PrimaryHDU(data, header)]).writeto(buf)
        fits_bytes = buf.getvalue()
    else:
        fits_bytes = fits_path.read_bytes()

    preview_bytes = _make_preview(data)
    return fits_bytes, preview_bytes, meta

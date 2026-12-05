from concurrent.futures import ThreadPoolExecutor
import io
from typing import Dict, List, Optional
import urllib.parse
import urllib.request
import streamlit as st
from PIL import Image, ImageOps


def preprocess_image(uploaded_file, max_size: int = 896) -> Image.Image:
    """Memperbaiki orientasi EXIF dan mengecilkan resolusi gambar agar unggah cepat & hemat kuota."""
    img = Image.open(uploaded_file)
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    return img


def _download_valid_image(url: str, timeout: float = 3.0) -> Optional[bytes]:
    """Mengunduh gambar dan memvalidasi keutuhannya menggunakan Pillow."""
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            raw = resp.read()
            if len(raw) < 800:
                return None
            with Image.open(io.BytesIO(raw)) as im:
                im = im.convert("RGB")
                buf = io.BytesIO()
                im.save(buf, format="PNG")
                return buf.getvalue()
    except Exception:
        return None


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_product_image(query: str) -> Optional[bytes]:
    """Mencari foto kemasan produk alternatif secara cepat."""
    clean_q = query.strip()
    if not clean_q:
        return None

    thumb_query = urllib.parse.quote_plus(f"{clean_q} kemasan produk")
    thumb_url = f"https://tse2.mm.bing.net/th?q={thumb_query}&w=320&h=320&c=7&rs=1&p=0"
    return _download_valid_image(thumb_url, timeout=3.0)


def fetch_alternative_images_parallel(queries: List[str]) -> Dict[str, Optional[bytes]]:
    """Mengambil seluruh gambar produk alternatif secara paralel agar tidak memblokir UI."""
    unique_queries = [q.strip() for q in queries if q and q.strip()]
    if not unique_queries:
        return {}

    results: Dict[str, Optional[bytes]] = {}
    with ThreadPoolExecutor(max_workers=min(3, len(unique_queries))) as executor:
        future_map = {executor.submit(fetch_product_image, q): q for q in unique_queries}
        for future, q in future_map.items():
            try:
                results[q] = future.result(timeout=4.0)
            except Exception:
                results[q] = None
    return results
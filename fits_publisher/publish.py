import json
from pathlib import Path
from .viewer import render_viewer, render_gallery


def publish_image(config: dict, slug: str, fits_bytes: bytes, preview_bytes: bytes, meta: dict):
    repo = Path(config["repo_path"]).expanduser().resolve()

    (repo / "fits").mkdir(exist_ok=True)
    (repo / "preview").mkdir(exist_ok=True)
    (repo / f"view/{slug}").mkdir(parents=True, exist_ok=True)

    (repo / f"fits/{slug}.fits").write_bytes(fits_bytes)
    (repo / f"preview/{slug}.jpg").write_bytes(preview_bytes)
    (repo / f"view/{slug}/index.html").write_text(render_viewer(meta))

    gallery_path = repo / "gallery.json"
    items = json.loads(gallery_path.read_text()) if gallery_path.exists() else []
    if not any(it["slug"] == slug for it in items):
        items.append(meta)
    gallery_path.write_text(json.dumps(items, indent=2))
    (repo / "index.html").write_text(render_gallery(items))

    if not (repo / ".nojekyll").exists():
        (repo / ".nojekyll").touch()

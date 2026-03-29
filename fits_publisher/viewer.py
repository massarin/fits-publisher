VIEWER_HTML = """\
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <script src="https://aladin.cds.unistra.fr/AladinLite/api/v3/latest/aladin.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ background: #000; color: #fff; font-family: system-ui, sans-serif;
           height: 100vh; display: flex; flex-direction: column; }}
    #bar {{ padding: 8px 14px; background: #111; display: flex;
            align-items: center; gap: 16px; border-bottom: 1px solid #222; }}
    #bar a {{ color: #666; font-size: .85rem; text-decoration: none; }}
    #bar a:hover {{ color: #aaa; }}
    h1 {{ font-size: .95rem; font-weight: 500; white-space: nowrap; }}
    #meta {{ font-size: .78rem; color: #666; }}
    #aladin-lite-div {{ flex: 1; }}
  </style>
</head>
<body>
  <div id="bar">
    <a href="../../">&#8592; Gallery</a>
    <h1>{title}</h1>
    <span id="meta">{meta_str}</span>
  </div>
  <div id="aladin-lite-div"></div>
  <script>
    A.init.then(() => {{
      let aladin = A.aladin('#aladin-lite-div', {{
        target: '{target}',
        fov: {fov},
        cooFrame: 'equatorial',
        showCooGridControl: true,
        showSimbadPointerControl: true,
      }});
      aladin.displayFITS('../../fits/{slug}.fits');
    }});
  </script>
</body>
</html>
"""

CARD_HTML = """\
    <a class="card" href="view/{slug}/">
      <img src="preview/{slug}.jpg" alt="{title}" loading="lazy">
      <div class="card-body">
        <div class="card-title">{title}</div>
        <div class="card-meta">{meta_str}</div>
      </div>
    </a>
"""

GALLERY_HTML = """\
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>FITS Gallery</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ background: #0a0a0a; color: #ddd; font-family: system-ui, sans-serif; padding: 32px; }}
    h1 {{ font-size: 1.4rem; margin-bottom: 24px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 14px; }}
    .card {{ background: #161616; border-radius: 8px; overflow: hidden;
             text-decoration: none; color: inherit; transition: transform .15s; display: block; }}
    .card:hover {{ transform: scale(1.02); }}
    .card img {{ width: 100%; aspect-ratio: 1; object-fit: cover; background: #1e1e1e; display: block; }}
    .card-body {{ padding: 10px 12px; }}
    .card-title {{ font-size: .9rem; font-weight: 500; margin-bottom: 3px; }}
    .card-meta {{ font-size: .72rem; color: #666; }}
    p.empty {{ color: #444; margin-top: 40px; }}
  </style>
</head>
<body>
  <h1>FITS Gallery</h1>
  <div class="grid">
{cards}
  </div>
</body>
</html>
"""


def _meta_str(meta: dict) -> str:
    parts = [p for p in (meta.get("telescope"), meta.get("date_obs"), meta.get("filter")) if p]
    return " · ".join(parts[:3])


def render_viewer(meta: dict) -> str:
    target = (
        f"{meta['ra']} {meta['dec']}" if meta.get("ra") is not None else meta["object"]
    )
    return VIEWER_HTML.format(
        title=meta["object"],
        meta_str=_meta_str(meta),
        target=target,
        fov=meta.get("fov_deg", 0.5),
        slug=meta["slug"],
    )


def render_gallery(items: list[dict]) -> str:
    cards = "".join(
        CARD_HTML.format(slug=it["slug"], title=it["object"], meta_str=_meta_str(it))
        for it in reversed(items)  # newest first
    )
    return GALLERY_HTML.format(cards=cards or '    <p class="empty">No images yet.</p>')

import click
from pathlib import Path


@click.command()
@click.argument("fits_path", type=click.Path(exists=True))
@click.option("--repo-path", default=".", show_default=True, help="Path to local GitHub Pages repo")
@click.option("--title", "-t", default=None, help="Override object name")
@click.option("--slug", "-s", default=None, help="Override URL slug")
def cli(fits_path, repo_path, title, slug):
    """Process a FITS file and write it into a GitHub Pages repo."""
    from .process import process, _slugify
    from .publish import publish_image

    click.echo(f"Processing {fits_path}…")
    fits_bytes, preview_bytes, meta = process(fits_path)

    if title:
        meta["object"] = title
        meta["slug"] = _slugify(title)
    if slug:
        meta["slug"] = slug

    publish_image({"repo_path": repo_path}, meta["slug"], fits_bytes, preview_bytes, meta)
    click.echo(f"Done — {Path(repo_path).resolve()}/view/{meta['slug']}/")

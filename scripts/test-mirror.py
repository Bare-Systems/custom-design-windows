#!/usr/bin/env python3
"""Verify the captured site, coastal theme and GitHub Pages routes."""
import json
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
dist = root / "dist"
manifest = json.loads((root / "vendor/legacy/manifest.json").read_text())
base = os.getenv("SITE_BASE", "/custom-design-windows/")
if base == "":
    base = "/custom-design-windows/"

mirror = json.loads((dist / "mirror-manifest.json").read_text())
assert mirror["javascript"].startswith("assets/mirror-"), "Patched JavaScript must be content-fingerprinted"
assert not (dist / manifest["javascript"]).exists(), "Do not publish original filename for edited JavaScript"
app = (dist / mirror["javascript"]).read_text()
html = (dist / "index.html").read_text()
style = dist / manifest["stylesheet"]

assert style.is_file(), "Original stylesheet was not copied"
assert "const Yp=" in app, "Original React app missing"
# The copied bundle is patched at build time: catch syntax errors before Pages deploy.
subprocess.run(
    ["node", "--check", str(dist / mirror["javascript"])],
    check=True,
)
assert "Custom Design Windows" in app, "Original content absent"
assert "lN=()=>c.jsx(CoastalFooter," in app, "Shared coastal footer missing"
assert "Made by BareSystems" in app, "BareSystems credit was not rendered"
assert "https://github.com/Bare-Systems" in app, "BareSystems GitHub link missing"
assert "Major credit cards accepted" in app, "Payment information missing"
assert "Over 40 years serving Broward County." in app, "Local experience missing from footer"
assert "Reduce your energy costs with stylish and functional Solar Screen Shades!" not in app, "Legacy promo still present"
assert "Proudly Serving Broward County, Florida | Like" not in app, "Legacy Facebook strip still present"
assert "Credit Cards Accepted" not in app, "Legacy payment logo tile still present"
assert app.count('children:"Fort Lauderdale, Florida"') == 2, "Missing city-only header or Contact address"
assert 'className: "coastal-footer-location", children: "Fort Lauderdale, Florida"' in app, "Footer location missing"
assert "2460 E Commercial Blvd." not in app, "Legacy street address still present"
assert "Suite 204" not in app, "Legacy suite number still present"
assert "Fort Lauderdale, FL 33308" not in app, "Legacy ZIP code still present"
assert "Dale Ellen Iarossi" in app, "Original company history absent"
assert "Custom Design Windows" in html, "Original page metadata absent"

assert 'id: "home-hero-title"' in app, "Coastal homepage hero missing"
theme_asset = next((dist / "assets").glob("coastal-*.css"))
theme_path = base + "assets/" + theme_asset.name
footer_image = next((dist / "assets").glob("intracoastal-footer-*.webp"))
assert f'image:"{base}assets/{footer_image.name}"' in app, "Footer window image is not linked"
for image_name in ("intracoastal-window", "intracoastal-window-mobile"):
    image = next((dist / "assets").glob(f"{image_name}-[0-9a-f]*.webp"))
    image_path = base + "assets/" + image.name
    assert f'"{image_path}"' in app, f"Homepage does not reference {image_name}"
    assert f'rel="preload" as="image" href="{image_path}"' in html, f"Missing preload for {image_name}"

project_photos = sorted((root / "assets" / "projects").glob("*.webp"))
assert project_photos, "Recent project photos are missing"
assert 'className: "project-gallery-stage"' in app, "Pinned project gallery was not built"
assert "project-gallery-stage" in theme_asset.read_text(), "Pinned project gallery styles are missing"
gallery_marker = "c.jsx(ProjectGallery, {react: m, jsxRuntime: c, photos: "
assert gallery_marker in app, "Project gallery photo list is missing"
slides, _ = json.JSONDecoder().raw_decode(app.split(gallery_marker, 1)[1])
published_photos = []
for photo in project_photos:
    image_name = photo.stem
    images = list((dist / "assets").glob(f"{image_name}-*.webp"))
    assert len(images) == 1, f"Expected one published copy of {image_name}"
    published_photos.append(base + "assets/" + images[0].name)
assert sorted(slide["src"] for slide in slides) == sorted(published_photos), "Gallery must use each recent project photo once"

for media in manifest["media"]:
    assert (dist / media["file"]).is_file(), f"Missing original media {media['file']}"
    assert media["source"] not in app, f"External image URL not migrated: {media['file']}"

for path in manifest["routes"]:
    entry = dist / (path.lstrip("/") + "/index.html" if path != "/" else "index.html")
    assert entry.is_file(), f"Missing route {path}"
    entry_html = entry.read_text()
    assert f'rel="stylesheet" href="{theme_path}"' in entry_html, f"Theme missing from {path}"
    if path != "/":
        assert 'rel="preload" as="image"' not in entry_html, f"Unexpected hero preload on {path}"
        target = base.rstrip("/") + path
        assert '"' + target + '"' in app, f"Router path not rebased: {path}"

assert (dist / "404.html").is_file()
assert (dist / "robots.txt").is_file()
assert ('"' + base + mirror["javascript"] + '"') in html, "Wrong JS path"
assert ('"' + base + manifest["stylesheet"] + '"') in html, "Wrong CSS path"
assert "https://vibe.filesafe.space/" not in app, "Media CDN still referenced"
endpoint = os.environ.get("CONTACT_API_URL", "").strip()
if endpoint:
    assert endpoint in app, "Configured Worker endpoint not present"
    assert "Contact request failed" in app, "Form does not await sending result"
else:
    assert "https://backend.leadconnectorhq.com/external-tracking/events" in app, "Original form integration absent"
print(f"Verified coastal theme, {len(manifest['routes'])} routes and {len(manifest['media'])} captured images")

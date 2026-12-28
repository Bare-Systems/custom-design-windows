#!/usr/bin/env python3
"""Publish the site from the original compiled React bundle and local theme.

Input: captured site under vendor/legacy/, coastal theme under theme/, and project photos under assets/projects/.
Output: dist/ with GitHub Pages-safe links and real HTML entries for each route.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "vendor" / "legacy"
THEME = ROOT / "theme"
PROJECT_PHOTOS = ROOT / "assets" / "projects"
DEST = ROOT / "dist"
CONTACT_ORIGINAL = "https://backend.leadconnectorhq.com/external-tracking/events"


def validated_base() -> str:
    base = (os.environ.get("SITE_BASE") or "/custom-design-windows/").strip()
    if not re.fullmatch(r"/(?:[A-Za-z0-9_-]+/)*", base):
        raise ValueError("SITE_BASE must be '/' or '/name/' (ending in /)")
    return base


def replace_company_address(app: str) -> str:
    paragraph = 'c.jsx("p",{className:"%s",children:"%s"})'
    address_locations = (
        ("header", "text-sm text-gray-300 mt-1", False),
        ("footer", "text-sm", True),
        ("contact page", "text-lg", True),
    )
    for section, first_line_class, has_suite in address_locations:
        city_class = first_line_class.removesuffix(" mt-1")
        lines = [paragraph % (first_line_class, "2460 E Commercial Blvd.")]
        if has_suite:
            lines.append(paragraph % (city_class, "Suite 204"))
        lines.append(paragraph % (city_class, "Fort Lauderdale, FL 33308"))
        original = ",".join(lines)
        if app.count(original) != 1:
            raise ValueError(f"Cannot safely locate the original company address in the {section}")
        app = app.replace(original, paragraph % (first_line_class, "Fort Lauderdale, Florida"))
    return app


def publish_asset(source: Path) -> str:
    content = source.read_bytes()
    fingerprint = hashlib.sha256(content).hexdigest()[:12]
    asset = f"assets/{source.stem}-{fingerprint}{source.suffix}"
    (DEST / asset).write_bytes(content)
    return asset


def apply_home_theme(app: str, base: str, desktop_image: str, mobile_image: str) -> str:
    # Keep the original project photo with the introduction below the new hero.
    intro = 'c.jsxs("div",{className:"max-w-4xl mx-auto px-4 py-12",children:['
    call_button = (
        'c.jsx("div",{className:"text-center mb-8",children:c.jsxs("a",'
        '{href:"tel:954-654-0821",className:"inline-flex items-center justify-center '
        'gap-2 bg-[#f8f9fa] border border-gray-200 px-6 py-3 rounded-full text-lg '
        'font-medium hover:bg-gray-50 transition-colors shadow-sm",'
        'children:[c.jsx("span",{children:"📞"})," Tap to Call Us Now (954) 654-0821"]})}),'
    )
    photo = 'c.jsx("div",{className:"mb-12 rounded-lg overflow-hidden relative",children:'
    original = intro + call_button + photo
    if app.count(original) != 1:
        raise ValueError("Cannot safely locate the original homepage introduction")

    hero = f'''
    c.jsxs("section", {{className: "home-hero", "aria-labelledby": "home-hero-title", children: [
        c.jsxs("picture", {{className: "home-hero-image", children: [
            c.jsx("source", {{media: "(width < 640px)", srcSet: {json.dumps(mobile_image)}}}),
            c.jsx("img", {{src: {json.dumps(desktop_image)}, width: 1902, height: 827,
                alt: "Linen drapes and a Roman shade frame a view of the Intracoastal Waterway"}})
        ]}}),
        c.jsxs("div", {{className: "home-hero-copy", children: [
            c.jsx("p", {{className: "home-hero-location", children: "Fort Lauderdale, Florida"}}),
            c.jsxs("h1", {{id: "home-hero-title", children: ["Custom Design", c.jsx("br", {{}}), " Windows"]}}),
            c.jsx("p", {{className: "home-hero-description", children: "Made-to-measure draperies, shades and blinds."}}),
            c.jsxs("div", {{className: "home-hero-actions", children: [
                c.jsx(Te, {{to: {json.dumps(base + 'contact')}, className: "home-hero-consultation",
                    children: "Free in-home consultation"}}),
                c.jsx("a", {{href: "tel:954-654-0821", className: "home-hero-phone", children: "(954) 654-0821"}})
            ]}})
        ]}})
    ]}}),
    '''
    themed_intro = 'c.jsxs("div",{className:"home-intro",children:['
    themed_photo = 'c.jsx("div",{className:"home-intro-photo",children:'
    return app.replace(original, hero + themed_intro + themed_photo)


def apply_project_gallery(app: str, base: str) -> str:
    examples = (
        ("ocean-view-bedroom-shades.webp", 1320, 990, "Roller shades and patterned drapes on two ocean-view bedroom windows"),
        ("ocean-view-living-room-drapery.webp", 990, 1320, "Patterned drapes frame an ocean view in a living room"),
        ("patterned-bedroom-drapery.webp", 1320, 990, "Floor-to-ceiling patterned drapery in a bedroom with yellow bedding"),
        ("kitchen-corner-shades.webp", 1320, 990, "Light-filtering Roman shades on two windows above a corner kitchen counter"),
        ("layered-bedroom-drapery.webp", 1320, 990, "Sheer curtains framed by gray floor-length drapes in a bedroom"),
    )
    captured_photos = {
        "f4d8730b-7a59-4d17-9f7b-7b2ead902d05.jpg": (550, 414, "Ivory drapes around a living room bay window"),
        "9d07dc46-9c0a-4a63-89fd-751e3358e22e.jpg": (533, 400, "A wide roller shade framed by patterned living room drapes"),
        "ef7a7b43-ba1b-4a69-a64a-b3fb6f7572e3.jpg": (300, 400, "Gray corner drapes and translucent shades beside white planters"),
        "993624d3-ce9a-409a-835e-789f58545ec5.jpg": (300, 400, "Green outdoor curtains on a pergola beside a pool"),
        "16fe14b3-de30-47e4-a9d2-7f0c39e8fffd.jpg": (533, 400, "Cream corner drapes topped with a floral valance"),
        "9ffc36f6-6b7d-4206-930f-286a5afad662.jpg": (308, 400, "Floor-length drapes and a floral valance around adjoining windows"),
    }
    old_gallery = re.search(
        r'mN=\(\)=>\{const e=(?P<images>\[[^\]]+\]);return c\.jsxs\(Yn,\{children:\['
        r'(?P<metadata>c\.jsx\(qn,\{title:"Gallery",description:"[^"]+"\}\)),(?P<content>.*?)\},(?=vN=\(\)=>)',
        app,
        re.S,
    )
    if not old_gallery:
        raise ValueError("Cannot safely locate the original gallery page")
    content = old_gallery["content"]
    featured = re.search(r'c\.jsx\("img",\{src:("[^"]+"),alt:"Recent Project"', content)
    contact = re.search(r'c\.jsx\(Te,\{to:"[^"]+",className:"[^"]+",children:"Get a FREE 1st Time In-Home Consultation Today"\}\)', content)
    if not featured or not contact:
        raise ValueError("Cannot locate the original gallery photo or consultation link")

    images = [
        {"src": base + publish_asset(PROJECT_PHOTOS / filename), "alt": alt, "width": width, "height": height}
        for filename, width, height, alt in examples
    ]
    for src in [json.loads(featured[1]), *json.loads(old_gallery["images"])]:
        width, height, alt = captured_photos[Path(src).name]
        images.append({"src": src, "alt": alt, "width": width, "height": height})

    gallery = f'''mN=()=>c.jsxs(Yn, {{children: [
        {old_gallery["metadata"]},
        c.jsx(ProjectGallery, {{react: m, jsxRuntime: c, photos: {json.dumps(images)},
            resetScroll: m.useContext(Ka).navigationType === "PUSH"}}),
        c.jsx("div", {{className: "project-gallery-contact", children: {contact[0]}}})
    ]}}),'''
    return app[:old_gallery.start()] + gallery + app[old_gallery.end():]


def build() -> None:
    base = validated_base()
    manifest = json.loads((SNAPSHOT / "manifest.json").read_text(encoding="utf-8"))
    routes = manifest["routes"]
    if "/" not in routes or "/about" not in routes or "/contact" not in routes:
        raise ValueError("The original route manifest is incomplete")

    if DEST.exists():
        shutil.rmtree(DEST)
    shutil.copytree(SNAPSHOT / "assets", DEST / "assets")
    theme_css = base + publish_asset(THEME / "coastal.css")
    desktop_image = base + publish_asset(THEME / "intracoastal-window.webp")
    mobile_image = base + publish_asset(THEME / "intracoastal-window-mobile.webp")

    app_file = DEST / manifest["javascript"]
    original = app_file.read_text(encoding="utf-8")
    marker = "const Yp="
    if marker not in original:
        raise ValueError("Cannot find original app entry in compiled JS")
    runtime, app = original.split(marker, 1)

    # Images were copied from the ORIGINAL live site's CDN into vendor/legacy.
    # Replace their URLs with local paths; these will survive closing the old host.
    image_rewrites = {}
    for media in manifest["media"]:
        upstream, stored = media["source"], media["file"]
        if not (DEST / stored).is_file():
            raise ValueError(f"Missing captured media: {stored}")
        image_rewrites[upstream] = base + stored
    for upstream, local in image_rewrites.items():
        runtime = runtime.replace(upstream, local)
        app = app.replace(upstream, local)

    # Original React Router uses absolute paths. This affects the APP CODE only,
    # not vendor libraries.
    for route in sorted(routes, key=len, reverse=True):
        if not re.fullmatch(r"/[A-Za-z0-9/-]*", route):
            raise ValueError("Unsafe route string in original manifest: " + route)
        target = base if route == "/" else base.rstrip("/") + route
        needle = '"' + route + '"'
        if needle not in app:
            raise ValueError("Missing route in compiled original: " + route)
        app = app.replace(needle, '"' + target + '"')

    app = replace_company_address(app)
    app = apply_home_theme(app, base, desktop_image, mobile_image)
    app = apply_project_gallery(app, base)
    app = app.replace('children:"⭐ Free 1 hr Consultation"', 'children:"Free 1-hour consultation"')
    app = app.replace(
        'c.jsx("button",{className:"p-2 hover:bg-white/10 rounded-md transition-colors",',
        'c.jsx("button",{"aria-label":"Open navigation",className:"p-2 hover:bg-white/10 rounded-md transition-colors",',
    )
    app = app.replace(
        'c.jsx(Dy,{side:"right",className:"bg-[#1a1a1a] text-white border-gray-800 w-[300px] p-6",'
        'children:c.jsxs("nav",{className:"flex flex-col gap-6 mt-8",children:[',
        'c.jsx(Dy,{side:"right","aria-describedby":void 0,'
        'className:"bg-[#1a1a1a] text-white border-gray-800 w-[300px] p-6",'
        'children:c.jsxs("nav",{className:"flex flex-col gap-6 mt-8",'
        'children:[c.jsx(oN,{className:"sr-only",children:"Site navigation"}),',
    )

    # By default, preserve the current LeadConnector form integration exactly.
    # Once CONTACT_API_URL is set, send the same existing formData payload to
    # OUR Worker and only display the original success toast after a 2xx result.
    endpoint = os.environ.get("CONTACT_API_URL", "").strip()
    if endpoint:
        parsed = urlparse(endpoint)
        if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError("CONTACT_API_URL must be an HTTPS endpoint")
        legacy_call = (
            'fetch("' + CONTACT_ORIGINAL + '",{method:"POST",headers:{'
            '"Content-Type":"application/json",version:"2021-07-28"},'
            'body:JSON.stringify(l)}).catch(()=>{})'
        )
        upgraded_call = (
            'await fetch(' + json.dumps(endpoint, ensure_ascii=False) + ',{method:"POST",'
            'headers:{"Content-Type":"application/json"},body:JSON.stringify(l)})'
            '.then(response=>{if(!response.ok)throw Error("Contact request failed")})'
        )
        if app.count(legacy_call) != 1:
            raise ValueError("Cannot safely locate the original contact form POST")
        app = app.replace(legacy_call, upgraded_call)
    # Brand attribution: replace the original "Share This Page" Houzz tile
    # with the Bare Systems GitHub organization credit and its official avatar.
    # Keep the adjacent credit-card acceptance tile and all page layout intact.
    legacy_credit = (
        'c.jsxs("div",{className:"text-center",children:['
        'c.jsx("h3",{className:"font-bold mb-4",children:"Share This Page"}),'
        'c.jsx("a",{href:"https://www.houzz.com",target:"_blank",'
        'rel:"noreferrer",className:"inline-block",children:c.jsx("img",'
        '{src:"https://vibe.filesafe.space/1777487375540227367/assets/'
        '19533971-2662-4546-be89-ad9e0c3aa585.png",alt:"Houzz",'
        'className:"w-20 mx-auto"})})]})'
    )
    replacement_credit = (
        'c.jsxs("div",{className:"text-center",children:['
        'c.jsx("h3",{className:"font-bold mb-4",children:"Made by BareSystems"}),'
        'c.jsx("a",{href:"https://github.com/Bare-Systems",target:"_blank",'
        'rel:"noopener noreferrer",className:"inline-block",'
        '"aria-label":"BareSystems on GitHub",children:c.jsx("img",'
        '{src:"https://avatars.githubusercontent.com/u/262714297?v=4",'
        'alt:"BareSystems bear logo",className:"w-20 mx-auto"})})]})'
    )
    # Image URLs are normally localized earlier in the build; match the
    # rewritten local path as well as the unmodified original text.
    localized_credit = legacy_credit.replace(
        "https://vibe.filesafe.space/1777487375540227367/assets/"
        "19533971-2662-4546-be89-ad9e0c3aa585.png",
        base + "assets/19533971-2662-4546-be89-ad9e0c3aa585.png",
    )
    if app.count(localized_credit) != 1:
        raise ValueError("Cannot locate the original Houzz share tile safely")
    app = app.replace(localized_credit, replacement_credit)

    gallery_component = (THEME / "project-gallery.js").read_text(encoding="utf-8")
    app_file.write_text(runtime + marker + app + "\n" + gallery_component, encoding="utf-8")
    if "https://vibe.filesafe.space/" in app_file.read_text(encoding="utf-8"):
        raise ValueError("Unmigrated gallery images remain in JS")

    # Every modified JS bundle gets a content-addressed path. Without this the
    # site's original fixed Vite filename can stay cached across deployments,
    # including a previously broken copy, especially on mobile browsers.
    fingerprint = hashlib.sha256(app_file.read_bytes()).hexdigest()[:12]
    compiled_js = "assets/mirror-" + fingerprint + ".js"
    app_file.rename(DEST / compiled_js)
    (DEST / "mirror-manifest.json").write_text(
        json.dumps({"javascript": compiled_js, "original": manifest["javascript"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Load the coastal styles after the captured stylesheet.
    html = (SNAPSHOT / manifest["html"]).read_text(encoding="utf-8")
    html = html.replace('"/' + manifest["javascript"] + '"', '"' + base + compiled_js + '"')
    html = html.replace('"/' + manifest["stylesheet"] + '"', '"' + base + manifest["stylesheet"] + '"')
    html = html.replace('href="/favicon.svg"', 'href="' + base + 'favicon.svg"')
    html = html.replace("</head>", f'  <link rel="stylesheet" href="{theme_css}">\n  </head>')
    for upstream, local in image_rewrites.items():
        html = html.replace(upstream, local)

    if "https://vibe.filesafe.space/" in html:
        raise ValueError("Unmigrated images in HTML")

    # This is a preview, not the live business domain: prevent indexing until
    # explicit production cutover with SITE_BASE=/ and ALLOW_INDEXING=1.
    public = base == "/" and os.environ.get("ALLOW_INDEXING") == "1"
    if not public:
        html = html.replace("</head>", '  <meta name="robots" content="noindex,nofollow" />\n  </head>')
    (DEST / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="10" fill="#1a1a1a"/>'
        '<text x="50%" y="53%" fill="#b8a970" font-family="serif"'
        ' font-size="20" text-anchor="middle" dominant-baseline="central">CW</text></svg>',
        encoding="utf-8",
    )
    hero_preload = (
        f'    <link rel="preload" as="image" href="{mobile_image}" media="(width < 640px)">\n'
        f'    <link rel="preload" as="image" href="{desktop_image}" media="(min-width: 640px)">\n  </head>'
    )
    for route in routes:
        target = DEST / route.lstrip("/") / "index.html" if route != "/" else DEST / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        route_html = html.replace("  </head>", hero_preload) if route == "/" else html
        target.write_text(route_html, encoding="utf-8")
    (DEST / "404.html").write_text(html, encoding="utf-8")
    (DEST / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n" if public else "User-agent: *\nDisallow: /\n",
        encoding="utf-8",
    )
    print(f"Coastal website: {len(routes)} routes, {len(image_rewrites)} captured photos")
    print("GitHub Pages base:", base)
    print("Contact form:", endpoint or CONTACT_ORIGINAL)
    print("Search indexing:", "enabled" if public else "disabled (preview)")


if __name__ == "__main__":
    build()

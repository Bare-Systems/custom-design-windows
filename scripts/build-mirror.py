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


def apply_coastal_footer(app: str, base: str, image: str) -> str:
    legacy_footer = re.search(
        r'aN=\[\{name:"HOME",path:"[^"]+"\}.*?\],lN=\(\)=>c\.jsx\("footer",.*?,(?=Yn=\(\{children:)',
        app,
    )
    if not legacy_footer:
        raise ValueError("Cannot safely locate the original shared footer")
    footer = (
        'lN=()=>c.jsx(CoastalFooter,{jsxRuntime:c,Link:Te,'
        f'base:{json.dumps(base)},image:{json.dumps(image)},icons:[P1,R1,j1]' + '}),'
    )
    app = app[:legacy_footer.start()] + footer + app[legacy_footer.end():]

    homepage_tail = re.search(
        r',c\.jsx\("div",\{className:"bg-\[#0f172a\] text-white py-4 text-center",'
        r'children:c\.jsxs\("p",\{className:"text-lg",children:\[c\.jsx\("span",'
        r'\{className:"text-\[#b8a970\] font-bold",children:"NEW!"\}\).*?(?=\]\}\),cN=\(\)=>)',
        app,
    )
    if not homepage_tail:
        raise ValueError("Cannot safely locate the original homepage footer sections")
    return app[:homepage_tail.start()] + app[homepage_tail.end():]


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
                c.jsx(ConsultationButton, {{jsxRuntime: c, Link: Te, to: {json.dumps(base + 'contact')}}}),
                c.jsx("a", {{href: "tel:954-654-0821", className: "home-hero-phone", children: "(954) 654-0821"}})
            ]}})
        ]}})
    ]}}),
    '''
    themed_intro = 'c.jsxs("div",{className:"home-intro",children:['
    themed_photo = 'c.jsx("div",{className:"home-intro-photo",children:'
    return app.replace(original, hero + themed_intro + themed_photo)


def publish_project_photos(base: str) -> dict:
    examples = (
        ("ocean-view-bedroom-shades.webp", 1320, 990, "49% 43%",
         "Roller shades and patterned drapes on two ocean-view bedroom windows"),
        ("ocean-view-living-room-drapery.webp", 990, 1320, "50% 47%",
         "Patterned drapes frame an ocean view in a living room"),
        ("patterned-bedroom-drapery.webp", 1320, 990, "40% 38%",
         "Floor-to-ceiling patterned drapery in a bedroom with yellow bedding"),
        ("kitchen-corner-shades.webp", 1320, 990, "50% 42%",
         "Light-filtering Roman shades on two windows above a corner kitchen counter"),
        ("layered-bedroom-drapery.webp", 1320, 990, "53% 39%",
         "Sheer curtains framed by gray floor-length drapes in a bedroom"),
    )
    return {
        filename: {
            "src": base + publish_asset(PROJECT_PHOTOS / filename),
            "alt": alt,
            "width": width,
            "height": height,
            "position": position,
        }
        for filename, width, height, position, alt in examples
    }


def apply_project_gallery(app: str, photos: list[dict]) -> str:
    old_gallery = re.search(
        r'mN=\(\)=>\{const e=\[[^\]]+\];return c\.jsxs\(Yn,\{children:\['
        r'(?P<metadata>c\.jsx\(qn,\{title:"Gallery",description:"[^"]+"\}\)),.*?\},(?=vN=\(\)=>)',
        app,
        re.S,
    )
    if not old_gallery:
        raise ValueError("Cannot safely locate the original gallery page")
    gallery = f'''mN=()=>c.jsxs(Yn, {{children: [
        {old_gallery["metadata"]},
        c.jsx(ProjectGallery, {{react: m, jsxRuntime: c, photos: {json.dumps(photos)},
            resetScroll: m.useContext(Ka).navigationType === "PUSH"}})
    ]}}),'''
    return app[:old_gallery.start()] + gallery + app[old_gallery.end():]


def apply_client_reviews(app: str) -> str:
    legacy_reviews = re.search(
        r'vN=\(\)=>\{const e=(?P<reviews>\[.*?\]);return c\.jsxs\(Yn,\{children:\['
        r'(?P<metadata>c\.jsx\(qn,\{title:"Reviews & Testimonials",description:"[^"]+"\}\)),'
        r'.*?\},(?=gN=\(\)=>)',
        app,
        re.S,
    )
    if not legacy_reviews:
        raise ValueError("Cannot safely locate the original testimonials")
    reviews = f'''vN=()=>c.jsxs(Yn, {{children: [
        {legacy_reviews["metadata"]},
        c.jsx(ClientReviews, {{jsxRuntime: c, reviews: {legacy_reviews["reviews"]}}})
    ]}}),'''
    return app[:legacy_reviews.start()] + reviews + app[legacy_reviews.end():]


def apply_faq_theme(app: str) -> str:
    legacy_faq = re.search(
        r'gN=\(\)=>c\.jsxs\(Yn,\{children:\['
        r'(?P<metadata>c\.jsx\(qn,\{title:"Custom Window Treatments FAQ",description:"[^"]+"\}\)),'
        r'.*?\]\}\),(?=yN=new sC)',
        app,
        re.S,
    )
    if not legacy_faq:
        raise ValueError("Cannot safely locate the original FAQ page")
    faq = f'''gN=()=>c.jsxs(Yn, {{children: [
        {legacy_faq["metadata"]},
        c.jsx(TreatmentFaq, {{jsxRuntime: c}})
    ]}}),'''
    return app[:legacy_faq.start()] + faq + app[legacy_faq.end():]


def apply_studio_pages(app: str, base: str, treatment_photo: dict) -> str:
    pages = (
        ("pN", "hN", "About Us", "StudioAbout", 2, 'className:"text-lg leading-relaxed",',
         {"image": base + "assets/2e3e7707-4c0d-4d42-96cb-6254e68f5c2f.jpg"}),
        ("dN", "fN", "Window Treatments", "StudioTreatments", 4, '(?:className:"text-lg",)?',
         {"photo": treatment_photo}),
    )
    for name, next_name, title, component, count, paragraph_class, media in pages:
        legacy_page = re.search(
            rf'{name}=\(\)=>c\.jsxs\(Yn,\{{children:\['
            rf'(?P<metadata>c\.jsx\(qn,\{{title:"{title}",description:"[^"]+"\}}\)),'
            rf'(?P<body>.*?)\]\}}\),(?={next_name}=\(\)=>)',
            app,
            re.S,
        )
        if not legacy_page:
            raise ValueError(f"Cannot safely locate the original {title} page")
        paragraphs = re.findall(
            rf'c\.jsx\("p",\{{{paragraph_class}children:("(?:[^"\\]|\\.)*")\}}\)',
            legacy_page["body"],
        )
        if len(paragraphs) != count:
            raise ValueError(f"Cannot safely locate the original {title} copy")

        props = json.dumps({
            "contact": base + "contact",
            "paragraphs": [json.loads(paragraph) for paragraph in paragraphs],
            **media,
        })
        themed_page = f'''{name}=()=>c.jsxs(Yn, {{children: [
            {legacy_page["metadata"]},
            c.jsx({component}, {{jsxRuntime: c, Link: Te, ...{props}}})
        ]}}),'''
        app = app[:legacy_page.start()] + themed_page + app[legacy_page.end():]
    return app


def apply_consultation_buttons(app: str, base: str) -> str:
    contact = json.dumps(base + "contact")
    button = f'c.jsx(ConsultationButton,{{jsxRuntime:c,Link:Te,to:{contact}}})'
    header = (
        f'c.jsx(Te,{{to:{contact},className:"bg-[#b8a970] text-black px-6 py-2 rounded-full font-medium '
        'hover:bg-[#a39660] transition-colors flex items-center gap-2",children:"⭐ Free 1 hr Consultation"})'
    )
    mobile = (
        f'c.jsxs(Te,{{to:{contact},className:"flex-1 flex flex-col items-center justify-center py-3 '
        'bg-[#b8a970] text-black hover:bg-[#a39660] transition-colors",children:['
        'c.jsx(N1,{size:20,className:"mb-1"}),c.jsx("span",{className:"text-xs font-medium",children:"Free Consult"})]})'
    )
    replacements = (
        (header, button),
        (mobile, f'c.jsx("div",{{className:"mobile-consultation",children:{button}}})'),
    )
    for original, replacement in replacements:
        if app.count(original) != 1:
            raise ValueError("Cannot safely locate the original consultation links")
        app = app.replace(original, replacement)
    return app


def apply_contact_theme(app: str) -> str:
    page = re.search(
        r'c\.jsx\(qn,\{title:"Contact Us",description:"[^"]+"\}\),'
        r'(?P<layout>c\.jsxs\("div",.*?)(?=\]\}\)\},mN=\(\)=>)',
        app,
        re.S,
    )
    if not page:
        raise ValueError("Cannot safely locate the original Contact page layout")
    layout = page["layout"]
    classes = (
        ("max-w-6xl mx-auto px-4 py-16", "contact-page"),
        ("text-center mb-12", "contact-intro"),
        ("grid md:grid-cols-2 gap-12", "contact-layout"),
        ("space-y-8", "contact-sidebar"),
        ("bg-[#f8f9fa] p-8 rounded-lg border border-gray-100", "contact-details"),
        ("bg-[#1a1a1a] text-white p-8 rounded-lg text-center", "contact-callout"),
        ("bg-white p-8 rounded-lg shadow-sm border border-gray-100", "contact-form"),
    )
    for original, themed in classes:
        needle = f'className:"{original}"'
        if layout.count(needle) != 1:
            raise ValueError(f"Cannot safely locate the {themed} section")
        layout = layout.replace(needle, f'className:"{themed}"')
    return app[:page.start("layout")] + layout + app[page.end("layout"):]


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
    footer_image = base + publish_asset(THEME / "intracoastal-footer.webp")
    project_photos = publish_project_photos(base)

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
    app = apply_coastal_footer(app, base, footer_image)
    app = apply_home_theme(app, base, desktop_image, mobile_image)
    app = apply_project_gallery(app, list(project_photos.values()))
    app = apply_client_reviews(app)
    app = apply_faq_theme(app)
    app = apply_studio_pages(app, base, project_photos["ocean-view-living-room-drapery.webp"])
    app = apply_consultation_buttons(app, base)
    app = apply_contact_theme(app)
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
    theme_components = [
        (THEME / filename).read_text(encoding="utf-8")
        for filename in (
            "project-gallery.js", "client-reviews.js", "treatment-faq.js", "coastal-footer.js",
            "consultation-button.js", "studio-pages.js",
        )
    ]
    app_file.write_text("\n".join([runtime + marker + app, *theme_components]), encoding="utf-8")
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

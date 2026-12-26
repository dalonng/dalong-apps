"""Render every locale as static files. No browser script or server-side routing."""
import argparse
import json
import re
from hashlib import sha256
from html import escape
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
PUBLIC = SOURCE.parent / "public"
ORIGIN = "https://dalonng.com"
EMAIL = "dalonng@gmail.com"
# Apple Support uses regional paths, independent of the site's BCP 47 tags.
LOCALES = {
    "zh-Hans": ("简体中文", "zh-cn"),
    "zh-Hant": ("繁體中文", "zh-tw"),
    "en": ("English", "en-us"),
    "de": ("Deutsch", "de-de"),
    "es": ("Español", "es-es"),
    "fr": ("Français", "fr-fr"),
    "ja": ("日本語", "ja-jp"),
    "ko": ("한국어", "ko-kr"),
}
PAGES = {"home": "", "support": "support/", "privacy": "privacy/"}
CURRENT = ' aria-current="page"'
PLACEHOLDER = re.compile(r"\[[^\]]+\]|\{[^}]+\}")


def root(lang):
    return "/" if lang == "zh-Hans" else f"/{lang.lower()}/"


def read(name):
    return (SOURCE / name).read_text(encoding="utf-8")


def translations(lang, reference):
    catalog = json.loads(read(f"locales/{lang}.json"))
    if catalog.keys() != reference.keys():
        raise ValueError(f"{lang}: mismatched translation keys {catalog.keys() ^ reference.keys()}")

    # Keep hrefs, markup and contact information out of translated prose.
    apple = f"https://support.apple.com/{LOCALES[lang][1]}"
    links = {
        "appleOffload": f"{apple}/108429",
        "appleHealth": f"{apple}/108779",
        "control": root(lang) + "privacy/#control",
    }
    tokens = {
        "[br]": "<br>",
        "[date]": '<time datetime="2026-12-26">',
        "[/date]": "</time>",
    }
    for tag, url in links.items():
        tokens[f"[{tag}]"] = f'<a href="{url}">'
        tokens[f"[/{tag}]"] = "</a>"

    result = {}
    for key, message in catalog.items():
        if key in ("privacyEmail", "supportEmail"):
            subject = "Privacy" if key == "privacyEmail" else "Support"
            tokens["{email}"] = f'<a href="mailto:{EMAIL}?subject=BeatSense%20{subject}">{EMAIL}</a>'
        if not message.strip() or PLACEHOLDER.findall(message) != PLACEHOLDER.findall(reference[key]):
            raise ValueError(f"{lang}.{key}: empty translation or changed placeholders")
        result[key] = PLACEHOLDER.sub(lambda m: tokens[m[0]], escape(message))
    return result


def page_html(lang, page, strings):
    path = PAGES[page]
    choices, alternates = [], []
    for code, (name, _) in LOCALES.items():
        url = root(code) + path
        current = CURRENT if code == lang else ""
        choices.append(f'      <a lang="{code}" hreflang="{code}" href="{url}"{current}>{name}</a>')
        alternates.append(f'  <link rel="alternate" hreflang="{code}" href="{ORIGIN}{url}">')
    alternates.append(f'  <link rel="alternate" hreflang="x-default" href="{ORIGIN}/{path}">')
    footer = "".join(
        f'<a href="{root(lang)}{route}">{strings[key]}</a>'
        for key, route in PAGES.items() if key != page
    )
    nav = {f"{key}Current": CURRENT if key == page else "" for key in PAGES}
    return read("layout.html").format(
        **strings, **nav, name=LOCALES[lang][0], email=EMAIL,
        title=strings[page + "Title"], description=strings[page + "Description"],
        canonical=ORIGIN + root(lang) + path, alternates="\n".join(alternates),
        choices="\n".join(choices), footer=footer,
        preload='\n  <link rel="preload" as="image" href="/assets/dawn.webp">' if page == "home" else "",
        main=read(page + ".html").format(**strings),
    )


def asset_url(path, data):
    # A changed asset needs a fresh URL while the CDN still holds the previous copy.
    version = sha256(data).hexdigest()[:12]
    return f"/{path.relative_to(PUBLIC).as_posix()}?v={version}"


def render():
    reference = json.loads(read("locales/zh-Hans.json"))
    output = {}
    stylesheet = PUBLIC / "styles.css"
    style_url = asset_url(stylesheet, stylesheet.read_bytes())
    for lang in LOCALES:
        strings = translations(lang, reference)
        strings.update(lang=lang, root=root(lang), styleUrl=style_url)
        folder = PUBLIC / root(lang).lstrip("/")
        for name in ("today", "week", "month"):
            asset = folder / "assets" / f"{name}.svg"
            output[asset] = read(asset.name).format(**strings)
            strings[name + "Url"] = asset_url(asset, output[asset].encode("utf-8"))
        for page, path in PAGES.items():
            output[folder / path / "index.html"] = page_html(lang, page, strings)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on missing or outdated pages")
    args = parser.parse_args()
    files = render()
    stale = []
    for path, text in files.items():
        if path.exists() and path.read_text(encoding="utf-8") == text:
            continue
        if args.check:
            stale.append(str(path.relative_to(PUBLIC)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    if stale:
        raise SystemExit("Run python3 site/render.py to update " + ", ".join(stale))
    print(f"{len(LOCALES)} locales, {len(files)} static files")

import argparse
import os
from pathlib import Path
from shutil import which

import pymupdf as pdf
from playwright.sync_api import sync_playwright


PAPER = pdf.Rect(0, 0, 460.8, 614.4)
LAYOUT = """
() => [...document.querySelectorAll('.page')].map((page, i) => {
    const errors = []
    const fail = message => errors.push('Page ' + (i + 1) + ' ' + message)
    const box = page.getBoundingClientRect()
    if (box.width !== 768 || box.height !== 1024) fail('must measure 768 × 1024 CSS pixels')
    const title = page.dataset.bookmark?.trim() || page.querySelector('article h1')?.innerText.trim()
    if (!title) fail('needs an article h1 or a data-bookmark on the page')
    for (const part of ['header', 'article', 'footer']) {
        const block = page.querySelector(':scope > ' + part)
        if (!block) {
            fail('needs a ' + part)
            continue
        }
        const bounds = block.getBoundingClientRect()
        const down = block.scrollHeight - block.clientHeight
        const across = block.scrollWidth - block.clientWidth
        if (down > 1 || across > 1) {
            fail(part + ' overflows by ' + down + ' px vertically and ' + across + ' px horizontally')
            continue
        }
        for (const child of block.querySelectorAll('*')) {
            const r = child.getBoundingClientRect()
            if (!r.width || !r.height || child.ownerSVGElement) continue
            if (r.left < box.left - 1 || r.right > box.right + 1 ||
                r.top < bounds.top - 1 || r.bottom > bounds.bottom + 1)
                fail('has content outside its ' + part + ' near ' + child.outerHTML.slice(0, 70))
        }
    }
    return {title, errors}
})
"""


def print_html(path):
    chrome = os.getenv("CHROME_PATH") or which("google-chrome") or which("chromium")
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=chrome, channel=None if chrome else "chrome")
        tab = browser.new_page(viewport={"width": 768, "height": 1024})
        tab.emulate_media(media="print")
        tab.goto(path.as_uri())
        tab.evaluate("Promise.all([...document.images].map(img => img.decode()))")
        tab.evaluate("document.fonts.ready")
        pages = tab.evaluate(LAYOUT)
        if not pages:
            raise ValueError("No .page sections")
        errors = [error for page in pages for error in page["errors"]]
        if errors:
            raise ValueError("\n".join(errors))
        titles = [page["title"] for page in pages]
        data = tab.pdf(prefer_css_page_size=True, print_background=True)
        return pdf.open(stream=data, filetype="pdf"), tab.title(), titles


def reading_copy(source, title, headings):
    if len(source) != len(headings):
        raise ValueError(f"Printed {len(source)} pages for {len(headings)} sections")
    result = pdf.open()
    for page in source:
        if abs(page.rect.width - 576) > 1 or abs(page.rect.height - 768) > 1:
            raise ValueError("Use the template's @page size and zero print margins")
        target = result.new_page(width=PAPER.width, height=PAPER.height)
        target.show_pdf_page(PAPER, source, page.number, keep_proportion=False)
    for page in source:
        for link in page.get_links():
            link["from"] *= page.rect.torect(PAPER)
            if link["kind"] in (pdf.LINK_GOTO, pdf.LINK_NAMED) and link.get("page", -1) >= 0:
                link = {"kind": pdf.LINK_GOTO, "page": link["page"],
                        "to": pdf.Point(0, 0), "from": link["from"]}
            elif link["kind"] != pdf.LINK_URI:
                raise ValueError(f"Unsupported link on page {page.number + 1}: {link}")
            result[page.number].insert_link(link)
    result.set_metadata({"title": title})
    result.set_toc([[1, heading, i] for i, heading in enumerate(headings, 1)])
    return result


def render(path):
    output = path.with_suffix(".pdf")
    proofs = path.with_name(path.stem + "-proof")
    document = reading_copy(*print_html(path))
    proofs.mkdir(exist_ok=True)
    data = document.tobytes(garbage=4, deflate=True)
    with pdf.open(stream=data, filetype="pdf") as check:
        for i, page in enumerate(check, 1):
            image = page.get_pixmap(dpi=300, colorspace=pdf.csGRAY)
            if (image.width, image.height) != (1920, 2560) or not page.get_text().strip():
                raise ValueError(f"Page {i} has wrong dimensions or no searchable text")
            image.save(proofs / f"{i:02}.png")
        print("PDF bookmarks")
        for _, heading, number in check.get_toc():
            print(number, heading)
        print("Fonts", sorted({font[3].split("+")[-1] for p in check for font in p.get_fonts()}))
    output.write_bytes(data)
    print(f"{output} · {len(document)} pages · {proofs}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("html", type=Path)
    args = parser.parse_args()
    if args.html.suffix.lower() not in (".html", ".htm"):
        parser.error("Expected an HTML source file")
    render(args.html.resolve())

import argparse
import base64
import fcntl
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

import pymupdf as pdf

ROOT = Path.home() / ".local/share/manta-reviews"
WIDTH, HEIGHT = 1920, 2560


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def write_json(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value))
    temp.replace(path)


def page_files(page, folder, title):
    scale = min(WIDTH / page.rect.width, HEIGHT / page.rect.height)
    matrix = pdf.Matrix(scale, scale)
    pix = page.get_pixmap(matrix=matrix, colorspace=pdf.csGRAY)
    x, y = (WIDTH - pix.width) // 2, (HEIGHT - pix.height) // 2
    image = pdf.Pixmap(pdf.csGRAY, (0, 0, WIDTH, HEIGHT), False)
    image.clear_with(255)
    pix.set_origin(x, y)
    image.copy(pix, image.irect)
    index = page.number + 1
    image.save(folder / f"{index}.png")

    def bounds(rect):
        box = pdf.Rect(rect) * page.rotation_matrix * matrix
        return [round((c + offset) / 2.5, 2) for c, offset in zip(box, (x, y, x, y))]

    words = [bounds(w[:4]) + [w[4]] for w in page.get_text("words")]
    links = []
    for link in page.get_links():
        if link["kind"] == pdf.LINK_GOTO and 0 <= link["page"] < len(page.parent):
            links.append([bounds(link["from"]), link["page"]])
        if link["kind"] == pdf.LINK_URI and re.match(
            r"^https?://", link["uri"], re.IGNORECASE
        ):
            links.append([bounds(link["from"]), link["uri"]])
    write_json(folder / f"{index}.json", {"words": words, "links": links})
    return {
        "title": title or f"Page {index}",
        "digest": hashlib.sha256(
            image.samples + json.dumps(links).encode()
        ).hexdigest(),
    }


def render(source, folder):
    original = folder / "manta.pdf"
    shutil.copyfile(source, original)
    with pdf.open(original) as doc:
        require(
            doc.is_pdf and not doc.needs_pass and len(doc),
            "Use an unlocked PDF with pages.",
        )
        titles = {}
        for _, title, number in doc.get_toc():
            titles.setdefault(number, title)
        return [page_files(p, folder, titles.get(p.number + 1)) for p in doc]


def load(path):
    return json.loads(path.read_text())


def add_draft(root, source, request, parent):
    public = root / "reader"
    manifest = public / "editions.json"
    editions = load(manifest) if manifest.exists() else []
    require(
        len(editions) == parent + 1,
        "A newer draft exists. Review that draft before revising.",
    )
    destination = public / "drafts" / request
    destination.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as staging:
        folder = Path(staging)
        pages = render(source, folder)
        if editions:
            require(
                (folder / "manta.pdf").read_bytes()
                != (public / "drafts" / editions[-1]["id"] / "manta.pdf").read_bytes(),
                "The PDF is unchanged.",
            )
        folder.rename(destination)
    editions.append({"id": request, "pages": pages})
    write_json(manifest, editions)


def serve(root, name, thread):
    for slug, entry, flags in [
        (name + "-ink", root / "ink/index.html", []),
        (name, root / "reader/manta.html", ["--thread", thread]),
    ]:
        cmd = [
            "page",
            "up",
            str(entry),
            "--name",
            slug,
            "--notes",
            "--days",
            "30",
            *flags,
        ]
        url = subprocess.check_output(cmd, text=True).strip()
        with urlopen(
            f"http://127.0.0.1:8700/{slug}/__review/config", timeout=10
        ) as response:
            config = json.load(response)
        if flags:
            require(
                config["chatEnabled"] and config["threadId"] == thread,
                "Check the Pages thread binding.",
            )
    print(url)


def start(root, args):
    home = Path(os.environ.get("T3CODE_HOME", Path.home() / ".t3"))
    state = home / "runtime/service-state.json"
    t3 = os.environ.get("T3_BIN") or shutil.which("t3")
    if not t3 and state.exists():
        t3 = home / "runtime/versions" / load(state)["activeVersion"] / "t3"
    if not t3:
        t3 = home / "bin/t3"
    require(Path(t3).is_file(), "Set T3_BIN to the T3 CLI for this thread.")
    details = subprocess.check_output(
        [t3, "thread", "show", args.thread, "--messages", "1", "--json"], timeout=20
    )
    require(
        json.loads(details)["thread"]["threadId"] == args.thread,
        "Check the originating T3 thread on this host.",
    )
    source = args.pdf.resolve(strict=True)
    config = root / "review.json"
    if config.exists():
        previous = load(config)
        require(
            previous["thread"] == args.thread,
            "Name belongs to another thread. Choose a new name.",
        )
        editions = load(root / "reader/editions.json")
        current = root / "reader/drafts" / editions[-1]["id"] / "manta.pdf"
        require(
            current.read_bytes() == source.read_bytes(),
            "Different PDF. Publish a revision or choose a new name.",
        )
    else:
        reader = root / "reader"
        reader.mkdir(exist_ok=True)
        (root / "ink").mkdir(exist_ok=True)
        (root / "ink/index.html").write_text("<!doctype html><title>Manta ink</title>")
        add_draft(root, source, "initial", -1)
        helper = root / "review.py"
        shutil.copyfile(__file__, helper)
        cmd = shlex.join(
            [
                shutil.which("uv") or "uv",
                "run",
                "--no-project",
                "--with",
                "pymupdf",
                "--with",
                "playwright",
                "python",
                str(helper),
            ]
        )
        settings = {
            "name": args.name,
            "thread": args.thread,
            "title": args.title or source.stem,
            "command": cmd,
        }
        template = (
            Path(__file__).resolve().parents[1] / "assets/reader.html"
        ).read_text()
        payload = json.dumps(settings).replace("<", r"\u003c")
        (reader / "manta.html").write_text(
            template.replace("__REVIEW_CONFIG__", payload)
        )
        write_json(config, {"thread": args.thread, "source": str(source)})
    serve(root, args.name, args.thread)


def snapshot(root, request):
    require(re.fullmatch("[a-z0-9]{8,25}", request), "Invalid note ID")
    prefix = request + "-"
    parts = {}
    with (root / "ink/index.html.notes.jsonl").open() as notes:
        for line in notes:
            note = json.loads(line)
            if note["id"].startswith(prefix):
                parts[int(note["id"][len(prefix) :])] = note
    require(
        0 in parts and len(parts) == int(parts[0]["quote"]) <= 352,
        "Incomplete ink snapshot.",
    )
    data = json.loads(
        b"".join(
            base64.b64decode(parts[i]["text"], validate=True) for i in range(len(parts))
        )
    )
    editions = load(root / "reader/editions.json")
    v, p = data["v"], data["p"]
    require(data["id"] == request and 0 <= v < len(editions), "Unknown draft.")
    draft = editions[v]
    require(
        draft["id"] == data["file"]
        and 0 <= p < len(draft["pages"]) == len(data["ink"]),
        "Page mismatch.",
    )
    return data, root / "reader/drafts" / draft["id"]


def read_ink(root, data, folder):
    from playwright.sync_api import sync_playwright

    print("Original source", load(root / "review.json")["source"])
    print("Reviewed PDF", folder / "manta.pdf")
    print(
        "Request", data["kind"], "page", data["p"] + 1, "active group", data.get("note")
    )
    print("Review discussion", json.dumps(data["discussion"], ensure_ascii=False))
    output = Path(tempfile.mkdtemp(prefix="manta-note-"))
    with sync_playwright() as engine:
        chrome = (
            os.environ.get("CHROME_PATH")
            or shutil.which("chromium")
            or shutil.which("google-chrome")
        )
        browser = engine.chromium.launch(
            **({"executable_path": chrome} if chrome else {"channel": "chrome"})
        )
        tab = browser.new_page()
        tab.route("**/*", lambda route: route.abort())
        tab.set_content((root / "reader/manta.html").read_text())

        def composite(name, strokes, background=None):
            raw = (
                base64.b64encode(background.read_bytes()).decode()
                if background
                else None
            )
            result = tab.evaluate("renderInk", [raw, strokes, data.get("note")])
            path = output / name
            path.write_bytes(base64.b64decode(result))
            print(path)

        for index, strokes in enumerate(data["ink"]):
            page = folder / f"{index + 1}.png"
            if strokes:
                composite(page.name, strokes, page)
            elif index == data["p"] or data["kind"] == "revise":
                print(page)
        if data.get("reply"):
            composite("follow-up.png", data["reply"])
        browser.close()


def main():
    parser = argparse.ArgumentParser()
    actions = parser.add_subparsers(dest="action", required=True)
    opening = actions.add_parser("start")
    opening.add_argument("pdf", type=Path)
    opening.add_argument("--thread", required=True)
    opening.add_argument("--name", required=True)
    opening.add_argument("--title")
    actions.add_parser("read").add_argument("request")
    publish = actions.add_parser("publish")
    publish.add_argument("request")
    publish.add_argument("pdf", type=Path)
    args = parser.parse_args()
    if args.action == "start":
        require(
            re.fullmatch("[a-z0-9][a-z0-9-]{0,52}", args.name),
            "Use a short lowercase URL slug.",
        )
        root = ROOT / args.name
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
    else:
        root = Path(__file__).resolve().parent
    with (root / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if args.action == "start":
            start(root, args)
            return
        data, folder = snapshot(root, args.request)
        if args.action == "read":
            read_ink(root, data, folder)
        else:
            require(data["kind"] == "revise", "Only Revise can publish a draft.")
            add_draft(root, args.pdf, args.request, data["v"])
            print("Published", root / "reader/drafts" / args.request / "manta.pdf")


if __name__ == "__main__":
    main()

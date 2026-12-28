import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import shlex
import socket
import subprocess
import sys


REGISTER = """
from http.client import HTTPConnection
import json
from pathlib import Path
import sys

try:
    body = sys.stdin.buffer.read()
    key = (Path.home() / "manta-review/state/device.key").read_text().strip()
    if not key:
        sys.exit("Missing Manta device key.")
    client = HTTPConnection("127.0.0.1", 18765, timeout=90)
    client.request("POST", "/v1/register", body, {
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
    })
    response = client.getresponse()
    if not 200 <= response.status < 300:
        sys.exit(f"Manta registration failed with HTTP {response.status}.")
    result = json.loads(response.read(4096))
    print(json.dumps({k: result[k] for k in ("root", "title", "name", "pages")}))
except Exception:
    sys.exit("Could not verify registration on Einstein.")
"""


def read_attachment(path, suffix, mib):
    if not path.is_absolute() or path.suffix.lower() != suffix or not path.is_file():
        raise ValueError(f"Supply an absolute path to a regular {suffix} file.")
    limit = mib * 1024 * 1024
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"The {suffix} file exceeds {mib} MiB.")
    return data


def executable():
    home = Path.home() / ".t3"
    state = home / "runtime/service-state.json"
    if not state.exists():
        return home / "bin/t3"
    version = json.loads(state.read_text())["activeVersion"]
    if not version or Path(version).name != version or version in {".", ".."}:
        raise ValueError("Invalid T3 runtime version.")
    return home / "runtime/versions" / version / "t3"


def verify_thread(thread):
    cli = executable()
    result = subprocess.check_output(
        [cli, "thread", "show", thread, "--messages", "0", "--json"], timeout=15
    )
    info = json.loads(result)["thread"]
    if info["threadId"] != thread or info["archived"] is not False:
        raise ValueError("T3 returned a different or archived thread.")


def register(host, payload):
    command = ["python3", "-I", "-c", REGISTER]
    if host != "einstein":
        command = ["ssh", "-T", "-oBatchMode=yes", "-oStrictHostKeyChecking=yes", "einstein", shlex.join(command)]
    response = subprocess.run(
        command, input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        stdout=subprocess.PIPE, timeout=120, check=True
    )
    return json.loads(response.stdout)


def main():
    parser = argparse.ArgumentParser(description="Queue a PDF for wireless delivery to Manta.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--thread", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--check", action="store_true", help="Check local inputs and the T3 thread without sending.")
    args = parser.parse_args()
    host = socket.gethostname().lower().removesuffix(".local")
    if host not in {"turing", "einstein", "eisenhower"}:
        raise ValueError("Run this command on Turing, Einstein or Eisenhower.")
    title = args.title.strip()
    if not title or len(title) > 100 or not title.isprintable():
        raise ValueError("Use a title with 1 to 100 printable characters.")
    pdf = read_attachment(args.pdf, ".pdf", 16)
    if not pdf.startswith(b"%PDF-"):
        raise ValueError("Missing PDF header.")
    source = read_attachment(args.source, ".html", 4).decode("utf-8") if args.source else None
    thread = args.thread
    if not re.fullmatch(r"[a-z0-9][a-z0-9:_-]{0,199}", thread):
        raise ValueError("Invalid thread ID.")
    verify_thread(thread)
    root = hashlib.sha256(pdf).hexdigest()
    if args.check:
        print(f"Local checks passed for {host} thread {thread}. Nothing sent. SHA-256 {root}")
        return
    result = register(host, {
        "host": host, "thread": thread, "title": title,
        "pdf": base64.b64encode(pdf).decode("ascii"), "source": source,
    })
    if (
        result["root"] != root or result["title"] != title
        or result["name"] not in {f"Margin - {root[:16]}.pdf", "Margin replies.pdf", "Manta pen test.pdf"}
        or type(result["pages"]) is not int or not 1 <= result["pages"] <= 256
    ):
        raise ValueError("The registration response does not match the PDF.")
    print(f'{result["name"]} queued for wireless delivery. Pages {result["pages"]}. SHA-256 {root}')


if __name__ == "__main__":
    try:
        main()
    except subprocess.TimeoutExpired:
        sys.exit("The command timed out. Registration remains unconfirmed.")
    except subprocess.CalledProcessError as error:
        sys.exit(f"{Path(error.cmd[0]).name} failed with exit code {error.returncode}.")
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Manta send failed. {error}")

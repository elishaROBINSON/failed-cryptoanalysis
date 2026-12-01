"""Typeset the HTML manuscript with local Chromium and qpdf 11 or later."""

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def pdf_objects(pdf, selector):
    raw = subprocess.check_output(["qpdf", "--json=2", "--json-key=qpdf", "--json-object=" + selector, pdf])
    return json.loads(raw)["qpdf"][1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, help="Directory containing paper.html")
    args = parser.parse_args()
    paper_dir = args.directory.resolve() if args.directory else Path(__file__).resolve().parents[1] / "paper"
    # Use an unconfigured binary when available. Desktop launchers may inject URLs.
    browser = os.environ.get("CHROMIUM") or shutil.which("/usr/lib/chromium/chromium")
    browser = browser or shutil.which("chromium") or shutil.which("google-chrome")
    if not browser:
        raise SystemExit("Install Chromium or set CHROMIUM to the path of its executable.")
    if not shutil.which("qpdf"):
        raise SystemExit("Install qpdf 11 or later to set the PDF's bibliographic metadata.")
    source = paper_dir / "paper.html"
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        pdf = work / "paper.pdf"
        subprocess.run(
            [
                browser, "--headless", "--disable-gpu", "--disable-background-networking",
                "--disable-component-update", "--disable-sync", "--no-first-run",
                "--proxy-server=socks5://localhost:1",
                f"--user-data-dir={work / 'profile'}", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", source.as_uri(),
            ],
            check=True,
            timeout=90,
        )
        if not pdf.is_file() or pdf.stat().st_size == 0:
            raise SystemExit("Chromium failed to produce the manuscript PDF.")
        # Chromium includes the HTML title in its PDF. Add the manuscript author as well.
        author = re.search(r'<meta name="author" content="([^"]+)">', source.read_text(encoding="utf-8"))
        if not author:
            raise SystemExit("The manuscript needs an author meta tag.")
        ref = pdf_objects(pdf, "trailer")["trailer"]["value"]["/Info"]
        metadata = pdf_objects(pdf, ",".join(ref.split()[:2]))
        info = metadata["obj:" + ref]["value"]
        info["/Author"] = "u:" + author.group(1)
        # Keep bibliographic fields only. Chromium's defaults reveal its host and version.
        for key in ("/CreationDate", "/ModDate", "/Creator", "/Producer"):
            info.pop(key, None)
        update = work / "metadata.json"
        update.write_text(json.dumps({"qpdf": [{"jsonversion": 2}, metadata]}))
        final = work / "published.pdf"
        subprocess.run(["qpdf", pdf, "--update-from-json=" + str(update), "--deterministic-id", final], check=True)
        shutil.copyfile(final, paper_dir / "paper.pdf")


if __name__ == "__main__":
    main()

"""Extract EPUB spine documents for a temporary canon audit.

This tool preserves the document and paragraph order stored in the EPUB.  It
does not infer or repair narrative order.  A successful extraction therefore
does not prove that a scraped/source EPUB is chronologically sound.
"""

from __future__ import annotations

import argparse
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath


class TextExtractor(HTMLParser):
    BLOCK_TAGS = {
        "address", "article", "aside", "blockquote", "br", "div", "footer",
        "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "li", "main",
        "nav", "p", "pre", "section", "table", "tr",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.ignored_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self.ignored_depth += 1
        elif not self.ignored_depth and tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.ignored_depth:
            self.ignored_depth -= 1
        elif not self.ignored_depth and tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.ignored_depth:
            self.parts.append(data)

    def text(self) -> str:
        value = "".join(self.parts).replace("\u3000", " ")
        value = re.sub(r"[ \t]+", " ", value)
        value = re.sub(r"\n[ \t]+", "\n", value)
        value = re.sub(r"\n{3,}", "\n\n", value)
        return value.strip()


def member_text(archive: zipfile.ZipFile, name: str) -> str:
    raw = archive.read(name)
    for encoding in ("utf-8", "utf-8-sig", "gb18030"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def ordered_documents(epub_path: Path) -> list[tuple[str, str]]:
    with zipfile.ZipFile(epub_path) as archive:
        container = ET.fromstring(member_text(archive, "META-INF/container.xml"))
        rootfile = next(node for node in container.iter() if node.tag.endswith("rootfile"))
        opf_name = rootfile.attrib["full-path"]
        opf = ET.fromstring(member_text(archive, opf_name))
        manifest = {
            node.attrib["id"]: node.attrib["href"]
            for node in opf.iter()
            if node.tag.endswith("item") and "id" in node.attrib and "href" in node.attrib
        }
        spine_ids = [
            node.attrib["idref"]
            for node in opf.iter()
            if node.tag.endswith("itemref") and "idref" in node.attrib
        ]
        base = PurePosixPath(opf_name).parent
        documents: list[tuple[str, str]] = []
        for item_id in spine_ids:
            href = manifest.get(item_id)
            if not href or not href.lower().endswith((".xhtml", ".html", ".htm")):
                continue
            member = str(base / PurePosixPath(href))
            parser = TextExtractor()
            parser.feed(member_text(archive, member))
            text = parser.text()
            if text:
                documents.append((member, text))
        return documents


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract EPUB spine text to a temporary audit directory."
    )
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--volumes", type=int, nargs="+", required=True)
    parser.add_argument(
        "--filename-template",
        default="狼與辛香料 {volume}.epub",
        help="EPUB filename template; use {volume} as the numeric placeholder.",
    )
    args = parser.parse_args()

    output_root = args.output_dir.resolve()
    if output_root == output_root.anchor or len(output_root.parts) < 3:
        raise ValueError(f"Refusing broad output path: {output_root}")
    output_root.mkdir(parents=True, exist_ok=True)

    for volume in args.volumes:
        source = args.source_dir / args.filename_template.format(volume=volume)
        if not source.is_file():
            raise FileNotFoundError(f"Missing EPUB: {source}")
        volume_dir = output_root / f"vol-{volume:02d}"
        if volume_dir.exists():
            shutil.rmtree(volume_dir)
        volume_dir.mkdir()
        documents = ordered_documents(source)
        index_lines = []
        for position, (member, text) in enumerate(documents, start=1):
            filename = f"{position:02d}.txt"
            (volume_dir / filename).write_text(text + "\n", encoding="utf-8")
            index_lines.append(f"{filename}\t{member}\t{len(text)}")
        (volume_dir / "index.tsv").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
        print(f"volume {volume}: {len(documents)} spine documents -> {volume_dir}")


if __name__ == "__main__":
    main()

from pathlib import Path
import textwrap


PAGE_WIDTH = 595
PAGE_HEIGHT = 842
LEFT_MARGIN = 50
TOP_MARGIN = 60
BOTTOM_MARGIN = 50
FONT_SIZE = 11
LEADING = 15
MAX_CHARS = 88


def escape_pdf_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def markdown_to_lines(markdown_text: str) -> list[str]:
    lines: list[str] = []
    in_code_block = False

    for raw_line in markdown_text.splitlines():
        line = raw_line.rstrip()

        if line.startswith("```"):
            in_code_block = not in_code_block
            lines.append("")
            continue

        if in_code_block:
            wrapped = textwrap.wrap(
                line if line else " ",
                width=MAX_CHARS - 4,
                replace_whitespace=False,
                drop_whitespace=False,
            )
            if not wrapped:
                lines.append("")
            else:
                for item in wrapped:
                    lines.append("    " + item)
            continue

        if not line:
            lines.append("")
            continue

        if line.startswith("#"):
            heading = line.lstrip("#").strip().upper()
            lines.append(heading)
            lines.append("")
            continue

        wrapped = textwrap.wrap(
            line,
            width=MAX_CHARS,
            replace_whitespace=False,
            drop_whitespace=False,
        )

        if not wrapped:
            lines.append("")
        else:
            lines.extend(wrapped)

    return lines


def build_pages(lines: list[str]) -> list[list[str]]:
    usable_height = PAGE_HEIGHT - TOP_MARGIN - BOTTOM_MARGIN
    lines_per_page = usable_height // LEADING
    pages: list[list[str]] = []

    for index in range(0, len(lines), lines_per_page):
        pages.append(lines[index:index + lines_per_page])

    return pages or [[""]]


def make_stream(page_lines: list[str]) -> bytes:
    y = PAGE_HEIGHT - TOP_MARGIN
    commands = ["BT", f"/F1 {FONT_SIZE} Tf", f"{LEFT_MARGIN} {y} Td"]

    first_line = True
    for line in page_lines:
        safe_line = escape_pdf_text(line)
        if first_line:
            commands.append(f"({safe_line}) Tj")
            first_line = False
        else:
            commands.append(f"0 -{LEADING} Td")
            commands.append(f"({safe_line}) Tj")

    commands.append("ET")
    content = "\n".join(commands).encode("latin-1", errors="replace")
    return content


def write_pdf(text: str, output_path: Path) -> None:
    lines = markdown_to_lines(text)
    pages = build_pages(lines)

    objects: list[bytes] = []

    def add_object(data: bytes) -> int:
        objects.append(data)
        return len(objects)

    font_id = add_object(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    page_ids: list[int] = []
    content_ids: list[int] = []
    page_object_templates: list[bytes] = []

    pages_root_id_placeholder = 0

    for page_lines in pages:
        stream = make_stream(page_lines)
        content_id = add_object(
            f"<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream"
        )
        content_ids.append(content_id)
        page_object_templates.append(
            (
                "<< /Type /Page /Parent {parent} 0 R /MediaBox [0 0 "
                f"{PAGE_WIDTH} {PAGE_HEIGHT}] /Resources << /Font << /F1 {font_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("latin-1")
        )

    pages_root_id = len(objects) + len(page_object_templates) + 1

    for template in page_object_templates:
        page_id = add_object(template.replace(b"{parent}", str(pages_root_id).encode("latin-1")))
        page_ids.append(page_id)

    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    add_object(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("latin-1"))
    catalog_id = add_object(f"<< /Type /Catalog /Pages {pages_root_id} 0 R >>".encode("latin-1"))

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]

    for object_id, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{object_id} 0 obj\n".encode("latin-1"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_start = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")

    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        (
            "trailer\n"
            f"<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            "startxref\n"
            f"{xref_start}\n"
            "%%EOF"
        ).encode("latin-1")
    )

    output_path.write_bytes(pdf)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    source_path = base_dir / "PROJECT_DOCUMENTATION.md"
    output_path = base_dir / "PROJECT_DOCUMENTATION.pdf"
    write_pdf(source_path.read_text(encoding="utf-8"), output_path)
    print(output_path)


if __name__ == "__main__":
    main()

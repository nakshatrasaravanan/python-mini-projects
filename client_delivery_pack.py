#!/usr/bin/env python3
"""
Client Delivery Pack
Create a client-facing handover package from a finished delivery folder.

Standard-library only. No network access. No third-party dependencies.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Iterable


SENSITIVE_NAME_HINTS = (
    ".env",
    ".pem",
    ".key",
    "id_rsa",
    "credentials",
    "secret",
    "password",
    "token",
)


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def classify_file(path: Path) -> str:
    extension = path.suffix.lower()
    categories = {
        ".pdf": "Document",
        ".doc": "Document",
        ".docx": "Document",
        ".txt": "Document",
        ".md": "Document",
        ".csv": "Data",
        ".xlsx": "Spreadsheet",
        ".xls": "Spreadsheet",
        ".pptx": "Presentation",
        ".ppt": "Presentation",
        ".png": "Image",
        ".jpg": "Image",
        ".jpeg": "Image",
        ".webp": "Image",
        ".svg": "Image",
        ".gif": "Image",
        ".mp4": "Video",
        ".mov": "Video",
        ".avi": "Video",
        ".zip": "Archive",
        ".html": "Web",
        ".css": "Web",
        ".js": "Code",
        ".ts": "Code",
        ".py": "Code",
    }
    return categories.get(extension, "Other")


def is_sensitive_name(path: Path) -> bool:
    lowered = path.name.lower()
    return any(hint in lowered for hint in SENSITIVE_NAME_HINTS)


def iter_delivery_files(folder: Path, output_dir: Path) -> Iterable[Path]:
    output_root = output_dir.resolve()
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        try:
            resolved = path.resolve()
        except OSError:
            continue
        if resolved == output_root or output_root in resolved.parents:
            continue
        yield path


def build_manifest(folder: Path, output_dir: Path) -> tuple[list[dict[str, str]], list[str]]:
    records: list[dict[str, str]] = []
    warnings: list[str] = []

    for index, path in enumerate(iter_delivery_files(folder, output_dir), start=1):
        relative = path.relative_to(folder).as_posix()
        try:
            size = path.stat().st_size
            digest = sha256_file(path)
        except OSError as exc:
            warnings.append(f"Could not inspect {relative}: {exc}")
            continue

        if is_sensitive_name(path):
            warnings.append(
                f"Review before delivery: filename looks sensitive or credential-related: {relative}"
            )

        records.append(
            {
                "id": f"DOC-{index:04d}",
                "path": relative,
                "category": classify_file(path),
                "size_bytes": str(size),
                "sha256": digest,
            }
        )

    return records, warnings


def write_csv(path: Path, records: list[dict[str, str]]) -> None:
    fields = ["id", "path", "category", "size_bytes", "sha256"]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def write_handover(
    path: Path,
    client: str,
    project: str,
    records: list[dict[str, str]],
    warnings: list[str],
) -> None:
    generated = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    total_bytes = sum(int(record["size_bytes"]) for record in records)

    lines = [
        f"# Client Handover — {project}",
        "",
        f"**Client:** {client}",
        f"**Generated:** {generated}",
        f"**Files in delivery:** {len(records)}",
        f"**Total size:** {total_bytes:,} bytes",
        "",
        "## Start Here",
        "",
        "1. Review delivery_manifest.csv to confirm the delivered file list.",
        "2. Use the file paths below to locate each deliverable.",
        "3. Confirm that the delivered versions are the approved final versions.",
        "4. Keep this handover record with the delivery for reference.",
        "",
        "## Deliverables",
        "",
        "| ID | File | Category | Size (bytes) | SHA-256 |",
        "|---|---|---|---:|---|",
    ]

    for record in records:
        lines.append(
            f"| {record['id']} | {record['path']} | {record['category']} | "
            f"{record['size_bytes']} | {record['sha256']} |"
        )

    lines.extend(
        [
            "",
            "## Client Verification Checklist",
            "",
            "- [ ] I can access the delivery folder.",
            "- [ ] I can open the delivered files.",
            "- [ ] The filenames match the agreed deliverables.",
            "- [ ] The versions received are the approved versions.",
            "- [ ] Any required instructions or dependencies are available.",
            "- [ ] Any outstanding item is recorded before final acceptance.",
            "",
            "## Important Notes",
            "",
            "This tool records what is present in the delivery folder. It does not prove that the client has approved the work, paid the invoice, or accepted the scope.",
            "",
        ]
    )

    if warnings:
        lines.extend(["## Review Warnings", ""])
        lines.extend(f"- {warning}" for warning in warnings)
        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


def write_client_message(path: Path, client: str, project: str, record_count: int) -> None:
    content = f"""Subject: Final delivery — {project}

Hi {client},

The final delivery for {project} is ready.

The delivery contains {record_count} file(s). Please review the delivery folder and the included delivery_manifest.csv, then confirm that you received the expected final files.

If anything is missing or cannot be opened, please reply with the specific file name so it can be checked against the delivery record.

Thank you.
"""
    path.write_text(content, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a verified client handover package from a delivery folder."
    )
    parser.add_argument("--folder", required=True, help="Folder containing final client deliverables.")
    parser.add_argument("--client", required=True, help="Client name.")
    parser.add_argument("--project", required=True, help="Project name.")
    parser.add_argument(
        "--output",
        default="client_delivery_pack",
        help="Folder where the generated handover files will be written.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    folder = Path(args.folder).expanduser().resolve()
    output_dir = Path(args.output).expanduser().resolve()

    if not folder.exists() or not folder.is_dir():
        print(f"Error: delivery folder does not exist or is not a directory: {folder}")
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)

    records, warnings = build_manifest(folder, output_dir)
    write_csv(output_dir / "delivery_manifest.csv", records)
    write_handover(
        output_dir / "handover.md",
        args.client,
        args.project,
        records,
        warnings,
    )
    write_client_message(
        output_dir / "client_message.txt",
        args.client,
        args.project,
        len(records),
    )

    print("Client Delivery Pack created successfully.")
    print(f"Source folder: {folder}")
    print(f"Output folder: {output_dir}")
    print(f"Files recorded: {len(records)}")
    print("Generated:")
    print("  - delivery_manifest.csv")
    print("  - handover.md")
    print("  - client_message.txt")

    if warnings:
        print("\nReview warnings:")
        for warning in warnings:
            print(f"  - {warning}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

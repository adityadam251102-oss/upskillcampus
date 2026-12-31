"""Safely sort files into type-based folders; preview mode is the default."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

FILE_TYPES: dict[str, set[str]] = {
    "Images": {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tiff", ".svg", ".heic"},
    "Documents": {".pdf", ".doc", ".docx", ".odt", ".txt", ".rtf", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".wmv", ".webm", ".m4v"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a", ".wma"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp", ".h", ".cs", ".json", ".xml", ".yaml", ".yml", ".sql", ".sh"},
}


def category_for(path: Path) -> str:
    extension = path.suffix.lower()
    for category, extensions in FILE_TYPES.items():
        if extension in extensions:
            return category
    return "Others"


def unique_destination(destination: Path, reserved: set[Path]) -> Path:
    """Avoid overwriting existing or already-planned files."""
    if destination not in reserved and not destination.exists():
        reserved.add(destination)
        return destination
    number = 1
    while True:
        candidate = destination.with_name(f"{destination.stem}_{number}{destination.suffix}")
        if candidate not in reserved and not candidate.exists():
            reserved.add(candidate)
            return candidate
        number += 1


def plan_moves(source: str | Path, recursive: bool = False) -> list[tuple[Path, Path]]:
    root = Path(source).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise NotADirectoryError(f"Source directory does not exist: {root}")

    category_names = set(FILE_TYPES) | {"Others"}
    candidates = root.rglob("*") if recursive else root.iterdir()
    reserved: set[Path] = set()
    moves: list[tuple[Path, Path]] = []

    for item in candidates:
        if item.is_symlink() or not item.is_file():
            continue
        relative = item.relative_to(root)
        # Do not re-process files already inside destination category folders.
        if relative.parts and relative.parts[0] in category_names:
            continue
        category = category_for(item)
        destination_folder = root / category
        destination = unique_destination(destination_folder / item.name, reserved)
        if item.resolve() != destination.resolve():
            moves.append((item, destination))
    return moves


def organize_directory(source: str | Path, recursive: bool = False, apply: bool = False) -> list[tuple[Path, Path]]:
    """Return planned moves and execute them only when apply=True."""
    moves = plan_moves(source, recursive=recursive)
    if not apply:
        return moves
    for _origin, destination in moves:
        destination.parent.mkdir(parents=True, exist_ok=True)
    for origin, destination in moves:
        shutil.move(str(origin), str(destination))
    return moves


def main() -> None:
    parser = argparse.ArgumentParser(description="Organize files into folders by file type.")
    parser.add_argument("directory", type=Path, help="Directory whose files should be organized.")
    parser.add_argument("--recursive", action="store_true", help="Include files in nested folders.")
    parser.add_argument("--apply", action="store_true", help="Actually move files (default is a dry-run preview).")
    args = parser.parse_args()
    try:
        moves = organize_directory(args.directory, recursive=args.recursive, apply=args.apply)
    except (OSError, NotADirectoryError) as exc:
        parser.error(str(exc))
    if not moves:
        print("No files need organizing.")
        return
    for origin, destination in moves:
        print(f"{origin}  ->  {destination}")
    if args.apply:
        print(f"\nDone. Moved {len(moves)} file(s).")
    else:
        print(f"\nPreview only: {len(moves)} file(s) would be moved. Re-run with --apply to make changes.")


if __name__ == "__main__":
    main()

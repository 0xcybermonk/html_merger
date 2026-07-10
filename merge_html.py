from pathlib import Path
import re
import argparse

# Supported video formats
VIDEO_EXTENSIONS = {
    ".mp4", ".webm", ".ogg", ".mov",
    ".mkv", ".avi", ".m4v", ".wmv"
}


def numeric_key(path: Path):
    """
    Sort by leading number in filename.
    Example:
        1.Intro.html
        2.Topic.html
        13.Video.mp4
    """
    m = re.match(r"(\d+)", path.stem)
    number = int(m.group(1)) if m else float("inf")
    return (number, str(path).lower())


def main():
    parser = argparse.ArgumentParser(
        description="Recursively merge HTML files into one document."
    )

    parser.add_argument(
        "directory",
        help="Directory to crawl recursively"
    )

    args = parser.parse_args()

    root = Path(args.directory).resolve()

    if not root.exists():
        raise FileNotFoundError(root)

    output_file = root / f"{root.name}.html"

    # Find every HTML and supported video recursively
    files = sorted(
        [
            f for f in root.rglob("*")
            if f.is_file()
            and (
                f.suffix.lower() == ".html"
                or f.suffix.lower() in VIDEO_EXTENSIONS
            )
            and f.resolve() != output_file.resolve()
        ],
        key=numeric_key,
    )

    embedded_videos = set()

    with output_file.open("w", encoding="utf-8") as out:

        out.write("""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Merged Course</title>

<style>
body{
    max-width:900px;
    margin:auto;
    padding:30px;
    font-family:Arial,sans-serif;
    line-height:1.6;
}

img{
    max-width:100%;
    height:auto;
}

video{
    width:100%;
    margin:20px 0;
}

table{
    border-collapse:collapse;
    width:100%;
}

table, th, td{
    border:1px solid #ccc;
    padding:8px;
}

pre{
    overflow:auto;
    background:#f5f5f5;
    padding:10px;
}

code{
    white-space:pre-wrap;
}

hr{
    margin:60px 0;
}
</style>

</head>
<body>
""")

        for file in files:

            rel_path = file.relative_to(root)

            print(f"Adding {rel_path}")

            if file.suffix.lower() == ".html":

                html = file.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )

                # Record embedded local videos
                for match in re.finditer(
                    r'src=["\']([^"\']+\.(?:mp4|webm|ogg|mov|mkv|avi|m4v|wmv))["\']',
                    html,
                    flags=re.I,
                ):
                    embedded_videos.add(
                        Path(match.group(1)).name.lower()
                    )

                body = re.search(
                    r"<body[^>]*>(.*?)</body>",
                    html,
                    flags=re.I | re.S,
                )

                out.write(f"<h1>{rel_path.stem}</h1>\n")

                if body:
                    out.write(body.group(1))
                else:
                    out.write(html)

                out.write("\n<hr>\n")

            else:

                # Skip videos already embedded inside HTML
                if file.name.lower() in embedded_videos:
                    print(f"  -> Skipping embedded video {file.name}")
                    continue

                relative_video = file.relative_to(root).as_posix()

                out.write(f"""
<h1>{rel_path.stem}</h1>

<video controls preload="metadata">
    <source src="{relative_video}">
    Your browser does not support HTML5 video.
</video>

<hr>
""")

        out.write("""
</body>
</html>
""")

    print("\nDone!")
    print(f"Output: {output_file}")

    # -------------------------
    # Delete original HTML files
    # -------------------------

    print("\nRemoving original HTML files...")

    deleted = 0

    for html in root.rglob("*.html"):

        if html.resolve() == output_file.resolve():
            continue

        try:
            html.unlink()
            print(f"Deleted {html.relative_to(root)}")
            deleted += 1
        except Exception as e:
            print(f"Failed to delete {html}: {e}")

    print(f"\nDeleted {deleted} HTML files.")

    # -------------------------
    # Remove empty directories
    # -------------------------

    print("\nRemoving empty directories...")

    removed = 0

    directories = sorted(
        [d for d in root.rglob("*") if d.is_dir()],
        key=lambda p: len(p.parts),
        reverse=True,
    )

    for directory in directories:
        try:
            directory.rmdir()
            print(f"Removed {directory.relative_to(root)}")
            removed += 1
        except OSError:
            # Directory isn't empty
            pass

    print(f"\nRemoved {removed} empty directories.")
    print("\nFinished successfully.")


if __name__ == "__main__":
    main()

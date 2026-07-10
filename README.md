
# HTML Course Merger

Merge an offline HTML course into a single HTML file.

The script recursively crawls a course directory, merges all HTML pages in numeric order, embeds standalone videos, and optionally cleans up the original HTML files.

## Features

- Recursive directory traversal
- Numeric ordering (`1.`, `2.`, `10.` ...)
- Preserves embedded videos
- Adds standalone videos
- Outputs a single merged HTML file
- Deletes original HTML files (optional)
- Removes empty directories
- Keeps videos, images, CSS, JavaScript, PDFs, and other assets

## Requirements

- Python 3.8+

## Usage

```bash
python3 merge_html.py "/path/to/course"
```

Example:

```bash
python3 merge_html.py "./04. Module 2 - Incident Response"
```

Output:

```
04. Module 2 - Incident Response/
└── 04. Module 2 - Incident Response.html
```

## Supported Video Formats

- mp4
- webm
- ogg
- mov
- mkv
- avi
- m4v
- wmv

## License

MIT

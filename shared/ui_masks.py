"""Render the requested white UI masks in a tool's own asset directory."""
import json
import struct
import zlib
from pathlib import Path


def write_insert_disc(path):
    size = 64

    def coverage(x, y):
        # One tint for the solid rim and translucent center. The plus is UIX text.
        radius = ((x - size / 2) ** 2 + (y - size / 2) ** 2) ** 0.5
        rim = min(1, max(0, radius - 28.3))
        return min(1, 31.5 - radius) * (0.10 + 0.90 * rim)

    write_white_mask(path, size, coverage)

def write_receive_icon(path):
    # White strokes on transparency, with the same 128 px canvas as the world icons.
    # The arrow and tray remain distinct at the toolbar's 24 px display size.
    strokes = [
        (64, 14, 64, 76), (37, 49, 64, 76), (91, 49, 64, 76),
        (14, 79, 14, 110), (14, 110, 114, 110), (114, 110, 114, 79),
    ]

    def distance(x, y, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        t = ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)
        t = max(0, min(1, t))
        return ((x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2) ** 0.5

    def coverage(x, y):
        return 8.5 - min(distance(x, y, *line) for line in strokes)

    write_white_mask(path, 128, coverage)

def write_rounded_mask(path, size, radius, inset=0, stroke=None):
    corner = size / 2 - inset - radius

    def coverage(x, y):
        edge_x = abs(x - size / 2) - corner
        edge_y = abs(y - size / 2) - corner
        distance = (max(edge_x, 0) ** 2 + max(edge_y, 0) ** 2) ** 0.5
        distance += min(max(edge_x, edge_y), 0) - radius
        outer = 0.5 - distance
        return outer if stroke is None else min(outer, 0.5 + distance + stroke)

    write_white_mask(path, size, coverage)

def write_white_mask(path, size, coverage):
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            alpha = round(255 * min(1, max(0, coverage(x + 0.5, y + 0.5))))
            rows.extend((255, 255, 255, alpha))

    def chunk(kind, payload):
        checksum = zlib.crc32(kind + payload)
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", checksum)

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
                     chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def write_masks(directory, keys):
    filenames = json.loads(Path(__file__).with_name("images.json").read_text(encoding="utf-8"))["masks"]
    render = {
        "round-mask": lambda path: write_rounded_mask(path, 256, radius=53, inset=11.25),
        "add-disc": write_insert_disc,
        "edit-frame": lambda path: write_rounded_mask(path, 128, radius=23, stroke=2.5),
        "receive-icon": write_receive_icon,
    }
    assets = {}
    for key in keys:
        filename = filenames[key]
        render[key](directory / filename)
        assets[key] = {"kind": "texture", "source": f"{directory.name}/{filename}"}
    return assets

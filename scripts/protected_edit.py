"""Compare a localized edit with the approved raster and a white-on-black edit mask."""
import argparse
import json

from PIL import Image, ImageChops


def read_png(path, *, mask=False):
    # Pillow converts RGB16 to RGB8 while decoding. Check IHDR before that conversion.
    with open(path, "rb") as stream:
        header = stream.read(26)
        formats = ((1, 0), (8, 0)) if mask else ((8, 2), (8, 6))  # bit depth, PNG color type
        if (header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
                or tuple(header[24:26]) not in formats):
            raise ValueError("Use RGB8 or RGBA8 PNG images and a 1-bit or 8-bit grayscale PNG mask")
        stream.seek(0)
        with Image.open(stream) as image:
            if image.n_frames != 1 or (mask and "transparency" in image.info):
                raise ValueError("Use single-frame images and an opaque mask")
            return image.copy()


def compare(original, edited, allowed):
    if original.size != edited.size or original.size != allowed.size:
        raise ValueError("Use the same native canvas for both images and the edit mask")
    if any(im.mode not in ("RGB", "RGBA") for im in (original, edited)):
        raise ValueError("Supply 8-bit RGB or RGBA images")
    if allowed.mode not in ("1", "L"):
        raise ValueError("Supply a binary mask")
    mask = allowed.convert("L")
    if {level for _, level in mask.getcolors()} != {0, 255}:
        raise ValueError("Mark editable pixels white and protected pixels black. Include both.")
    # An RGBA bounding box alone may ignore RGB changes when alpha is unchanged.
    delta = ImageChops.difference(original.convert("RGBA"), edited.convert("RGBA"))
    channels = delta.split()
    changed = channels[0]
    for channel in channels[1:]:
        changed = ImageChops.lighter(changed, channel)
    changed = changed.point(lambda n: 255 if n else 0)
    inside = ImageChops.darker(changed, mask)
    outside = ImageChops.darker(changed, ImageChops.invert(mask))
    count_in = inside.histogram()[255]
    count_out = outside.histogram()[255]
    return dict(changed_inside=count_in, changed_outside=count_out,
                outside_box=outside.getbbox(), localized=count_in > 0 and count_out == 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original")
    parser.add_argument("edited")
    parser.add_argument("mask")
    args = parser.parse_args()
    try:
        result = compare(read_png(args.original), read_png(args.edited), read_png(args.mask, mask=True))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    raise SystemExit(int(not result["localized"]))

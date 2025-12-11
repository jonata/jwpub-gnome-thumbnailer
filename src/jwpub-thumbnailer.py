#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import argparse
import json
import zipfile
from PIL import Image, ImageDraw, ImageFont


# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def wrap_text(text, font, max_width, draw):
    """Word wrap using textlength() and a fixed max width."""
    lines = []
    current = []

    for word in text.split():
        test_line = " ".join(current + [word])
        if draw.textlength(test_line, font=font) <= max_width:
            current.append(word)
        else:
            lines.append(" ".join(current))
            current = [word]

    if current:
        lines.append(" ".join(current))

    return "\n".join(lines)


def load_font(size):
    """Load default font if NotoSans isn't available."""
    try:
        return ImageFont.truetype("NotoSans-Regular.ttf", size)
    except Exception:
        return ImageFont.load_default()


def read_manifest(zf):
    """Load manifest.json and return its parsed structure."""
    try:
        with zf.open("manifest.json") as mf:
            return json.load(mf)
    except Exception:
        return {}


def select_best_thumb(images, target_size):
    """Select the thumbnail closest in width to the desired output size."""
    candidates = [i for i in images if i.get("type") == "t"]
    if not candidates:
        return None

    return min(
        candidates,
        key=lambda img: abs(img.get("width", 0) - target_size)
    )


def extract_thumbnail(zf, file_name):
    """Open the internal 'contents' zip and get the thumbnail picture."""
    try:
        with zf.open("contents") as contents_file:
            with zipfile.ZipFile(contents_file) as contents_zf:
                if file_name in contents_zf.namelist():
                    return Image.open(contents_zf.open(file_name)).convert("RGB")
                return None
    except Exception:
        return None


# ------------------------------------------------------------
# Drawing blocks
# ------------------------------------------------------------

def draw_title_fallback(overlay, size, title):
    """When no thumbnail is available, draw the title text."""
    draw = ImageDraw.Draw(overlay)
    padding = size * 0.08
    usable_width = size * 0.84
    font_size = int(size * 0.08)
    font = load_font(font_size)

    wrapped = wrap_text(title, font, usable_width, draw)
    draw.multiline_text(
        (padding, padding),
        wrapped,
        font=font,
        fill=(100, 100, 100),
        spacing=5,
        align='left'
    )


def draw_symbol_bar(overlay, size, symbol):
    """Draw semitransparent bottom bar + symbol text."""
    if not symbol:
        return

    draw = ImageDraw.Draw(overlay)

    bar_top = int(size * 0.75)
    draw.rectangle([(0, bar_top), (size, size)], fill=(0, 0, 0, 100))

    font_size = int(size * 0.08)
    font = load_font(font_size)

    text_y = (size * 0.858) - (font_size * 0.5)
    draw.text(
        (size * 0.08, text_y),
        symbol,
        fill=(255, 255, 255),
        font=font
    )


def draw_jw_logo(overlay, size):
    """Draw the JW purple square with logo text."""
    draw = ImageDraw.Draw(overlay)

    logo_x = size * 0.75
    logo_y = size * 0.75
    draw.rectangle([(logo_x, logo_y), (size, size)], fill=(100, 57, 139))

    font_size = int(size * 0.11)
    font = load_font(font_size)

    jw_text = "JW"
    left, top, right, bottom = draw.textbbox((0, 0), jw_text, font=font)

    text_w = right - left
    text_h = font_size

    text_x = logo_x + (size * 0.135) - (text_w / 2)
    text_y = (size * 0.85) - (text_h * 0.5)

    draw.text((text_x, text_y), jw_text, fill=(255, 255, 255), font=font)


def draw_playlist_icon(overlay, size):
    line_color = "white"
    scale = 4
    line_width = int(size * scale * .025)

    big_img = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(big_img)

    draw.rectangle([(0, 0), (size * scale, size * scale)], fill=(145, 145, 145, 255))

    lines = [
        (size * scale * .25, size * scale * .16, size * scale * .75,),
        (size * scale * .25, size * scale * .26, size * scale * .75,),
        (size * scale * .25, size * scale * .36, size * scale * .75,),
        (size * scale * .25, size * scale * .46, size * scale * .57,),
        (size * scale * .25, size * scale * .56, size * scale * .57,),
    ]

    for x1, y, x2 in lines:
        draw.line((size * scale * .5, y, x1, y, x2, y, size * scale * .5, y), fill=line_color, width=line_width, joint="curve")

    cx, cy = size * scale * .67, size * scale * .54  # adjust as needed

    triangle = [
        (cx, cy - (size * scale * .08)),
        (cx + (size * scale * .13), cy),
        (cx, cy + (size * scale * .08))
    ]

    draw.line([(cx, cy), triangle[0], triangle[1], triangle[2], (cx, cy)],
            fill=line_color, width=line_width, joint="curve")
    
    img = big_img.resize((size, size), Image.Resampling.LANCZOS)

    overlay.alpha_composite(img)



def apply_rounded_corners(img, radius, size):
    # --- High-quality antialiased rounded mask ---
    scale = 4  # oversampling factor
    big_size = (size * scale, size * scale)

    # Create a large mask
    big_mask = Image.new("L", big_size, 0)
    big_draw = ImageDraw.Draw(big_mask)

    big_draw.rounded_rectangle(
        [(0, 0), big_size],
        radius=radius * scale,
        fill=255
    )

    # Downscale for smooth edges
    mask = big_mask.resize((size, size), Image.Resampling.LANCZOS)

    # Apply mask
    img.putalpha(mask)
    return img


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Generate thumbnails for .jwpub publications and .jwlplaylist playlists.")
    parser.add_argument("input", type=str, help="Path to input .jwpub or .jwlplaylist file")
    parser.add_argument("output", type=str, help="Path to output PNG thumbnail")
    parser.add_argument("size", type=int, help="Thumbnail size (px)")
    args = parser.parse_args()

    extension = args.input.lower().rsplit(".")[-1]

    if not extension in ["jwpub", "jwlplaylist"]:
        sys.exit(1)

    size = args.size

    # Base blank image (RGBA)
    base = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    with zipfile.ZipFile(args.input, "r") as zf:
        manifest = read_manifest(zf)
        pub = manifest.get("publication", {})

        if extension == "jwpub":
            title = pub.get("title", "JW Publication")
            symbol = pub.get("symbol", "")
            images = pub.get("images", [])

            # Try picking best thumbnail
            thumb_info = select_best_thumb(images, size)
            loaded_thumb = None

            if thumb_info:
                loaded_thumb = extract_thumbnail(zf, thumb_info.get("fileName"))

            # Draw thumbnail or fallback
            if loaded_thumb:
                loaded_thumb.thumbnail((size, size), Image.Resampling.LANCZOS)
                base.paste(loaded_thumb.resize((size, size), Image.Resampling.LANCZOS), (0, 0))
            else:
                draw_title_fallback(overlay, size, title)

        elif extension == "jwlplaylist":
            symbol = "Playlist".upper()
            draw_playlist_icon(overlay, size)

        # Draw symbol bar + JW logo
        draw_symbol_bar(overlay, size, symbol)
        draw_jw_logo(overlay, size)

    # Composite overlay onto base
    final = Image.alpha_composite(base, overlay)

    # Apply rounded corners
    final = apply_rounded_corners(final, radius=int(size * 0.02), size=size)

    final.save(args.output)
    sys.exit(0)


if __name__ == "__main__":
    main()

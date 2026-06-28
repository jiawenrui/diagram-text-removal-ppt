#!/usr/bin/env python
import argparse
import sys
from pathlib import Path

try:
    from pptx import Presentation
except ImportError as exc:
    raise SystemExit("python-pptx is required to validate PPTX files") from exc


EXPECTED_W = 12192000
EXPECTED_H = 6858000
RATIO = 16 / 9


def near(a, b, tolerance=2):
    return abs(int(a) - int(b)) <= tolerance


def main():
    parser = argparse.ArgumentParser(description="Validate reconstructed diagram PPTX decks.")
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--expect-slides", type=int)
    parser.add_argument(
        "--bg-rect",
        nargs=4,
        type=float,
        metavar=("LEFT", "TOP", "WIDTH", "HEIGHT"),
        default=(0.0, 0.0, 1.0, 1.0),
        help="Expected first-shape image region as slide fractions. Default: full slide.",
    )
    parser.add_argument("--no-bg-check", action="store_true", help="Do not require first shape to fill an expected region.")
    parser.add_argument("--no-full-bg", action="store_true", dest="no_bg_check", help=argparse.SUPPRESS)
    args = parser.parse_args()

    if not args.pptx.exists():
        print(f"ERROR: missing PPTX: {args.pptx}", file=sys.stderr)
        return 2

    prs = Presentation(str(args.pptx))
    errors = []

    if args.expect_slides is not None and len(prs.slides) != args.expect_slides:
        errors.append(f"expected {args.expect_slides} slides, found {len(prs.slides)}")

    ratio = prs.slide_width / prs.slide_height
    if abs(ratio - RATIO) > 0.001:
        errors.append(f"deck is not 16:9: {prs.slide_width} x {prs.slide_height}")

    if not args.no_bg_check:
        left_f, top_f, width_f, height_f = args.bg_rect
        if width_f <= 0 or height_f <= 0:
            errors.append(f"invalid --bg-rect dimensions: {args.bg_rect}")
        expected_left = round(prs.slide_width * left_f)
        expected_top = round(prs.slide_height * top_f)
        expected_width = round(prs.slide_width * width_f)
        expected_height = round(prs.slide_height * height_f)
        for index, slide in enumerate(prs.slides, start=1):
            if not slide.shapes:
                errors.append(f"slide {index} has no shapes")
                continue
            bg = slide.shapes[0]
            if not (
                near(bg.left, expected_left)
                and near(bg.top, expected_top)
                and near(bg.width, expected_width)
                and near(bg.height, expected_height)
            ):
                errors.append(
                    f"slide {index} first shape does not fill expected image region: "
                    f"left={bg.left} top={bg.top} width={bg.width} height={bg.height}"
                )

    print(f"slides: {len(prs.slides)}")
    print(f"size: {prs.slide_width} x {prs.slide_height} ratio={ratio:.4f}")
    if not args.no_bg_check:
        print(f"expected bg rect fractions: {args.bg_rect}")
    for index, slide in enumerate(prs.slides, start=1):
        print(f"slide {index}: shapes={len(slide.shapes)}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

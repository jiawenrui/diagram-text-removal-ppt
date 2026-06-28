# Diagram Text Removal PPT Workflow

## Naming

Use stable names so later pages can be merged without confusion:

- `source_<page>_16x9.png`
- `source_<page>_16x9_grid.png` when a coordinate guide is needed
- `gpt_image2_<page>_clean_noformula.png`
- `gpt_image2_<page>_clean_noformula_redo.png` for corrected imagegen output
- `formula_layers_<page>/`
- `gpt_image2_<page>_retext_formula_sample.pptx`
- `gpt_image2_<page>_retext_formula_preview.png`
- `gpt_image2_<first>_<last>_combined_retext.pptx`

## Clean Background Prompt

Adapt this prompt per page:

```text
Use case: precise-object-edit
Asset type: clean PowerPoint background for a technical diagram
Primary request: Remove all Chinese and English text labels, digits, formulas, mathematical symbols, subscripts/superscripts, and ellipses from this technical diagram.
Constraints: Keep all boxes, fills/gradients, arrows, connectors, icons, line art, dashed borders, circles, and layout exactly in place. Fill erased text/formula areas with the original underlying box fill color or white background. Preserve the 16:9 canvas and keep every graphic element inside the canvas.
Avoid: white speckles, white chunks, gray patches, shadows, blur, ghosting, residual text, distorted boxes, moved arrows, cropped arrows, watermarks.
```

For pages with known problem areas, add targeted constraints such as:

```text
Pay special attention to the large gray aggregation panel, bottom formula area, right dashed objective box, and blue submodule boxes: these areas must stay smooth and must not contain random white blocks or white noise.
```

## Formula Layers

PowerPoint text boxes do not reliably match LaTeX-like formula rendering. For formulas:

1. Render each formula with matplotlib mathtext to a transparent PNG.
2. Trim transparent padding with Pillow.
3. Fit the rendered image into a source-pixel bounding box and scale it into slide coordinates.
4. If matplotlib rejects a macro, simplify it. For example, replace unsupported blackboard/caligraphic variants with plain letters when visual fidelity is acceptable.
5. Keep formulas separate from editable ordinary text labels.

Suggested pattern:

```python
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image, ImageChops

def render_formula(tex, out_path, fontsize=24):
    fig = plt.figure(figsize=(4, 1), dpi=300)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.text(0.5, 0.5, tex, ha="center", va="center", fontsize=fontsize, color="black")
    fig.savefig(out_path, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)

    image = Image.open(out_path).convert("RGBA")
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()
    if bbox:
        image.crop(bbox).save(out_path)
```

## Coordinate Scaling

Keep item positions in source pixels and map them into the selected slide image region.

Common layout regions, expressed as fractions of the slide:

- `full-slide`: `(0, 0, 1, 1)`
- `two-thirds-left`: `(0, 0, 2/3, 1)`
- `two-thirds-right`: `(1/3, 0, 2/3, 1)`
- `two-thirds-top`: `(0, 0, 1, 2/3)`
- `two-thirds-bottom`: `(0, 1/3, 1, 2/3)`
- `custom-rect`: ask for or infer `(left, top, width, height)` fractions.

When the target region has a different aspect ratio from the clean image, ask or choose deliberately:

- `contain`: preserve the image aspect ratio and add padding inside the region,
- `stretch`: fill the region exactly; acceptable only when the user wants it and diagram distortion is acceptable,
- `cover`: fill the region by cropping; avoid for technical diagrams unless explicitly requested.

For this workflow, prefer `contain` or an imagegen-produced canvas that already matches the target region. Avoid cropping arrows, connectors, or labels.

Use this transform when the clean image should fill the chosen region exactly:

```python
SLIDE_W_EMU = 12192000
SLIDE_H_EMU = 6858000
REGION = (0, 0, SLIDE_W_EMU, SLIDE_H_EMU)

def x_px(v, img_w):
    left, top, width, height = REGION
    return Emu(round(left + v * width / img_w))

def y_px(v, img_h):
    left, top, width, height = REGION
    return Emu(round(top + v * height / img_h))
```

For the clean diagram image:

```python
left, top, width, height = REGION
slide.shapes.add_picture(str(bg_path), Emu(left), Emu(top), width=Emu(width), height=Emu(height))
```

## Visual QA Checklist

Before finalizing:

- clean background has no original labels/formulas left,
- no white speckles, random white boxes, gray repair patches, blur, or ghosting,
- arrows and connectors are not cropped or moved,
- reconstructed labels match the original wording closely,
- formulas are LaTeX-like and placed over the same regions,
- every slide is 16:9,
- every clean diagram image fills the requested full-slide or partial region,
- pages are merged into a single deck in the requested order.

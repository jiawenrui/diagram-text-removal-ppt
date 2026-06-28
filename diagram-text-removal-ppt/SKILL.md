---
name: diagram-text-removal-ppt
description: Remove Chinese/English labels, formulas, and readable text from technical diagram images with imagegen/image2, rebuild clean 16:9 PowerPoint slides, place each processed image either full-slide or in a specified slide region such as two-thirds width, re-add labels and LaTeX-like formulas in the correct positions, merge pages into one deck, and validate the result. Use when Codex is asked to process numbered diagram photos/screenshots into PPT pages, especially AI/ML/system diagrams with boxes, arrows, icons, connectors, formulas, or Chinese labels.
---

# Diagram Text Removal PPT

## Core Workflow

Use this skill to turn diagram images into editable 16:9 PPT slides with clean image backgrounds and reconstructed labels/formulas.

1. Confirm the requested page range and output deck behavior. Default to one merged PPT with one slide per source image; also keep per-page previews when useful.
2. Work one page at a time when image quality is sensitive, the user is reviewing each page, or previous imagegen outputs showed artifacts.
3. Preserve source images. If a source is not 16:9, create a 16:9 working source first, keeping all original content visible with padding or a carefully constrained imagegen edit. Do not crop diagram content unless explicitly requested.
4. Use the `imagegen` skill for clean background generation. For local images, inspect the target with `view_image` before imagegen so the edit target is visible in context.
5. Remove all readable text from the clean background, including Chinese, English, digits, formulas, math symbols, subscripts/superscripts, and ellipses that will be re-added later.
6. Preserve non-text graphics: boxes, fills/gradients, arrows, connectors, icons, line art, dashed borders, circles, and layout.
7. Inspect the clean image before making PPT. Redo imagegen if there are white speckles, white chunks, gray patches, shadows, blur, ghosting, residual text, cropped arrows, or shifted elements.
8. Rebuild PPT with `python-pptx`: set the deck to 16:9, choose a slide image region, insert the clean PNG into that region, then overlay reconstructed labels using the same region transform.
9. Render formulas as transparent PNG layers, not ordinary PPT text boxes, when the formula needs LaTeX-like appearance. Use text boxes for ordinary labels so they remain editable.
10. Merge all finished pages into one deck and run validation.

Read `references/workflow.md` for prompt snippets, naming conventions, formula-layer guidance, and common fixes.

## Imagegen Isolation

If the user asks for a subagent, or imagegen starts mixing details from earlier pages, spawn a fresh subagent with `fork_context=false`. Pass only:

- the single local image for the current page,
- the exact clean-output path,
- the clean-background prompt and artifact checks.

Wait for the subagent result, inspect the image yourself, and close the subagent when done.

## PPT Construction Rules

- Use standard widescreen dimensions: `12192000 x 6858000` EMU.
- Store coordinates in source-image pixels and scale to the chosen slide image region.
- Default layout is `full-slide`: image region `(0, 0, slide_width, slide_height)`.
- Support partial layouts when requested, for example `two-thirds-left`, `two-thirds-right`, `two-thirds-top`, `two-thirds-bottom`, or a custom rectangle.
- Make the clean diagram image the first shape on each slide and make it exactly fill the chosen image region.
- Use zero text-frame margins for tight label placement.
- Use `Microsoft YaHei` for Chinese labels unless the deck clearly uses another font.
- Keep formula PNGs transparent, trimmed, and aspect-ratio preserving.
- Produce a preview PNG for each page when the user is approving quality visually.

## Validation

Use `scripts/validate_pptx.py` after generating or updating a deck:

```bash
python path/to/diagram-text-removal-ppt/scripts/validate_pptx.py output.pptx --expect-slides 5
python path/to/diagram-text-removal-ppt/scripts/validate_pptx.py output.pptx --expect-slides 5 --bg-rect 0 0 0.6666667 1
```

The validator checks slide count, 16:9 dimensions, and whether the first shape on every slide fills the expected full-slide or partial image region.

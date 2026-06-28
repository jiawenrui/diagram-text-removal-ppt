# diagram-text-removal-ppt

Codex skill for rebuilding technical diagram images as clean PowerPoint slides.

It captures a workflow for:

- removing Chinese/English labels, digits, formulas, and readable text from technical diagrams with imagegen/image2,
- preserving boxes, fills, gradients, arrows, connectors, icons, dashed borders, and layout,
- rebuilding 16:9 PowerPoint slides,
- placing the cleaned diagram full-slide or inside a requested slide region such as the left two-thirds,
- re-adding ordinary labels as editable PPT text boxes,
- re-adding LaTeX-like formulas as transparent PNG layers,
- merging pages into one deck,
- validating slide count, aspect ratio, and clean-image placement.

## Install

Copy the skill folder into your Codex skills directory:

```powershell
Copy-Item -Recurse .\diagram-text-removal-ppt $env:USERPROFILE\.codex\skills\
```

Restart Codex or start a new thread if the skill is not discovered immediately.

## Usage

Invoke the skill in Codex:

```text
Use $diagram-text-removal-ppt to process images 20-24, remove diagram text, rebuild a merged 16:9 PPT, and re-add labels/formulas.
```

For partial-slide layouts:

```text
Use $diagram-text-removal-ppt to process images 20-24. Put each cleaned diagram in the left two-thirds of each PPT slide and leave the right third for notes.
```

## Validate A Deck

```powershell
python .\diagram-text-removal-ppt\scripts\validate_pptx.py output.pptx --expect-slides 5
python .\diagram-text-removal-ppt\scripts\validate_pptx.py output.pptx --expect-slides 5 --bg-rect 0 0 0.6666667 1
```

## Contents

- `diagram-text-removal-ppt/SKILL.md` - skill entrypoint.
- `diagram-text-removal-ppt/references/workflow.md` - detailed workflow, prompt snippets, naming, formula rendering, and QA checklist.
- `diagram-text-removal-ppt/scripts/validate_pptx.py` - PPTX structural validator.

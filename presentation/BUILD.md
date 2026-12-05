# Presentation source and rebuild notes

Final_Presentation.pptx is the editable defense deck: native text, model tables, two editable charts with embedded data/source notes, and notes on every slide. It now holds **13 slides**; the complementary air-quality slide was inserted as slide 7. Final_Presentation.pdf is a static visual companion; use PPTX for text editing/search and chart changes. The infographic is 2560 x 1440 (16:9). Demo_Script.md gives speaker cues.

The primary builder is scripts/build_presentation.mjs and uses the Codex bundled artifact-tool. It needs STUDIO_RUNTIME_MODULES, STUDIO_PRESENTATION_SKILL, STUDIO_RUNTIME_PYTHON and RUNTIME_NODE_MODULES pointing to the installed bundled runtime/skill paths. It renders candidate slides under .delivery-build, styles embedded chart workbooks, then runs the packaged finalizer (package integrity, layout/fonts, notes, native table/chart and reimport checks). It intentionally refuses to overwrite an existing finalized PowerPoint: archive the existing output outside the destination before an explicit rebuild. The source and completed editable file are both supplied.

## Air-quality additions (current delivered files)

PowerPoint COM and LibreOffice are unavailable in this environment, so the air-quality updates were applied with reviewable python-pptx/Pillow scripts that are safe to re-run:

- `scripts/add_air_quality_slide.py` inserts the air-quality slide into Final_Presentation.pptx (idempotent).
- `scripts/rebuild_presentation_pdf.py` splices a rendered air-quality page after page 6 of Final_Presentation.pdf (idempotent).
- `scripts/update_infographic_air_quality.py` updates the infographic PPTX text and re-renders its PNG/PDF.
- `scripts/build_defense_script_html.py` regenerates Defense_Script_AR.html from its markdown source.
- `scripts/update_appendix_air_quality.py` expands Technical_Appendix.pptx to 9 slides (cover + 8 code slides) by adding two air-quality code slides, widening the cover index to eight cards, refreshing the QA code image to "19 passed" and rebuilding Technical_Appendix.pdf (idempotent).
- `scripts/build_presentation.mjs` was also extended, so a future bundled-runtime rebuild produces the same 13-slide deck and air-quality infographic card.

When a machine with the bundled runtime or PowerPoint is available, prefer rebuilding from `scripts/build_presentation.mjs` and exporting the PDFs, then verify the rendered slides.

Run `scripts/build_slide_pdf.py` using the document build environment after slide rendering to update static PDF companions. Document builders need reportlab, Pillow, pypdf and Poppler; these are included in the Codex workspace runtime. App runtime dependencies are in root requirements.txt. Public web hosting is not needed for editing or presenting the delivered deck.

## Defense additions

- `Technical_Appendix.pptx` (+ `.pdf`): 9 slides (cover + 8 code slides). Each code slide pairs a syntax-highlighted image (key lines highlighted) with a short "what & why" panel. Cards 07-08 cover the air-quality module (`air_quality.py`) and its training script, and the data-cleaning card cites the `roads_dataset/` source. Present slides 1-13; open the appendix only if the panel asks for code.
- `Defense_Script_AR.md` (+ `.html`, `.pdf`): Arabic speaking plan with per-slide timing for the six members, a 60-second plain-language pitch and expected questions with short answers (including the air-quality questions).
- `Project_Infographic.pptx`: the editable one-slide 16:9 source with Problem -> Solution, the four roadmap cards, Tech Stack badges and AI components. Its model and evidence cards now mention the air-quality regressor and the updated test count.
- `Final_Presentation.pptx` / `Final_Presentation.pdf`: now 13 slides, including the complementary air-quality slide.

Rebuild the static companions on a machine with Python plus python-pptx, Pygments, Pillow and pypdf (PowerPoint or LibreOffice is only needed for a native PPTX to PDF/PNG export):

```powershell
python scripts/update_appendix_air_quality.py      # Technical_Appendix.pptx + .pdf
python scripts/update_infographic_air_quality.py   # Project_Infographic.pptx + .png/.pdf
python scripts/build_defense_script_html.py        # Defense_Script_AR.html
```

`scripts/build_presentation.mjs` remains the full deck builder and still needs the bundled runtime described above.

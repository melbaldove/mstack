---
name: writing-for-manta
description: Use for any document intended for reading on a Supernote Manta. Create or revise editable HTML and a full-page PDF.
---

# Writing for Manta

Let the reader finish a page at fit-to-page size, put a pen beside the part that matters and pick up the argument after a break.

Use [writing-for-understanding](../writing-for-understanding/SKILL.md) for the document. Add [writing-for-judgment](../writing-for-judgment/SKILL.md) when the reader faces a decision. Use [writing-for-aesthetics](../writing-for-aesthetics/SKILL.md) to compose the pages. Run the shared comprehension and decision review on the chosen document after printing. The Manta is a reading destination. Formatting a report for it does not start a conversation, request approval or authorize an upload.

## Compose for a page at a time

Start with the reader's task. For a plan, show the behavior a reader will question. For example, put the disputed sentence, a handwritten correction and the resulting wording together. A research finding may need only a quotation, its source and the limit of what it shows. Let an essay read continuously. Never turn every page into the same form.

- Break at a change of thought. Name the subject at a likely return point. Keep a claim with its evidence and a figure with its labels. When a comparison crosses a page turn, bring forward the one fact the reader needs to compare.
- Even for a single diagram, render two different layouts of the first diagram on the full grayscale page. Keep the words and page size fixed. Have a separate Gemini 4 Neon reviewer [compare the proofs](../writing-for-aesthetics/SKILL.md#compare-and-refine) for visual hierarchy and legibility. Give the comprehension reader only the chosen version.
- Let pictures carry spatial relationships and changes of state. Show the actual words and controls the reader must judge. Crop to the relevant detail and label illustrative mockups. Use a short caption for what the picture cannot establish. Cut duplicate narration.
- Design illustrations in black, white and neutral grays from the first sketch. Use near-black text and distinct strokes on white. Make distinctions survive in monochrome with shape, wording or line style. Keep explanations on the page even when a link, motion study or live prototype is available.
- Leave open space beside likely questions and between things someone might circle separately. A uniform strip of blank paper cannot rescue a crowded figure. Recompose, split or move detail before shrinking type.
- On revisions, preserve the earlier file and keep unaffected page anchors stable where practical. Carry consequences through the whole document. Keep change indicators and review controls out of the clean PDF. Preserve existing review bindings separately when revising a live review.

## Build the reading copy

Copy [assets/page.html](assets/page.html) into the working folder under a descriptive name. Keep it editable and self-contained. Embed fonts or images when needed and use real text. Give the document a title. Repeat the section with a unique ID per page, a header, an article and a footer. The first article h1 becomes the PDF bookmark. On a page without an h1, set `data-bookmark="Section name, continued"` on its section instead. Check the visible page numbers. Adapt the layout within the template’s fixed margins.

The template prints a 768 × 1024 CSS pixel page. The renderer maps each CSS pixel to 0.6 PDF points. The finished page measures 460.8 × 614.4 points, or 1920 × 2560 pixels at 300 ppi. Keep the page geometry and print margins. A fit-to-window preview on a laptop can show proportion but cannot prove physical legibility.

These are final PDF sizes. Use the template’s CSS pixels to get them. Body text starts at 11.5 pt Charter (19.17 px) with 1.42 line spacing and around 60–65 characters per full line. The 128 px right margin gives about 27 mm for ink. Titles start at 22 pt (36.67 px), leads and subheads at 13 pt (21.67 px). Reserve 8.5 pt (14.17 px) for incidental navigation. Check the font that actually printed. Change the spacing or page breaks when a substitute wraps differently.

## Print and inspect

Print the self-contained HTML you made from [the Manta template](assets/page.html). The browser runs embedded scripts, so inspect any imported code first. Reprint under the same name while fitting an unpublished draft. Once shared, copy the HTML to a new filename before revising. Printing replaces the PDF with the same basename. Keep each edition’s original PDF and its handwritten annotations together. Use installed Chrome or Chromium. Set `CHROME_PATH` for another executable. In the installed mstack plugin, change to `skills/writing-for-manta/`, which contains this SKILL.md and [the printer](scripts/print_manta.py). If uv is missing on a Nix host, prefix the command with `nix shell nixpkgs#uv -c`.

```sh
uv run --no-project --with playwright --with pymupdf python scripts/print_manta.py /absolute/path/report.html
```

The command writes a sibling PDF and numbered PNGs in a folder named after the file with a `-proof` suffix. It checks page fit, page count, selectable text and raster dimensions. Fix errors in the HTML and print again.

Inspect every grayscale proof as a whole page. Check crowded labels, faint strokes, broken glyphs, clipped content, accidental wraps and room for a pen. Try finding a specific passage using the page headings. Check the PDF outline and any links. A passing geometry check cannot establish that the page is easy to read.

Run the shared [fresh reader tests](../writing-for-understanding/SKILL.md) with Gemini 4 Neon. Give one reader the numbered PNG proofs in order. For a multi-page document, give a separate reader only an isolated copy of a likely return page. Keep the authoring conversation out of both tests. Ask readers to explain what the page lets them do or conclude and point to the evidence. For decisions, ask what the reader can decide, what agreement authorizes and what evidence could change the choice. Each reader should be able to continue without guessing a missing premise. Fix material misunderstandings and retest as described in the linked skill. Deliver as a draft if a reader is unavailable or a material gap persists after two rounds.

Deliver the PDF for reading and retain the matching HTML for edits. Link both unless the user requested another handoff. For a review on the tablet, use [review-on-manta](../review-on-manta/SKILL.md) to queue wireless delivery. Use its simulator only on request. Distinguish a proof checked on a computer from a page tested on the physical Manta.

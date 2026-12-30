---
name: writing-for-manta
description: Use for any document intended for reading on a Supernote Manta. Create or revise editable HTML and a full-page PDF.
---

# Writing for the Supernote Manta

Let the reader finish a page at fit-to-page size, put a pen beside the part that matters and pick up the argument after a break.

Apply [writing-for-understanding](../writing-for-understanding/SKILL.md) and [unslop](../unslop/SKILL.md) even when adapting existing material. Apply [technical-writing](../technical-writing/SKILL.md) to technical prose and [writing-for-judgment](../writing-for-judgment/SKILL.md) when the reader faces a decision. Use [writing-for-aesthetics](../writing-for-aesthetics/SKILL.md) to compose the pages. Formatting a report for the Manta does not start a conversation, request approval or authorize an upload.

## Make the reasoning clear across page turns

Before laying out pages, work out what the reader needs to understand to question the proposal or use the information. When adapting slides, recover the reasoning from the source and speaker notes. Preserve the facts, uncertainty and reader's task. Choose the order and page breaks anew. If the user requires exact wording, slide order or a page limit, respect that constraint and flag any reading problem it leaves.

Check missing facts against the available sources. Never invent a connection to make the prose flow. If the cause is unknown, describe what happened and say what remains unknown where it affects the conclusion. If the reader cannot judge the proposal without that fact, flag the gap when handing over the draft.

Read the argument straight through. At each new example, comparison or page, ask what the reader knows so far and why this comes next. Put the missing connection where the reader first needs it. Make the main heading identify what the reader needs to find or judge. For example, “Count the refund window from delivery” names the proposed rule. “Right policy, wrong date” leaves the reader to reconstruct it. If a paragraph continues naturally, let it run across the page turn without a fresh introduction.

Suppose a page shows how to trace a refund rule to a policy. The next slide says "Right policy, wrong date." Give the reader the reason to keep checking.

> The draft cites the right refund policy. That policy gives buyers 30 days after delivery to request a refund. The draft counts those days from checkout, so buyers lose the days their order spends in transit.

Now the reviewer can ask which delivery counts when an order arrives in two shipments.

- Introduce a case by saying who encountered what problem and what it illustrates. When you switch from an observed incident to a test, say so before showing the result. Explain what changed, why and what the comparison establishes.
- Name the source of a rule and show how it applies to the case. When a reader needs to check a claim, pair the plain description with the exact identifier from the source, including in tables.
- Cut repetition. Keep the sentence that explains why the next fact matters. If space runs short, add a page unless the user set a limit.

## Compose for a page at a time

Start with the reader's task. For a plan, show the behavior a reader will question. For example, put the disputed sentence, a handwritten correction and the resulting wording together. A research finding may need only a quotation, its source and the limit of what it shows. Let an essay read continuously. Never turn every page into the same form.

- Break at a change of thought. Name the subject at a likely return point. Keep a claim with its evidence and a figure with its labels. When a comparison crosses a page turn, bring forward the one fact the reader needs to compare.
- Even for a single diagram, render two different layouts of the first diagram on the full grayscale page. Keep the words and page size fixed. Have a separate Gemini 4 Neon reviewer [compare the proofs](../writing-for-aesthetics/SKILL.md#compare-and-refine) for visual hierarchy and legibility. Give the comprehension reader only the chosen version.
- Let pictures carry spatial relationships and changes of state. Show the actual words and controls the reader must judge. Crop to the relevant detail and label illustrative mockups. Use a short caption for what the picture cannot establish. Cut duplicate narration.
- Design illustrations in black, white and neutral grays from the first sketch. Use near-black text and distinct strokes on white. Make distinctions survive in monochrome with shape, wording or line style. Keep explanations on the page even when a link, motion study or live prototype is available.
- Leave open space beside likely questions and between things someone might circle separately. Recompose a crowded figure, split it or move detail to another page.
- On revisions, preserve the earlier file. Carry consequences through the whole document. Keep change indicators and review controls out of the clean PDF. For a live review, follow [review-on-manta](../review-on-manta/SKILL.md#respond-to-tablet-feedback) to keep the revision in the original conversation.

## Build the HTML and PDF navigation

Copy [assets/page.html](assets/page.html) into the working folder under a descriptive name. Keep it editable and self-contained. Embed fonts or images when needed and use real text. Give the document a title. Give each `section.page` a unique ID, a header, an article and a footer. Keep the template's fixed margins.

Keep each linked topic's ID with its heading or content block when it moves. If a topic used the page ID and now shares a page, move that ID to the topic and give the page a distinct ID. For example, links to `#refunds` should still reach the refund rule when it moves to page 3 beside returns.

The printer creates one PDF bookmark per page. It uses the page's `data-bookmark` if present, otherwise the first `h1` in the article. After reflow, update visible page numbers and bookmark titles to match the new pages. Use `data-bookmark="Returns and refunds"` for a shared page or a descriptive continuation title for a page without an `h1`. Reprint and check that each link and bookmark opens the intended page.

The template prints a 768 × 1024 CSS pixel page. The renderer maps each CSS pixel to 0.6 PDF points. The finished page measures 460.8 × 614.4 points, or 1920 × 2560 pixels at 300 ppi. Keep the page geometry and print margins. A fit-to-window preview on a laptop can show proportion but cannot prove physical legibility.

Keep body text at **11.5 pt or larger in the final PDF**, even under a hard page limit. Start with Charter at 19.17 CSS pixels, 1.42 line spacing and around 60–65 characters per full line. Cut optional detail first. If essential reasoning still exceeds a hard limit, hold delivery. Tell the user what would be lost and ask whether to allow another page or narrow the scope. Without a hard limit, add the page.

The 128 px right margin gives about 27 mm for ink. Titles start at 22 pt (36.67 px), leads and subheads at 13 pt (21.67 px). Reserve 8.5 pt (14.17 px) for incidental navigation. Verify the printed body font and size in the PDF. Change the spacing or page breaks when a substitute wraps differently.

## Export the PDF and inspect the grayscale pages

Print the self-contained HTML you made from [the Manta template](assets/page.html). The browser runs embedded scripts, so inspect any imported code first. Reprint under the same name while fitting an unpublished draft. Once shared, copy the HTML to a new filename before revising. Printing replaces the PDF with the same basename. Keep each edition’s original PDF and its handwritten annotations together. Use installed Chrome or Chromium. Set `CHROME_PATH` for another executable. In the installed mstack plugin, change to `skills/writing-for-manta/`, which contains this SKILL.md and [the printer](scripts/print_manta.py). If uv is missing on a Nix host, prefix the command with `nix shell nixpkgs#uv -c`.

```sh
uv run --no-project --with playwright --with pymupdf python scripts/print_manta.py /absolute/path/report.html
```

The command writes a sibling PDF and numbered PNGs in a folder named after the file with a `-proof` suffix. It checks page fit, page count, selectable text and raster dimensions. Fix errors in the HTML and print again.

Inspect every grayscale proof as a whole page. Check crowded labels, faint strokes, broken glyphs, clipped content, accidental wraps and room for a pen. Check that each bookmark opens the right page and each link reaches its target. Search for each identifier the reader needs verbatim. Fix any break that prevents a match.

## Apply the shared reader tests to the exported PDF

Use the tests in writing-for-understanding once per document. The instructions below adapt them to the PDF.

Start with the [blind outline test](../writing-for-understanding/SKILL.md#test-the-outline-before-showing-the-text). For a multipage PDF, give a fresh Gemini 4 Neon reader only the numbered bookmarks printed by the script. Test the labels as the reader sees them in the PDF outline. If the visible headings differ materially, test them separately. Never supply one set to explain the other.

Compare each prediction with the main point of that page. Check where the opening directs the reader, what draws the eye first and which decision or fact the page actually supports. Fix disagreements in the wording, grouping or visual emphasis. Reprint and check the affected views again.

Run the [full and interrupted reads](../writing-for-understanding/SKILL.md#give-every-document-a-fresh-reader) independently. Keep the conversation, slides and other readers' findings out of every check. Include judgment questions in the full read when a decision is at stake.

Give the full reader the numbered PNGs. Get their first reading before naming any case you want them to apply. Adapt this prompt to the reader's task.

> Open one page at a time in order. Before moving on, note where you needed an explanation, guessed a meaning or had to look back. At each change of example or page, what connects it to the previous point? Show where the document gives you that connection. Keep the original question even if a later page answers it. What would you challenge or check next, and why? If you need to look something up, what would you search for?

For a multi-page document, run the [interrupted reading test](../writing-for-understanding/SKILL.md#test-interrupted-reading). Give a separate fresh reader only a likely return page, especially one that changes examples. They should be able to tell which case applies and what follows without guessing. The full read tests whether the argument got them there.

Check each question against the evidence visible at that point. If the reader had to supply a necessary premise, guess the source or wait for a later explanation to interpret a result, fix the first gap even if the final summary is correct. Leave genuine questions about assumptions, trade-offs and missing evidence for the reviewer.

Recheck affected passages and page turns with fresh readers. If a reader is unavailable or a material gap persists after two fix rounds, identify the document as a draft in the handoff and explain the limitation.

Deliver the PDF for reading and retain the matching HTML for edits. Link both unless the user requested another handoff. For a review on the tablet, use [review-on-manta](../review-on-manta/SKILL.md) to queue wireless delivery. Use its simulator only on request. Distinguish a proof checked on a computer from a page tested on the physical Manta.

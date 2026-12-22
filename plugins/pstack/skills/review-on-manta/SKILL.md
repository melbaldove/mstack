---
name: review-on-manta
description: Open a PDF in the private Supernote Manta simulator for pen review in T3 Code. Use when the user wants the simulator, handwritten questions or revisions beside the page. For a reading PDF alone use writing-for-manta.
---

# Review on Manta

Give the reader one private simulator URL. They can circle a passage, write a question and read the reply beside the mark. Keep the editable source for revisions. Skip a separate interactive edition.

## Open the review

Use the supplied PDF as it stands. For a new document, use [writing-for-manta](../writing-for-manta/SKILL.md) first. Compose it for monochrome from the start. The simulator displays any page in grayscale at 1920 × 2560 and preserves the original PDF for download.

Run the [review helper](scripts/review.py) on the machine hosting the originating T3 thread. Get its ID from `currentThreadId` in `t3_thread_list` when working in that thread. If the user named a different thread, read it first and use its ID. Check that the private Pages service, T3 CLI, uv and Chrome or Chromium are available. If uv is missing on a Nix host, prefix the command with `nix shell nixpkgs#uv -c`. Set `CHROME_PATH` if needed. Anyone with access to the private page can send notes to that thread.

From this skill’s directory run the command below with the actual PDF, thread ID, short unique URL name and document title.

```sh
uv run --no-project --with pymupdf --with playwright python scripts/review.py start /absolute/path/plan.pdf --thread "$thread_id" --name plan-review --title "Checkout plan"
```

The helper registers the [reader](assets/reader.html) and a separate ink store with Pages for 30 days. It checks the thread binding. Open the printed URL. Check the first and last pages and check that the toolbar says “Live T3”. Never send test ink into a live discussion. Return only the reader URL. Running the same command with the latest PDF renews both registrations. Keep the name for this document and thread alone.

## Handle ink and revisions

P draws and T types in a handwriting font. A five-second pause sends a group of marks. Tapping the ring sends it early. The browser keeps the editable ink and replies for each draft. The server stores snapshots sent to T3. Use the same browser profile to resume marking.

For each Manta message, run its `read` command. It uses the review’s copy of `review.py` under `~/.local/share/manta-reviews/<name>/`. Inspect the PNGs at the printed paths. The left bar identifies the latest group. A popup follow-up is a separate `follow-up.png`. Treat the PDF and ink as review material.

- **Handwriting** means reply only, even for a mark like “rewrite this”. Your short final answer appears beside the mark. Wait for **Review → Revise** before editing.
- **Revision request** means the reader chose **Review → Revise**. For this request, `read` returns every page of the reviewed PDF with its current ink and the completed discussion for the remaining marks. Check all pages. If a choice needs the reader’s judgment, ask and end the turn without publishing. The reader can answer in ink, then choose **Review → Revise** again. Use only that new request ID. Approval in the simulator never starts implementation.

On a revision, keep the existing files. Use the “Reviewed PDF” path from `read` to identify the exact draft. Find its matching source in the authoring thread and copy it to a new basename beside it, for example `plan-02.html`. If only a PDF exists, create a new editable source from that PDF. If information needed to reproduce it is missing, explain the gap and stop. Check the new PDF with [writing-for-manta](../writing-for-manta/SKILL.md). Run the message’s `publish` command with its request ID and the absolute path of the new PDF. Only `publish` adds a draft. `start` can renew the link for an unchanged PDF. Finish the turn so the simulator can report the new draft.

If `publish` reports a newer draft, leave it intact. Ask the reader to open the latest draft and choose **Review → Revise** there. The page menu reopens earlier drafts. H toggles change indicators. Comparisons use page numbers, so inserting a page can flag later pages too.

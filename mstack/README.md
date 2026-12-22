# mstack

mstack is Melbourne Baldove's build of [pstack-claude](https://github.com/michael-denyer/pstack-claude). Each build takes upstream's tree, applies two changes, and keeps upstream's generator and tests passing.

1. `rename.mjs` renames the plugin and marketplace to `mstack`, `poteto-mode` to `melbs-mode`, `poteto-agent` to `melbs-agent`, `poteto-help` to `melbs-help`, and `setup-pstack` to `setup-mstack`. Internal paths, such as `plugins/pstack`, the `pstack-models` sheet, and `PSTACK_*` variables, keep their names.
2. `patches/mstack.patch` carries every content change:
   - Replies follow the user's Communication rules, and code follows the user's Code rules, including no code comments.
   - The `unslop` skill opens with the standard of Paul Graham's essay "Write Simply" and adds rules 34 to 36 from it. Its description says when to load it, and it counts the text in an HTML page, a deck, or a mockup as writing.
   - `writing-for-understanding` tests a document with a fresh Gemini 4 Neon reader. Add `writing-for-judgment` for decisions, `writing-for-aesthetics` for visual design and `writing-for-manta` for editable HTML and a PDF sized for the Supernote Manta.
   - `review-on-manta` opens a PDF in the private simulator and routes handwriting, replies and revisions through its T3 conversation.
   - The `shape`, `breadboard`, and `build` skills add a Shape Up workflow: shape a raw idea into a pitch with a fixed appetite, then build it within that time. A pitch also states what done means and what must never happen.
   - The `skeleton` skill lays out a design, or an existing part of a system, as one page: the intent, then each concept's types, state machine, invariants, and constraints, then the boundaries, so the user can decide a design without reading the code. `architect` shows its synthesized design as that page and stops at each decision the intent leaves open.
   - `principle-earn-each-test` lets an agent commit a test only when it protects a behavior nothing else protects and the agent saw it fail, and `test-audit` prunes an existing suite to that bar.
   - `principle-review-for-real-risk` limits a review to proven failures the change introduces, and stops the review-and-fix loop when a round finds no new real risk.
   - Under a pitch's appetite, the Autonomous run playbook stops when time runs out, `figure-it-out` compares its estimate to the appetite, and `principle-foundational-thinking` sets up only what the first working slice needs.
   - Targeted engineering refinements across existing skills and playbooks: phase-boundary context transitions (`principle-guard-the-context-window`), 4-tier dependency/port classification and deletion test (`principle-boundary-discipline`, `principle-minimize-reader-load`), vertical-slice feature TDD and operation-named test ports (`tdd`, `principle-test-behavior-not-implementation`), visual PR summaries with door/blast-radius risk (`make-pr-easy-to-review`), expand–contract wide refactors and DAG-frontier execution (`principle-sequence-verifiable-units`, `multi-phase-plan`), spec-vs-diff verification and pre-flight diff checks (`interrogate`, `thermos`), concept-level redundancy and verification boundaries (`shape`), git-churn hot-spot mapping (`skeleton`), environment/tool-economy audits (`reflect`, `correct`), commit-anchored history (`show-me-your-work`), and in-app `?variant=` prototyping (`prototype`, `refactoring`, `pause-safely`, `arena`, `bro`, `authoring-a-skill`).

`UPSTREAM` records the pstack-claude commit of the current build. `stamp-version.mjs` appends a four-digit fork build number to upstream's patch number, so 0.9.102 becomes a version such as 0.9.1020004. The build number counts the commits that changed the rename script or the patches, plus one while such a change is uncommitted, so the version only grows. Claude Code and Codex install a plugin update only when its version string changes, so every change to the fork reaches installed copies.

`save-patch.sh` reruns the sync at the same upstream commit, which restamps the version and proves the patch rebuilds the tree.

## Sync

The `mstack sync` workflow rebuilds from upstream every day, runs the generator check and the tests, and pushes the result to the `mstack-sync` branch. It opens a pull request for review, because the plugin's startup hooks run shell commands in every session. If Actions can't open pull requests in this repository, it opens an issue with a compare link instead. When a step fails, it opens an issue.

To sync by hand:

```shell
git remote add upstream https://github.com/michael-denyer/pstack-claude.git
mstack/sync.sh
bun tools/generate.mjs --check && bun test tests/
git commit -m "Sync to pstack-claude $(cut -c1-7 mstack/UPSTREAM)"
```

`sync.sh` first rebuilds the tree at the recorded `UPSTREAM` commit, so `git apply --3way` has the patch's base files and merges any change that does not overlap the patch. It drops upstream's workflows and every upstream test that reads them.

When upstream edits the same lines as `mstack.patch`, `sync.sh` stops with conflict markers. Resolve them, then save the patch, which rebuilds the tree from it:

```shell
mstack/save-patch.sh
```

To change the patch, edit the files after a sync, then run `mstack/save-patch.sh`.

## Install

```shell
claude plugin marketplace add melbaldove/mstack
claude plugin install mstack@mstack
codex plugin marketplace add melbaldove/mstack
codex plugin add mstack@mstack
```

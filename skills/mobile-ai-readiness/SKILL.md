---
name: mobile-ai-readiness
description: Scores how ready a native iOS, native Android or Kotlin Multiplatform codebase is for AI coding agents (0-100), lists the top fixes, and drafts root and per-module CLAUDE.md/AGENTS.md files. Use when someone asks whether their mobile repo is AI-ready, wants to set up a mobile project for Claude Code or other agents, or wants CLAUDE.md files for an iOS/Android/KMP app.
---

# Mobile AI readiness

Checks a mobile repo against a fixed rubric built from 75+ shipped iOS,
Android and KMP apps, then drafts the context files an agent needs. It
targets the most common failure when teams bring agents into an existing
codebase: **the agent ignores the existing architecture and DI setup, and
overcomplicates things.**

Supported: native iOS (Swift), native Android (Kotlin), Kotlin Multiplatform.
For Flutter or React Native, say it isn't supported yet and stop.

## Steps

### 1. Scan

```bash
python3 <skill_dir>/scripts/scan.py <repo> --out <repo>/.ai-readiness
```

This writes `ai-readiness.json` (all findings) and `ai-readiness.md` (the
report), and prints the build and test commands it detected.

### 2. Run build and tests

Run the suggested build command, then the test command, from the repo root,
with a timeout of about 10 minutes each. For Xcode, run `-list` first and pick
the app scheme and an available simulator (`xcrun simctl list devices available`).

Record each as `pass` or `fail`. Use `skip` only if the tool isn't installed
(for example no Xcode on Linux) and say so in the report. Don't fix the build
yourself: a broken build is a finding.

Then re-run the scan with the results:

```bash
python3 <skill_dir>/scripts/scan.py <repo> --build pass|fail|skip --tests pass|fail|skip --out <repo>/.ai-readiness
```

### 3. Review a sample (notes only, never change the score)

Read 3–5 screens with their ViewModels and one repository in the most
complete feature. Note anything the script can't see, such as business logic
in views, ViewModels that call the network directly, or two competing
patterns for the same thing. Add these as a short "Notes from code review"
section at the end of the report. The score stays exactly as the script
computed it; see `references/rubric.md`.

### 4. Draft context files

Follow `references/context-templates.md`. Write one root file and one per
module, using only real names, paths and commands from this repo. For each
module, choose the best-built existing screen or class as its reference
example, and keep the length limits. Copy the report's "human review" areas
into the root file. For KMP, name the iOS interop tool the report found (SKIE
or Swift Export).

Write drafts to `<repo>/.ai-readiness/context/` mirroring the module paths,
for example `.ai-readiness/context/feature/login/CLAUDE.md`. Never overwrite
existing CLAUDE.md or AGENTS.md files. If one exists, draft an improved
version next to it and list what changed.

### 5. Report back

Give the engineer:
1. The score, its band (see rubric) and the area table.
2. The top five fixes, as listed in the report.
3. Where the drafted context files are, and that they should review them before copying them into place.

Keep the footer line the script adds to the report.

## Rules

- The score comes only from `scan.py`. Don't round it, adjust it or re-weight it.
- The rubric is strict by design. Every screen holds only its ViewModel, and every dependency is injected through a protocol or interface. Report violations as found; don't excuse them.
- Don't modify source code, build files or existing context files. This skill only reads the repo and writes into `.ai-readiness/`.
- If the scanner misclassifies something (for example a module's layer), say so in the notes rather than working around it.

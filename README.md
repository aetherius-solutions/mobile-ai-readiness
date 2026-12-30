# mobile-ai-readiness

**Is your mobile codebase ready for AI coding agents?** Get a score out of 100,
the five fixes that matter most, and draft `CLAUDE.md` files for every module.

Built for **native iOS (Swift), native Android (Kotlin) and Kotlin Multiplatform**.
The rubric comes from 75+ iOS, Android and cross-platform apps shipped at
[Aetherius](https://www.aetherius-solutions.com/?utm_source=github&utm_medium=readme&utm_campaign=mobile-ai-readiness).

> Runs locally. Your code never leaves your machine.

## Why

The most common failure when a team brings AI agents into an existing mobile
codebase: **the agent ignores the existing architecture and DI setup, and
overcomplicates things.** That's rarely the model's fault. Agents copy what they
find. If the codebase has no clear boundaries, inconsistent patterns and no
context files, the agent invents its own way.

This tool checks for exactly that, the same way on every repo, so a score of 60
means the same thing everywhere.

## Install

### As a Claude Code plugin

```
/plugin marketplace add aetherius-solutions/mobile-ai-readiness
/plugin install mobile-ai-readiness@aetherius
```

Then, in your app's repo:

```
Is this codebase ready for AI agents?
```

Claude scans the repo, runs your build and tests, reviews a few screens, and
writes everything into `.ai-readiness/`:

- `ai-readiness.md`: the score, area breakdown, top five fixes and every violation found
- `context/`: draft root and per-module `CLAUDE.md` files, built from your real code, for you to review

It never edits your source code or existing context files.

### Without Claude (any agent, or none)

The scanner is a single Python file with no dependencies:

```bash
git clone https://github.com/aetherius-solutions/mobile-ai-readiness
python3 mobile-ai-readiness/skills/mobile-ai-readiness/scripts/scan.py /path/to/your/app
```

Add `--build pass|fail` and `--tests pass|fail` once you've run them, to get the
final score out of 100. Without them, the score is reported as provisional (out of 85).

## What it checks

| Area | Points | In short |
|---|---|---|
| Modularisation | 25 | Feature modules, domain/data separation, dependencies pointing the right way |
| Architecture consistency | 20 | Every screen holds only its ViewModel; every dependency injected through a protocol/interface; one DI approach |
| Agent context | 15 | Root and per-module `CLAUDE.md`/`AGENTS.md`, short, naming a reference example to copy |
| Build & test from CLI | 15 | The agent can verify its work without an IDE open |
| Domain & ViewModel tests | 10 | ViewModels and use cases have tests the agent can run |
| Lint & format | 10 | detekt/ktlint, SwiftLint/SwiftFormat |
| Naming | 5 | `XScreen`, `XViewModel`, `XRepository`, `XUseCase` |

The rubric is strict on purpose. Full details, including how every point is
computed: [`rubric.md`](skills/mobile-ai-readiness/references/rubric.md).

**Bands:** 80+ agent-ready · 60–79 workable · 40–59 risky · under 40 not ready.

## Example

[DroidconKotlin](https://github.com/touchlab/DroidconKotlin), a well-known open-source
KMP app, scores **49/85 (provisional, 58%: risky)**. The scanner's highlights:
11 of 17 screens follow the one-ViewModel rule, 61 of 94 dependencies are injected
through an interface, and there are no ViewModel tests.
[Full report](examples/DroidconKotlin.md).

## Supported stacks

| Stack | Detected from |
|---|---|
| Native Android | Gradle modules (`settings.gradle[.kts]`), Compose screens |
| Native iOS | Xcode projects, local Swift packages, SwiftUI screens |
| Kotlin Multiplatform | KMP plugin or `commonMain`; plus SKIE, Swift Export, moko-mvvm and KMP-NativeCoroutines interop |
| DI | Hilt, Dagger, Koin, kotlin-inject, Factory, Swinject, Resolver, Needle, manual |

Flutter and React Native aren't supported yet.

## Limitations

The scanner reads code with patterns, not a compiler, so it can misread
unusual code. When Claude runs it, Claude reviews a sample of screens and notes
anything the scanner got wrong, without changing the score. Issues and pull
requests are welcome.

## Need help closing the gaps?

We set up mobile codebases for AI-assisted development: assessment, project
instructions, module context and team handover.
[Book a free 20-minute review of your report](https://www.aetherius-solutions.com/ai-readiness?utm_source=github&utm_medium=readme&utm_campaign=mobile-ai-readiness#review).

## License

MIT © Aleksa Simic

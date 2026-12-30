# AI-readiness rubric (100 points)

Fixed rubric so a score means the same thing on every repo. `scripts/scan.py`
computes every number below; do not adjust scores by hand. Add qualitative
observations in the report's notes instead.

Supported stacks: native iOS (Swift), native Android (Kotlin), Kotlin Multiplatform.

## 1. Modularisation (25)

An agent that can't find its way around the codebase can't follow its
architecture. The target is horizontal (feature modules) and vertical
(data / domain / presentation) modularisation, following Clean Architecture.

| Check | Points |
|---|---|
| Feature modules: 2+ = 8. Under 12 modules, 2+ feature folders = 6 (splitting modules mostly pays off above ~12). Exactly 1 module = 4, none = 0 | 8 |
| Layer separation: domain AND data modules = 9. Domain and data *packages* in a shared module (the common KMP `:shared` setup) = 7 with clean imports, 5 with violations. Role packages in a feature-first layout (`features/<x>/{use_cases,repositories,viewmodels}`) = 6 clean, 4 with violations: real separation, but repository interfaces and implementations aren't split. Only one layer as a module = 5, as a package = 3 | 9 |
| Dependency direction: 8, minus 2 per violation (module or package imports). Single-module repos without package layering get 0 | 8 |

Forbidden directions: domain → data/presentation/feature/app; in role packages, repositories → use_cases and anything below presentation → viewmodels/ui; data →
presentation/feature/app; core → feature/app; feature → another feature.

**KMP extras** (deducted from dependency direction):
- domain code in `commonMain` importing a platform API (`android.*`, `androidx.*`, `java.*`, `platform.*`): −2 each
- `expect` declarations in domain code or ViewModels: −1 each

## 2. Architecture consistency (20), strict and proportional

The first two checks score the share of compliant items on a strict curve:
`points × ratio²`. That way a 200-screen app isn't zeroed by four violations,
but 50% compliance still keeps only 25% of the points (95% keeps ~90%).

| Check | Points |
|---|---|
| One property per screen: every screen (SwiftUI `View` named `*Screen` or owning a ViewModel; `@Composable` named `*Screen` or taking a ViewModel) holds exactly one property/parameter, its ViewModel. `Modifier` is not counted; navigation callbacks are. 8 × (compliant share)² | 8 |
| Protocol injection: ViewModels, use cases, repositories, data sources, services and managers receive every dependency through a protocol / interface / abstract class, never a concrete type declared in the repo (use cases included). 8 × (share injected through an abstraction)². External framework types (`URLSession`, `Context`, `HttpClient`) are not counted | 8 |
| One DI approach per platform (Hilt/Dagger, Koin, kotlin-inject; Factory, Swinject, Resolver, manual): 4, otherwise 1 | 4 |

## 3. Agent context (15)

Per-module context files keep token costs down: the agent loads only the
module it is working in. In Aetherius' own tests on a real iOS codebase, a root
CLAUDE.md cut tokens for one task from ~100K to ~70K, and module files plus skills
took savings up to 80%. Above ~12 modules the token savings become significant;
below that the gain is mostly speed.

| Check | Points |
|---|---|
| Root `CLAUDE.md` or `AGENTS.md` | 4 |
| Share of the 10 most-changed modules (git history, or file count when history is short) with their own context file × 7. Files can be added gradually | 7 |
| Length: root ≤200 lines (a router, not a content store), module ≤60 lines (2 all ok, 1 some, 0 none) | 2 |
| Files name a reference example to copy (2 all, 1 some) | 2 |

## 4. Build and test from the CLI (15)

The agent must be able to verify its work without an IDE open. The skill
actually runs the commands; nothing is scored from reading files.

| Check | Points |
|---|---|
| App builds from the command line | 8 |
| Unit tests run and pass from the command line | 7 |

Not run (e.g. no Xcode available): those points are left out of the total and
the score is reported as provisional, e.g. `62/85`. A failed build or test run
scores 0.

## 5. Domain and ViewModel tests (10)

Share of ViewModels and use cases that a test file covers (named `XTest...` or
referencing the class) × 10.

## 6. Lint and format (10)

Kotlin: detekt or ktlint/spotless configured. Swift: SwiftLint or SwiftFormat
configured. Mixed repos are weighted by each platform's share of source files,
so a thin SwiftUI layer over KMP weighs less than the shared Kotlin code.

## 7. Naming (5)

Share of consistent names × 5: screens end in `Screen`; ViewModels end in
`ViewModel`; implementations of `XRepository` contain `Repository`
(`XRepositoryImpl` / `DefaultXRepository`).

## Bands (percentage of the scored maximum)

- **80–100: agent-ready.** Agents can work here with normal review.
- **60–79: workable.** Agents help, but expect drift in the weak areas.
- **40–59: risky.** Expect the agent to ignore architecture and DI and to overcomplicate.
- **0–39: not ready.** Fix structure before scaling AI use.

# Context file templates

Generate one root file plus one file per module, starting with the modules the team changes most (module files can be added incrementally). Name them the way the repo
already does (`CLAUDE.md` or `AGENTS.md`); default to `CLAUDE.md`. If both
exist, keep both in sync or make one a one-line pointer to the other.

Everything in these files must come from the repo itself: real module names,
real class names, real commands. Never invent a pattern the code doesn't use.

## Rules for every file

- **The root file is a router.** It says where things are, not what they are. Root ≤200 lines, module ≤60 lines; anything longer belongs in a module file.
- **Relative paths only.** Never `/Users/<name>/...`.
- **No task status.** No "Current task", TODOs or sprint notes; they go stale and mislead the agent.
- **A real reference example.** Name an existing, well-built file to copy, not a description of the pattern.
- **Commands that were actually run.** Only list commands that worked during this scan; mark the rest "unverified".

## Root template

```markdown
# <App name>

<One sentence: what the app does, platforms.>

## Module map
| Module | Layer | Owns |
|---|---|---|
| `:feature:login` | feature | Login & sign-up screens |
| `:domain` | domain | Use cases, repository interfaces |
| `:data` | data | Repository implementations, API, DB |

Each module has its own CLAUDE.md. Read the one for the module you are changing.

## Architecture
- Clean Architecture: presentation → domain ← data. Domain depends on nothing.
- Each screen holds exactly one property: its ViewModel.
- Every dependency is injected through a protocol/interface. DI: <framework>, bindings in `<path>`.

## Rules for changes
1. Before writing code, find the most similar existing feature and follow its structure.
2. Inject dependencies through a protocol/interface, never a concrete type. Don't add wrappers, base classes or "manager" layers beyond what the reference example has.
3. No new libraries, DI approaches or architectural patterns without asking.
4. If your change touches more files than the reference example did, stop and explain why.

5. Any change that adds or modifies UI needs an end-to-end/UI test.

## Human review required
Changes in these areas always need review by an engineer from the owning team: <auth, payments, user data modules from the report>.

## Commands
- Build: `<command>`
- Test: `<command>`
- Lint: `<command>`

## Project links (optional)
- Jira/Linear board: `<ID>` (saved here so the agent doesn't look it up through MCP)
- Figma: link specific screens in the task, never the whole file.
```

Optionally suggest a `MEMORY.md` that the agent keeps up to date itself: good
practices, failed approaches, recurring issues, hotfixes with the reason, and
decisions with their rationale. It isn't scored.

## Module template

```markdown
# <module name>

<1–2 lines: what this module owns, and what it does NOT own.>

**Layer:** <feature | domain | data | core>
**May depend on:** <modules>. **Must not depend on:** <modules>.

## Reference example
To add a new <screen / use case / repository>, copy the pattern in
`<ExistingScreen>` + `<ExistingViewModel>` (`<relative path>`).

## DI
Bindings live in `<file>`. Register new dependencies there as `<interface> → <impl>`.

## Commands
- Build: `<module-scoped command>`
- Test: `<module-scoped command>`

## Gotchas
- <known traps in this module: threading, lifecycle, flaky APIs, legacy code>

## Don't
- Don't inject a concrete type; define or reuse a protocol/interface.
- Don't give a screen any property other than its ViewModel.
- <3 rules specific to this module, taken from what you saw in the code>
```

## KMP additions

In shared modules, add to the module file:
- Domain code in `commonMain` must not import platform APIs.
- Platform-specific behaviour goes behind an interface in domain, implemented in `androidMain` / `iosMain` of a data or platform module. No `expect` in domain or ViewModels.
- Name the iOS interop tool (SKIE or Swift Export, from the report) and where the Swift adapter code lives. Keep adapters in one place; don't repeat conversions across screens.
- The shared module exposes a feature-facing API (state stream, actions, failure models), never repositories or DI objects.

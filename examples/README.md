# Examples

Three codebases scanned with mobile-ai-readiness, each with its full report.

| Example | Stack | Score | Band | Report |
|---|---|---|---|---|
| [recipes-android](recipes-android) | Native Android, Compose, Hilt | **46/85** (54%) | risky | [report](recipes-android/ai-readiness-report.md) |
| [recipes-ios](recipes-ios) | Native iOS, SwiftUI, SPM | **56/85** (66%) | workable | [report](recipes-ios/ai-readiness-report.md) |
| [DroidconKotlin](https://github.com/touchlab/DroidconKotlin) | Kotlin Multiplatform, Koin | **49/85** (58%) | risky | [report](DroidconKotlin.md) |

All three scores are provisional (out of 85): the build and test commands
weren't run, so those 15 points are left out of the total.

## The two sample apps

`recipes-android` and `recipes-ios` are small recipe apps written for this
repo: a recipe list, a recipe detail screen and a favorites tab, on top of
domain, data and design-system modules. They're demo codebases for the scanner,
not complete apps (there's no Xcode project or Gradle wrapper), so you can read
every finding in a few minutes.

Both are mostly well built, with the kind of problems that creep into real
projects. Each problem is marked with a `Planted issue` comment in the code, so
you can check every finding against its source.

### recipes-android: 46/85, risky

| Planted issue | Where | Caught as |
|---|---|---|
| A screen takes an id and a navigation callback besides its ViewModel | `RecipeDetailScreen` | Screen rule: 2 of 3 screens comply |
| A feature module depends on another feature | `:feature:favorites` → `:feature:recipes` | Layer violation |
| Use cases injected as concrete classes | `RecipeListViewModel`, `RecipeDetailViewModel`, `FavoritesViewModel` | 4 concrete injections |
| A concrete API client with no interface | `RecipeRepositoryImpl` → `RecipeApiClient` | 1 concrete injection |
| Only 2 of 6 ViewModels and use cases tested | `feature/recipes`, `core/domain` tests | Tests: 2/6 |
| No linter | build files | Lint: 0/10 |
| A root CLAUDE.md, but no module files or reference example | `CLAUDE.md` | Agent context: 6/15 |

What it does well: clean `domain` / `data` / `feature` modules (23/25), Hilt as
the only DI approach, and consistent naming.

**Biggest wins:** add detekt or ktlint (+10), add per-module CLAUDE.md files
that name `RecipeListScreen` as the reference example (+9), and put the use
cases behind interfaces (+7). That last fix also makes the empty
`RecipeListViewModelTest` easy to write.

### recipes-ios: 56/85, workable

| Planted issue | Where | Caught as |
|---|---|---|
| Screen-local `@State` next to the ViewModel | `RecipeDetailScreen.isShowingShareSheet` | Screen rule: 2 of 3 screens comply |
| A feature target imports another feature | `FeatureFavorites` → `FeatureRecipes` | Layer violation |
| A repository takes a concrete network client | `DefaultRecipeRepository` → `RecipeAPIClient` | 1 concrete injection (5 of 6 through protocols) |
| Only 2 of 5 ViewModels and use cases tested | `Tests/` | Tests: 2/5 |
| No CLAUDE.md anywhere | | Agent context: 0/15 |

What it does well: use cases behind protocols, a `State` + `Action`
ViewModel pattern in `RecipeListScreen`, SwiftLint configured, and SPM targets
split by layer (23/25).

**Biggest wins:** add root and per-module CLAUDE.md files (+15), move the
share-sheet flag into `RecipeDetailViewModel` and put `RecipeAPIClient` behind
a protocol (about +6), and test the remaining ViewModels (+6).

## Run it yourself

```bash
python3 skills/mobile-ai-readiness/scripts/scan.py examples/recipes-android
python3 skills/mobile-ai-readiness/scripts/scan.py examples/recipes-ios
```

Each run writes `ai-readiness.md` and `ai-readiness.json` into the sample's folder.

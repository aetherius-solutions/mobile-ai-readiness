# AI readiness: 49/85 (provisional, 58%: risky)

_Build and tests not run, so 15 points are left out of the total. Run them to get the final score out of 100._

Stack: kmp, ios · Modules: 6 · DI: Koin

| Area | Score |
|---|---|
| Modularisation | 21/25 |
| Architecture consistency | 10/20 |
| Agent context | 6/15 |
| Build & test from CLI | not run |
| Domain & ViewModel tests | 0/10 |
| Lint & format | 10/10 |
| Naming | 2/5 |

## Top fixes

1. **+10 pts:** Add unit tests for ViewModels and use cases so the agent can verify its own changes (missing: `ApplicationViewModel`, `FeedbackDialogViewModel`, `AboutViewModel`, `AboutItemViewModel`).
2. **+9 pts:** Add a short root CLAUDE.md/AGENTS.md (module map, conventions, commands) and one per module (≤60 lines) that names a reference example to copy. Run this skill's generator to draft them.
3. **+5 pts:** Make each screen hold exactly one property, its ViewModel. Violations: `BottomNavigationView` (2 properties), `SessionDetailView` (16 properties), `SessionDetailView` (4 properties), `SessionListView` (4 properties) and more.
4. **+5 pts:** Inject dependencies through a protocol/interface, never a concrete type: `DefaultAboutRepository` takes `AboutJsonResourceDataSource`, `AboutJsonResourceDataSource` takes `JsonResourceReader`, `ApplicationViewModel` takes `ScheduleViewModelFactory` and more.
5. **+3 pts:** Use predictable names (`XScreen`, `XViewModel`, `XRepository`/`XRepositoryImpl`, `XUseCase`) so the agent can find and copy the right pattern.

## Screens not following the one-ViewModel rule

- `BottomNavigationView` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/ui/BottomNavigationView.kt`: viewModel, currentConference
- `SessionDetailView` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/ui/session/SessionDetailView.kt`: scrollStateValue, state, title, description, descriptionLinks, locationInfo, isAttending, showFeedbackOption, feedbackAlreadyWritten, showBackButton, speakers, feedback, attendingTapped, writeFeedbackTapped, onScrollStateChanged, onBack
- `SessionDetailView` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/ui/session/SessionDetailView.kt`: viewModel, showBackButton, onBack, attendingTapped
- `SessionListView` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/ui/session/SessionListView.kt`: viewModel, title, emptyText, onClick
- `SessionBlockView` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/ui/session/SessionBlockView.kt`: sessionsBlock, onClick
- `SessionListDetailPaneScaffold` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/ui/session/SessionListDetailPaneScaffold.kt`: viewModel, title, emptyText

## Concrete types injected (should be a protocol/interface)

- `DefaultAboutRepository` → `AboutJsonResourceDataSource` in `shared/src/commonMain/kotlin/co/touchlab/droidcon/application/repository/impl/DefaultAboutRepository.kt`
- `AboutJsonResourceDataSource` → `JsonResourceReader` in `shared/src/commonMain/kotlin/co/touchlab/droidcon/domain/service/impl/json/AboutJsonResourceDataSource.kt`
- `ApplicationViewModel` → `ScheduleViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/ApplicationViewModel.kt`
- `ApplicationViewModel` → `AgendaViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/ApplicationViewModel.kt`
- `ApplicationViewModel` → `SponsorListViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/ApplicationViewModel.kt`
- `ApplicationViewModel` → `SettingsViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/ApplicationViewModel.kt`
- `ApplicationViewModel` → `FeedbackDialogViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/ApplicationViewModel.kt`
- `FeedbackDialogViewModel` → `Session` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/FeedbackDialogViewModel.kt`
- `SettingsViewModel` → `AboutViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/settings/SettingsViewModel.kt`
- `SessionDetailViewModel` → `SpeakerListItemViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/SessionDetailViewModel.kt`
- `SessionDetailViewModel` → `SpeakerDetailViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/SessionDetailViewModel.kt`
- `SessionDetailViewModel` → `FeedbackDialogViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/SessionDetailViewModel.kt`
- `SpeakerListItemViewModel` → `Profile` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/SpeakerListItemViewModel.kt`
- `SessionDayViewModel` → `SessionBlockViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/SessionDayViewModel.kt`
- `SessionDayViewModel` → `SessionDetailScrollStateStorage` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/SessionDayViewModel.kt`
- `BaseSessionListViewModel` → `SessionDayViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/BaseSessionListViewModel.kt`
- `BaseSessionListViewModel` → `SessionDetailViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/BaseSessionListViewModel.kt`
- `BaseSessionListViewModel` → `SessionDetailScrollStateStorage` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/BaseSessionListViewModel.kt`
- `ScheduleViewModel` → `SessionDayViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/ScheduleViewModel.kt`
- `ScheduleViewModel` → `SessionDetailViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/ScheduleViewModel.kt`
- `ScheduleViewModel` → `SessionDetailScrollStateStorage` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/ScheduleViewModel.kt`
- `SessionBlockViewModel` → `SessionListItemViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/SessionBlockViewModel.kt`
- `SpeakerDetailViewModel` → `Profile` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/SpeakerDetailViewModel.kt`
- `AgendaViewModel` → `SessionDayViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/AgendaViewModel.kt`
- `AgendaViewModel` → `SessionDetailViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/AgendaViewModel.kt`
- `AgendaViewModel` → `SessionDetailScrollStateStorage` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/session/AgendaViewModel.kt`
- `SponsorGroupViewModel` → `SponsorGroupItemViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/sponsor/SponsorGroupViewModel.kt`
- `SponsorGroupItemViewModel` → `Sponsor` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/sponsor/SponsorGroupItemViewModel.kt`
- `SponsorDetailViewModel` → `SpeakerListItemViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/sponsor/SponsorDetailViewModel.kt`
- `SponsorDetailViewModel` → `SpeakerDetailViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/sponsor/SponsorDetailViewModel.kt`
- `SponsorDetailViewModel` → `Sponsor` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/sponsor/SponsorDetailViewModel.kt`
- `SponsorListViewModel` → `SponsorGroupViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/sponsor/SponsorListViewModel.kt`
- `SponsorListViewModel` → `SponsorDetailViewModelFactory` in `shared-ui/src/commonMain/kotlin/co.touchlab.droidcon/viewmodel/sponsor/SponsorListViewModel.kt`

KMP iOS interop: SKIE

## Commands for the build & test check

- build: `./gradlew assemble`
- build: `xcodebuild -project ios/Droidcon/Droidcon.xcodeproj -list   # then pick the app scheme`
- build: `xcodebuild -project ios/Droidcon/Droidcon.xcodeproj -scheme <Scheme> -destination 'generic/platform=iOS Simulator' build`
- test: `./gradlew allTests`
- test: `xcodebuild -project ios/Droidcon/Droidcon.xcodeproj -scheme <Scheme> -destination 'platform=iOS Simulator,name=<Simulator>' test`

---
*Generated by [mobile-ai-readiness](https://www.aetherius-solutions.com/ai-readiness?utm_source=mobile-ai-readiness&utm_medium=report&utm_campaign=lead-magnet), a free tool by Aleksa Simic at [Aetherius](https://www.aetherius-solutions.com/?utm_source=mobile-ai-readiness&utm_medium=report&utm_campaign=lead-magnet).*

**Want help closing these gaps?** [Book a free 20-minute review of this report](https://www.aetherius-solutions.com/ai-readiness?utm_source=mobile-ai-readiness&utm_medium=report&utm_campaign=lead-magnet#review).

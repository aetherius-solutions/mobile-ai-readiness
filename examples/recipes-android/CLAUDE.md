# Recipes (Android)

Recipe browsing app. Jetpack Compose, Hilt, multi-module.

## Modules
- `:app`: entry point and navigation
- `:core:domain`: models, repository interface, use cases
- `:core:data`: repository implementation and API client
- `:core:designsystem`: shared Compose components
- `:feature:recipes`, `:feature:favorites`: screens and ViewModels

## Commands
- Build: `./gradlew assembleDebug`
- Test: `./gradlew testDebugUnitTest`

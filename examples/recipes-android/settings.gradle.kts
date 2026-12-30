pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "Recipes"

include(":app")
include(":core:domain")
include(":core:data")
include(":core:designsystem")
include(":feature:recipes")
include(":feature:favorites")

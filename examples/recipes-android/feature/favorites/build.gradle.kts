plugins {
    alias(libs.plugins.android.library)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.hilt)
}

android {
    namespace = "com.example.recipes.feature.favorites"
    compileSdk = 35
}

dependencies {
    implementation(project(":core:domain"))
    implementation(project(":core:designsystem"))
    // Planted issue: one feature depends on another feature.
    implementation(project(":feature:recipes"))
    implementation(libs.hilt.android)
    implementation(libs.hilt.navigation.compose)
}

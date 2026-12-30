plugins {
    alias(libs.plugins.android.library)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.hilt)
}

android {
    namespace = "com.example.recipes.data"
    compileSdk = 35
}

dependencies {
    implementation(project(":core:domain"))
    implementation(libs.hilt.android)
}

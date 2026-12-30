plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.hilt)
}

android {
    namespace = "com.example.recipes"
    compileSdk = 35
}

dependencies {
    implementation(project(":feature:recipes"))
    implementation(project(":feature:favorites"))
    implementation(project(":core:data"))
    implementation(libs.hilt.android)
    implementation(libs.hilt.navigation.compose)
}

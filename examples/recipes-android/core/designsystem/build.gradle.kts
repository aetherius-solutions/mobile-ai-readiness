plugins {
    alias(libs.plugins.android.library)
    alias(libs.plugins.kotlin.android)
}

android {
    namespace = "com.example.recipes.designsystem"
    compileSdk = 35
}

dependencies {
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.material3)
}

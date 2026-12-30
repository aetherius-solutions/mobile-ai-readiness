// swift-tools-version: 5.10
import PackageDescription

let package = Package(
    name: "RecipesPackages",
    platforms: [.iOS(.v17)],
    products: [
        .library(name: "FeatureRecipes", targets: ["FeatureRecipes"]),
        .library(name: "FeatureFavorites", targets: ["FeatureFavorites"]),
    ],
    targets: [
        .target(name: "Domain"),
        .target(name: "Data", dependencies: ["Domain"]),
        .target(name: "DesignSystem"),
        .target(name: "FeatureRecipes", dependencies: ["Domain", "DesignSystem"]),
        .target(name: "FeatureFavorites", dependencies: ["Domain", "DesignSystem", "FeatureRecipes"]),
        .testTarget(name: "FeatureRecipesTests", dependencies: ["FeatureRecipes"]),
        .testTarget(name: "DomainTests", dependencies: ["Domain"]),
    ]
)

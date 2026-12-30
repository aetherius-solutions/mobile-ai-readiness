import SwiftUI
import Domain
import Data
import FeatureRecipes
import FeatureFavorites

@main
struct RecipesApp: App {
    private let repository = DefaultRecipeRepository(client: RecipeAPIClient())

    var body: some Scene {
        WindowGroup {
            TabView {
                NavigationStack {
                    RecipeListScreen(viewModel: RecipeListViewModel(
                        getRecipes: DefaultGetRecipesUseCase(repository: repository),
                        onOpen: { _ in }
                    ))
                }
                .tabItem { Label("Recipes", systemImage: "book") }

                NavigationStack {
                    FavoritesScreen(viewModel: FavoritesViewModel(
                        getRecipes: DefaultGetRecipesUseCase(repository: repository),
                        toggleFavorite: DefaultToggleFavoriteUseCase(repository: repository)
                    ))
                }
                .tabItem { Label("Favorites", systemImage: "heart") }
            }
        }
    }
}

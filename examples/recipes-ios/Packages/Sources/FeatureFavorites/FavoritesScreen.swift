import SwiftUI
import Domain
import DesignSystem
// Planted issue: one feature imports another feature.
import FeatureRecipes

public struct FavoritesScreen: View {
    @StateObject private var viewModel: FavoritesViewModel

    public init(viewModel: @autoclosure @escaping () -> FavoritesViewModel) {
        _viewModel = StateObject(wrappedValue: viewModel())
    }

    public var body: some View {
        List(viewModel.favorites) { recipe in
            NavigationLink {
                RecipeDetailScreen(viewModel: RecipeDetailViewModel(recipe: recipe))
            } label: {
                RecipeRow(title: recipe.title, minutes: recipe.minutes)
            }
        }
        .task { await viewModel.load() }
    }
}

@MainActor
public final class FavoritesViewModel: ObservableObject {
    @Published public private(set) var favorites: [Recipe] = []
    private let getRecipes: GetRecipesUseCase
    private let toggleFavorite: ToggleFavoriteUseCase

    public init(getRecipes: GetRecipesUseCase, toggleFavorite: ToggleFavoriteUseCase) {
        self.getRecipes = getRecipes
        self.toggleFavorite = toggleFavorite
    }

    func load() async {
        favorites = ((try? await getRecipes()) ?? []).filter(\.isFavorite)
    }
}

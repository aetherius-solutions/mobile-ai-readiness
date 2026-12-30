import SwiftUI
import Domain
import DesignSystem

// Good example: one property, the ViewModel; dependencies through protocols.
public struct RecipeListScreen: View {
    @StateObject private var viewModel: RecipeListViewModel

    public init(viewModel: @autoclosure @escaping () -> RecipeListViewModel) {
        _viewModel = StateObject(wrappedValue: viewModel())
    }

    public var body: some View {
        List(viewModel.state.recipes) { recipe in
            Button {
                viewModel.send(.open(recipe))
            } label: {
                RecipeRow(title: recipe.title, minutes: recipe.minutes)
            }
        }
        .task { viewModel.send(.load) }
    }
}

@MainActor
public final class RecipeListViewModel: ObservableObject {
    public struct State {
        public var recipes: [Recipe] = []
        public var isLoading = false
    }

    public enum Action {
        case load
        case open(Recipe)
    }

    @Published public private(set) var state = State()
    private let getRecipes: GetRecipesUseCase
    private let onOpen: (Recipe) -> Void

    public init(getRecipes: GetRecipesUseCase, onOpen: @escaping (Recipe) -> Void) {
        self.getRecipes = getRecipes
        self.onOpen = onOpen
    }

    public func send(_ action: Action) {
        switch action {
        case .load:
            Task {
                state.isLoading = true
                state.recipes = (try? await getRecipes()) ?? []
                state.isLoading = false
            }
        case .open(let recipe):
            onOpen(recipe)
        }
    }
}

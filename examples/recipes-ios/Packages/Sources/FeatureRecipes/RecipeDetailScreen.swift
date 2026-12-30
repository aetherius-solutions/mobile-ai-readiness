import SwiftUI
import Domain

// Planted issue: screen-local state next to the ViewModel. An agent adding a
// feature here will add more @State instead of using the ViewModel.
public struct RecipeDetailScreen: View {
    @StateObject private var viewModel: RecipeDetailViewModel
    @State private var isShowingShareSheet = false

    public init(viewModel: @autoclosure @escaping () -> RecipeDetailViewModel) {
        _viewModel = StateObject(wrappedValue: viewModel())
    }

    public var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(viewModel.recipe.title).font(.largeTitle)
            Text("\(viewModel.recipe.minutes) min")
            Button("Share") { isShowingShareSheet = true }
        }
        .padding()
        .sheet(isPresented: $isShowingShareSheet) {
            ShareLink(item: viewModel.recipe.title)
        }
    }
}

@MainActor
public final class RecipeDetailViewModel: ObservableObject {
    @Published public private(set) var recipe: Recipe

    public init(recipe: Recipe) {
        self.recipe = recipe
    }
}

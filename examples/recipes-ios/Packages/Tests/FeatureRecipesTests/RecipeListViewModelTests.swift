import XCTest
import Domain
@testable import FeatureRecipes

private struct StubGetRecipes: GetRecipesUseCase {
    let result: [Recipe]
    func callAsFunction() async throws -> [Recipe] { result }
}

@MainActor
final class RecipeListViewModelTests: XCTestCase {
    func testLoadFillsRecipes() async throws {
        let recipe = Recipe(id: "1", title: "Ajvar", minutes: 90, isFavorite: false)
        let viewModel = RecipeListViewModel(getRecipes: StubGetRecipes(result: [recipe]), onOpen: { _ in })
        viewModel.send(.load)
        try await Task.sleep(for: .milliseconds(50))
        XCTAssertEqual(viewModel.state.recipes, [recipe])
    }
}

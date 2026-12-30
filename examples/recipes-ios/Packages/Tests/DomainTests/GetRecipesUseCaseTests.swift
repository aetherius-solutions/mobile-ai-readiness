import XCTest
@testable import Domain

private struct FakeRepository: RecipeRepository {
    func recipes() async throws -> [Recipe] {
        [Recipe(id: "2", title: "Pancakes", minutes: 20, isFavorite: false),
         Recipe(id: "1", title: "Ajvar", minutes: 90, isFavorite: true)]
    }
    func recipe(id: String) async throws -> Recipe? { nil }
    func setFavorite(id: String, favorite: Bool) async throws {}
}

final class GetRecipesUseCaseTests: XCTestCase {
    func testSortsByTitle() async throws {
        let result = try await DefaultGetRecipesUseCase(repository: FakeRepository())()
        XCTAssertEqual(result.map(\.title), ["Ajvar", "Pancakes"])
    }
}

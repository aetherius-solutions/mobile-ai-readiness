import Foundation

public struct Recipe: Identifiable, Equatable, Sendable {
    public let id: String
    public let title: String
    public let minutes: Int
    public var isFavorite: Bool

    public init(id: String, title: String, minutes: Int, isFavorite: Bool) {
        self.id = id
        self.title = title
        self.minutes = minutes
        self.isFavorite = isFavorite
    }
}

public protocol RecipeRepository: Sendable {
    func recipes() async throws -> [Recipe]
    func recipe(id: String) async throws -> Recipe?
    func setFavorite(id: String, favorite: Bool) async throws
}

public protocol GetRecipesUseCase: Sendable {
    func callAsFunction() async throws -> [Recipe]
}

public struct DefaultGetRecipesUseCase: GetRecipesUseCase {
    private let repository: RecipeRepository

    public init(repository: RecipeRepository) {
        self.repository = repository
    }

    public func callAsFunction() async throws -> [Recipe] {
        try await repository.recipes().sorted { $0.title < $1.title }
    }
}

public protocol ToggleFavoriteUseCase: Sendable {
    func callAsFunction(_ recipe: Recipe) async throws
}

public struct DefaultToggleFavoriteUseCase: ToggleFavoriteUseCase {
    private let repository: RecipeRepository

    public init(repository: RecipeRepository) {
        self.repository = repository
    }

    public func callAsFunction(_ recipe: Recipe) async throws {
        try await repository.setFavorite(id: recipe.id, favorite: !recipe.isFavorite)
    }
}

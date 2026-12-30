import Foundation
import Domain

struct RecipeDTO: Decodable {
    let id: String
    let title: String
    let minutes: Int
    let favorite: Bool
}

// Planted issue: a concrete network client with no protocol in front of it.
public final class RecipeAPIClient: @unchecked Sendable {
    private let session: URLSession

    public init(session: URLSession = .shared) {
        self.session = session
    }

    func fetchRecipes() async throws -> [RecipeDTO] {
        let url = URL(string: "https://example.com/recipes")!
        let (data, _) = try await session.data(from: url)
        return try JSONDecoder().decode([RecipeDTO].self, from: data)
    }

    func updateFavorite(id: String, favorite: Bool) async throws {}
}

// Planted issue: the repository takes the concrete client, so it can't be
// tested without the network.
public struct DefaultRecipeRepository: RecipeRepository {
    private let client: RecipeAPIClient

    public init(client: RecipeAPIClient) {
        self.client = client
    }

    public func recipes() async throws -> [Recipe] {
        try await client.fetchRecipes().map {
            Recipe(id: $0.id, title: $0.title, minutes: $0.minutes, isFavorite: $0.favorite)
        }
    }

    public func recipe(id: String) async throws -> Recipe? {
        try await recipes().first { $0.id == id }
    }

    public func setFavorite(id: String, favorite: Bool) async throws {
        try await client.updateFavorite(id: id, favorite: favorite)
    }
}

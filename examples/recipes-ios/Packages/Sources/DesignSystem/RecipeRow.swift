import SwiftUI

public struct RecipeRow: View {
    let title: String
    let minutes: Int

    public init(title: String, minutes: Int) {
        self.title = title
        self.minutes = minutes
    }

    public var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).font(.headline)
            Text("\(minutes) min").font(.subheadline).foregroundStyle(.secondary)
        }
    }
}

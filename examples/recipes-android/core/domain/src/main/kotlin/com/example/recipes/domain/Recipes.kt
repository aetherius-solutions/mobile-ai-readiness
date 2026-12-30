package com.example.recipes.domain

import javax.inject.Inject

data class Recipe(
    val id: String,
    val title: String,
    val minutes: Int,
    val isFavorite: Boolean,
)

interface RecipeRepository {
    suspend fun recipes(): List<Recipe>
    suspend fun recipe(id: String): Recipe?
    suspend fun setFavorite(id: String, favorite: Boolean)
}

class GetRecipesUseCase @Inject constructor(
    private val repository: RecipeRepository,
) {
    suspend operator fun invoke(): List<Recipe> = repository.recipes().sortedBy { it.title }
}

class GetRecipeUseCase @Inject constructor(
    private val repository: RecipeRepository,
) {
    suspend operator fun invoke(id: String): Recipe? = repository.recipe(id)
}

class ToggleFavoriteUseCase @Inject constructor(
    private val repository: RecipeRepository,
) {
    suspend operator fun invoke(recipe: Recipe) = repository.setFavorite(recipe.id, !recipe.isFavorite)
}

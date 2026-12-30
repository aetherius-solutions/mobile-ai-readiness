package com.example.recipes.data

import com.example.recipes.domain.Recipe
import com.example.recipes.domain.RecipeRepository
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Inject
import javax.inject.Singleton

// Planted issue: the API client is a concrete class with no interface,
// so the repository can't be tested without a real network.
@Singleton
class RecipeApiClient @Inject constructor() {
    suspend fun fetchRecipes(): List<RecipeDto> = emptyList()
    suspend fun updateFavorite(id: String, favorite: Boolean) = Unit
}

data class RecipeDto(val id: String, val title: String, val minutes: Int, val favorite: Boolean)

class RecipeRepositoryImpl @Inject constructor(
    private val api: RecipeApiClient,
) : RecipeRepository {
    override suspend fun recipes() = api.fetchRecipes().map { it.toDomain() }
    override suspend fun recipe(id: String) = recipes().firstOrNull { it.id == id }
    override suspend fun setFavorite(id: String, favorite: Boolean) = api.updateFavorite(id, favorite)
}

private fun RecipeDto.toDomain() = Recipe(id, title, minutes, favorite)

@Module
@InstallIn(SingletonComponent::class)
abstract class DataModule {
    @Binds
    abstract fun bindRecipeRepository(impl: RecipeRepositoryImpl): RecipeRepository
}

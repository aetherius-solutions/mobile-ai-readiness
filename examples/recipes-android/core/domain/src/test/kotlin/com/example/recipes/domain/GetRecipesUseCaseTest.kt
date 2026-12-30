package com.example.recipes.domain

import kotlinx.coroutines.test.runTest
import kotlin.test.Test
import kotlin.test.assertEquals

class GetRecipesUseCaseTest {
    private val fake = object : RecipeRepository {
        override suspend fun recipes() = listOf(
            Recipe("2", "Pancakes", 20, false),
            Recipe("1", "Ajvar", 90, true),
        )
        override suspend fun recipe(id: String) = null
        override suspend fun setFavorite(id: String, favorite: Boolean) = Unit
    }

    @Test
    fun `sorts recipes by title`() = runTest {
        val result = GetRecipesUseCase(fake)()
        assertEquals(listOf("Ajvar", "Pancakes"), result.map { it.title })
    }
}

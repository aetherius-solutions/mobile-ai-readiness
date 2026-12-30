package com.example.recipes.feature.favorites

import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.recipes.designsystem.RecipeCard
import com.example.recipes.domain.GetRecipesUseCase
import com.example.recipes.domain.Recipe
import com.example.recipes.domain.ToggleFavoriteUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@Composable
fun FavoritesScreen(viewModel: FavoritesViewModel = hiltViewModel()) {
    val favorites by viewModel.favorites.collectAsState()
    LazyColumn {
        items(favorites) { recipe ->
            RecipeCard(recipe.title, recipe.minutes, onClick = { viewModel.toggle(recipe) })
        }
    }
}

@HiltViewModel
class FavoritesViewModel @Inject constructor(
    private val getRecipes: GetRecipesUseCase,
    private val toggleFavorite: ToggleFavoriteUseCase,
) : ViewModel() {
    private val _favorites = MutableStateFlow<List<Recipe>>(emptyList())
    val favorites: StateFlow<List<Recipe>> = _favorites

    init {
        refresh()
    }

    fun toggle(recipe: Recipe) {
        viewModelScope.launch {
            toggleFavorite(recipe)
            refresh()
        }
    }

    private fun refresh() {
        viewModelScope.launch { _favorites.value = getRecipes().filter { it.isFavorite } }
    }
}

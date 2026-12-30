package com.example.recipes.feature.recipes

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
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

// Good example: the screen holds one thing, its ViewModel.
@Composable
fun RecipeListScreen(viewModel: RecipeListViewModel = hiltViewModel()) {
    val recipes by viewModel.recipes.collectAsState()
    LazyColumn {
        items(recipes) { recipe ->
            RecipeCard(recipe.title, recipe.minutes, onClick = { viewModel.open(recipe) })
        }
    }
}

// Planted issue: the use case is injected as a concrete class, not an interface.
@HiltViewModel
class RecipeListViewModel @Inject constructor(
    private val getRecipes: GetRecipesUseCase,
) : ViewModel() {
    private val _recipes = MutableStateFlow<List<Recipe>>(emptyList())
    val recipes: StateFlow<List<Recipe>> = _recipes

    init {
        viewModelScope.launch { _recipes.value = getRecipes() }
    }

    fun open(recipe: Recipe) {
        // navigation event omitted in this sample
    }
}

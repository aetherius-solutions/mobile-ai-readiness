package com.example.recipes

import android.app.Application
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.example.recipes.feature.favorites.FavoritesScreen
import com.example.recipes.feature.recipes.RecipeDetailScreen
import com.example.recipes.feature.recipes.RecipeListScreen
import dagger.hilt.android.AndroidEntryPoint
import dagger.hilt.android.HiltAndroidApp

@HiltAndroidApp
class RecipesApplication : Application()

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val nav = rememberNavController()
            NavHost(navController = nav, startDestination = "recipes") {
                composable("recipes") { RecipeListScreen() }
                composable("recipe/{id}") { entry ->
                    RecipeDetailScreen(
                        recipeId = entry.arguments?.getString("id").orEmpty(),
                        onBack = { nav.popBackStack() },
                    )
                }
                composable("favorites") { FavoritesScreen() }
            }
        }
    }
}

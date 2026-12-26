package com.dijitalabi.sahakarar

import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.navigation3.runtime.entryProvider
import androidx.navigation3.runtime.rememberNavBackStack
import androidx.navigation3.ui.NavDisplay
import com.dijitalabi.sahakarar.ui.auth.AuthScreen
import com.dijitalabi.sahakarar.ui.documents.DocumentsRoute
import com.dijitalabi.sahakarar.ui.main.MainScreen

@Composable
fun MainNavigation(
  isDarkMode: Boolean = false,
  onToggleDarkMode: () -> Unit = {},
) {
  val backStack = rememberNavBackStack(Main)

  NavDisplay(
    backStack = backStack,
    onBack = { backStack.removeLastOrNull() },
    entryProvider =
      entryProvider {
        entry<Main> {
          MainScreen(
            onItemClick = { navKey -> backStack.add(navKey) },
            isDarkMode = isDarkMode,
            onToggleDarkMode = onToggleDarkMode,
          )
        }
        // F3-C A2: Auth ve Documents rotaları
        entry<Auth> {
          AuthScreen(onAuthenticated = {
            backStack.removeLastOrNull()
            backStack.add(Main)
          })
        }
        entry<Documents> {
          DocumentsRoute()
        }
      },
  )
}

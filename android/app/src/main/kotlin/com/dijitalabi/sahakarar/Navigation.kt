package com.dijitalabi.sahakarar

import androidx.compose.runtime.Composable
import androidx.navigation3.runtime.entryProvider
import androidx.navigation3.runtime.rememberNavBackStack
import androidx.navigation3.ui.NavDisplay
import com.dijitalabi.sahakarar.ui.auth.AuthScreen
import com.dijitalabi.sahakarar.ui.documents.DocumentsRoute
import com.dijitalabi.sahakarar.ui.main.MainScreen
import com.dijitalabi.sahakarar.ui.panel.PanelScreen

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
        entry<Panel> {
          PanelScreen(
            isDarkMode = isDarkMode,
            onToggleDarkMode = onToggleDarkMode,
            onMain = { backStack.removeLastOrNull() },
            onAuth = { backStack.add(Auth) },
            onDocuments = { backStack.add(Documents) },
          )
        }
        // F3-C A2: Auth ve Documents rotaları
        entry<Auth> {
          AuthScreen(onAuthenticated = {
            backStack.removeLastOrNull()
          })
        }
        entry<Documents> {
          DocumentsRoute()
        }
      },
  )
}

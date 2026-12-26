package com.dijitalabi.sahakarar

import android.graphics.Color
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import com.dijitalabi.sahakarar.ui.theme.SahaKararTheme

class MainActivity : ComponentActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)

    enableEdgeToEdge()
    setContent {
      var darkCockpit by rememberSaveable { mutableStateOf(false) }

      LaunchedEffect(darkCockpit) {
        val barStyle = if (darkCockpit) {
          SystemBarStyle.dark(Color.parseColor("#171C15"))
        } else {
          SystemBarStyle.light(
            Color.parseColor("#C9C59A"),
            Color.parseColor("#171C15"),
          )
        }
        enableEdgeToEdge(statusBarStyle = barStyle, navigationBarStyle = barStyle)
      }

      SahaKararTheme(darkTheme = darkCockpit) {
        Surface(
          modifier = Modifier.fillMaxSize(),
          color = MaterialTheme.colorScheme.background,
        ) {
          // F3-C A2: MainNavigation üzerinden Auth/Documents/Main rotaları
          MainNavigation(
            isDarkMode = darkCockpit,
            onToggleDarkMode = { darkCockpit = !darkCockpit },
          )
        }
      }
    }
  }
}

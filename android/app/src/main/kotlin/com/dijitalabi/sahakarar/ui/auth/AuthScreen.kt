package com.dijitalabi.sahakarar.ui.auth

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel

/**
 * "Hesabı Yükselt" — uygulama içi ödeme YOK (EK-05); web paket/ödeme sayfasına yönlendirir.
 */
fun openUpgradePage(context: android.content.Context) {
    val intent = Intent(
        Intent.ACTION_VIEW,
        Uri.parse("https://app.92-6-72-58.sslip.io/pricing.html"),
    )
    context.startActivity(intent)
}

/**
 * Kimlik doğrulama ekranı (F3-C A2).
 * Giriş / Kayıt / 2FA TOTP akışını AuthViewModel ile bağlar.
 */
@Composable
fun AuthScreen(
    onAuthenticated: () -> Unit = {},
    onGoRegister: () -> Unit = {},
    viewModel: AuthViewModel = viewModel(factory = AuthViewModel.factory(LocalContext.current)),
) {
    val context = LocalContext.current
    val state by viewModel.uiState.collectAsState()

    LaunchedEffect(state.isAuthenticated) {
        if (state.isAuthenticated) onAuthenticated()
    }

    Column(
        modifier = Modifier.fillMaxSize().padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        if (state.requires2Fa && !state.isAuthenticated) {
            TwoFactorVerifyCard(
                isLoading = state.isLoading,
                errorMessage = state.errorMessage,
                onVerify = { code -> viewModel.verify2Fa(code) },
                onCancel = { /* 2FA'dan çıkış: giriş kartına dön */ },
            )
        } else {
            AuthLoginCard(
                isLoading = state.isLoading,
                errorMessage = state.errorMessage,
                successMessage = state.successMessage,
                onLogin = { email, password -> viewModel.login(email, password) },
                onGoRegister = onGoRegister,
            )
        }

        // Hesabı Yükselt — web'e yönlendir (EK-05)
        OutlinedButton(onClick = { openUpgradePage(context) }) {
            Text("Hesabı Yükselt")
        }
    }
}

package com.dijitalabi.sahakarar.ui.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.dijitalabi.sahakarar.data.OracleRepository
import com.dijitalabi.sahakarar.di.AppContainer
import android.content.Context
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/**
 * Kimlik doğrulama ViewModel (F3-C A2/A5).
 * Giriş, kayıt ve 2FA TOTP akışını OracleRepository üzerinden yönetir.
 */
data class AuthUiState(
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val successMessage: String? = null,
    val isAuthenticated: Boolean = false,
    val requires2Fa: Boolean = false,
)

class AuthViewModel(
    private val repository: OracleRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(AuthUiState())
    val uiState: StateFlow<AuthUiState> = _uiState.asStateFlow()

    fun login(email: String, password: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching { repository.login(email, password) }
                .onSuccess { requires2Fa ->
                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            isAuthenticated = !requires2Fa,
                            requires2Fa = requires2Fa,
                            errorMessage = null,
                            successMessage = if (requires2Fa) null else "Giriş başarılı.",
                        )
                    }
                }
                .onFailure { e ->
                    _uiState.update { it.copy(isLoading = false, errorMessage = "Giriş başarısız: ${e.message}") }
                }
        }
    }

    fun register(email: String, password: String, role: String = "alici") {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching { repository.register(email, password, role) }
                .onSuccess {
                    _uiState.update {
                        it.copy(isLoading = false, successMessage = "Kayıt başarılı. E-posta doğrulaması bekleniyor.")
                    }
                }
                .onFailure { e ->
                    _uiState.update { it.copy(isLoading = false, errorMessage = "Kayıt başarısız: ${e.message}") }
                }
        }
    }

    fun verify2Fa(code: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching { repository.verify2Fa(code) }
                .onSuccess {
                    _uiState.update { it.copy(isLoading = false, isAuthenticated = true, successMessage = "2FA doğrulandı.") }
                }
                .onFailure { e ->
                    _uiState.update { it.copy(isLoading = false, errorMessage = "Doğrulama başarısız: ${e.message}") }
                }
        }
    }

    companion object {
        fun factory(context: Context): ViewModelProvider.Factory =
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T {
                    val container = AppContainer.getInstance(context)
                    return AuthViewModel(container.repository) as T
                }
            }
    }
}

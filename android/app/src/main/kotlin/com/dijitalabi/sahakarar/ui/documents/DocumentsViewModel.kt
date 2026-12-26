package com.dijitalabi.sahakarar.ui.documents

import android.content.Context
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.dijitalabi.sahakarar.data.OracleRepository
import com.dijitalabi.sahakarar.data.remote.DocumentDto
import com.dijitalabi.sahakarar.di.AppContainer
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/**
 * Mesleki belge ViewModel (F3-C A2/A5).
 * Belge listesi ve yükleme akışını yönetir; 10 MB sınırı burada uygulanır.
 */
const val DOCUMENT_MAX_BYTES = 10L * 1024 * 1024 // 10 MB

data class DocumentsUiState(
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val documents: List<DocumentDto> = emptyList(),
    val successUploaded: Boolean = false,
)

class DocumentsViewModel(
    private val repository: OracleRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(DocumentsUiState())
    val uiState: StateFlow<DocumentsUiState> = _uiState.asStateFlow()

    init {
        refresh()
    }

    fun refresh() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching { repository.myDocuments() }
                .onSuccess { docs -> _uiState.update { it.copy(isLoading = false, documents = docs) } }
                .onFailure { e -> _uiState.update { it.copy(isLoading = false, errorMessage = "Belgeler yüklenemedi: ${e.message}") } }
        }
    }

    /** Belgeyi yükler; 10 MB aşılırsa hata döner (F3 madde 5). */
    fun upload(bytes: ByteArray, fileName: String, mimeType: String, documentType: String = "diger") {
        if (bytes.size > DOCUMENT_MAX_BYTES) {
            _uiState.update { it.copy(errorMessage = "Belge boyutu 10 MB'ı aşamaz.") }
            return
        }
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching { repository.uploadDocument(documentType, bytes, fileName, mimeType) }
                .onSuccess {
                    _uiState.update { it.copy(isLoading = false, successUploaded = true) }
                    refresh()
                }
                .onFailure { e -> _uiState.update { it.copy(isLoading = false, errorMessage = "Yükleme başarısız: ${e.message}") } }
        }
    }

    companion object {
        fun factory(context: Context): ViewModelProvider.Factory =
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T {
                    val container = AppContainer.getInstance(context)
                    return DocumentsViewModel(container.repository) as T
                }
            }
    }
}

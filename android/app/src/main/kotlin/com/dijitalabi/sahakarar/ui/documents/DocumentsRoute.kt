package com.dijitalabi.sahakarar.ui.documents

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel

/**
 * Mesleki belge rotası (F3-C A2).
 * DocumentsCard'ı DocumentsViewModel'e bağlar; kamera ve dosya seçici 10 MB doğrular.
 */
@Composable
fun DocumentsRoute(
    viewModel: DocumentsViewModel = viewModel(factory = DocumentsViewModel.factory(LocalContext.current)),
) {
    val state by viewModel.uiState.collectAsState()
    val context = LocalContext.current

    val filePicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent(),
    ) { uri: Uri? ->
        if (uri != null) {
            val bytes = context.contentResolver.openInputStream(uri)?.readBytes() ?: ByteArray(0)
            val mime = context.contentResolver.getType(uri) ?: "application/pdf"
            viewModel.upload(bytes, uri.lastPathSegment ?: "belge.pdf", mime)
        }
    }

    Column(
        modifier = Modifier.fillMaxSize().padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        DocumentsCard(
            documents = state.documents,
            isLoading = state.isLoading,
            errorMessage = state.errorMessage,
            onCaptureWithCamera = {
                // Kamera çekimi F3-C madde 4'te CameraX ile tamamlanacak; şimdilik dosya seçici yedeği
                filePicker.launch("image/*,application/pdf")
            },
            onPickFile = { filePicker.launch("image/*,application/pdf") },
        )
    }
}

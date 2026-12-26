package com.dijitalabi.sahakarar.ui.documents

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.dijitalabi.sahakarar.data.remote.DocumentDto

/**
 * Mesleki Belge Yükleme ve Durum Ekranı (F3-C).
 * 10 MB sınırı, JPEG/PNG/PDF, kamera kenar çerçevesi rehberi ve durum rozetleri.
 */
@Composable
fun DocumentsCard(
    documents: List<DocumentDto>,
    isLoading: Boolean,
    errorMessage: String?,
    onCaptureWithCamera: () -> Unit,
    onPickFile: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Card(modifier = modifier.fillMaxWidth()) {
        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("Mesleki Belge İbrazı (Max 10 MB)", style = MaterialTheme.typography.titleMedium)
            Text(
                "Emlakçı ve Eksper yetkileri admin onayı sonrasında açılır. Kabul edilen biçimler: JPEG, PNG, PDF.",
                style = MaterialTheme.typography.bodySmall,
            )

            // Belge kenar rehberi çerçevesi
            Surface(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(110.dp),
                border = BorderStroke(1.5.dp, MaterialTheme.colorScheme.outline),
                shape = MaterialTheme.shapes.medium,
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Text(
                        "Belgeyi çerçeve içine hizalayın. Netlik ve ışık yeterli olmalıdır.",
                        style = MaterialTheme.typography.bodySmall,
                    )
                }
            }

            if (!errorMessage.isNullOrBlank()) {
                Text(errorMessage, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                Button(
                    onClick = onCaptureWithCamera,
                    enabled = !isLoading,
                    modifier = Modifier.weight(1f),
                ) {
                    Text("Kamerayla Çek")
                }
                OutlinedButton(
                    onClick = onPickFile,
                    enabled = !isLoading,
                    modifier = Modifier.weight(1f),
                ) {
                    Text("Dosya Seç")
                }
            }

            when {
                isLoading -> Text("Belgeler yükleniyor...", style = MaterialTheme.typography.bodySmall)
                documents.isEmpty() -> Text("Henüz yüklenmiş mesleki belge yok.", style = MaterialTheme.typography.bodySmall)
                else -> documents.forEach { doc ->
                    Surface(
                        modifier = Modifier.fillMaxWidth(),
                        shape = MaterialTheme.shapes.small,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
                    ) {
                        Row(
                            modifier = Modifier.padding(10.dp),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(doc.documentType, style = MaterialTheme.typography.labelLarge)
                                if (!doc.rejectionReason.isNullOrBlank()) {
                                    Text(
                                        "Red gerekçesi: ${doc.rejectionReason}",
                                        color = MaterialTheme.colorScheme.error,
                                        style = MaterialTheme.typography.bodySmall,
                                    )
                                }
                            }
                            Text(doc.status, style = MaterialTheme.typography.labelMedium)
                        }
                    }
                }
            }
        }
    }
}

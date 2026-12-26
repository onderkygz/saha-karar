package com.dijitalabi.sahakarar.ui.report

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.dijitalabi.sahakarar.data.EvaluationSummary
import com.dijitalabi.sahakarar.ui.theme.SahaTheme

/**
 * Seçili bulgu / plan-saha kartı (F3-C A4 güvenli modülerleştirme).
 * ui/report paketine taşındı; state'li orkestrasyon MainScreen'de kalır.
 */
@Composable
internal fun SelectedFindingsCard(state: EvaluationSummary?) {
    val c = SahaTheme.colors
    Card(
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = c.cardPrimary),
        border = BorderStroke(1.25.dp, c.borderStrong),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(
                text = "SEÇİLİ BULGU / PLAN-SAHA",
                fontWeight = FontWeight.Black,
                fontSize = 11.5.sp,
                letterSpacing = 0.8.sp,
                color = c.inkPrimary,
            )
            val first = state?.findings?.firstOrNull()
            if (first != null) {
                Text(
                    text = "${first.title} · Kat ${first.category}/${first.evidenceTier}",
                    fontSize = 12.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = c.inkPrimary,
                )
                Text(first.detail, fontSize = 11.5.sp, color = c.inkMuted)
            } else {
                Text(
                    text = "Henüz bulgu yok. Kanıt yüklenince burada görünür.",
                    fontSize = 11.5.sp,
                    color = c.inkMuted,
                )
            }
        }
    }
}

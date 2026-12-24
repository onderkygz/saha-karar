package com.dijitalabi.sahakarar.ui.main

import android.content.Intent
import android.graphics.Bitmap
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation3.runtime.NavKey
import com.dijitalabi.sahakarar.ui.theme.AcidAccent
import com.dijitalabi.sahakarar.ui.theme.DangerBg
import com.dijitalabi.sahakarar.ui.theme.DangerInk
import com.dijitalabi.sahakarar.ui.theme.Graphite
import com.dijitalabi.sahakarar.ui.theme.OkBg
import com.dijitalabi.sahakarar.ui.theme.OkInk
import com.dijitalabi.sahakarar.ui.theme.PureWhite
import com.dijitalabi.sahakarar.ui.theme.SlateBorder
import com.dijitalabi.sahakarar.ui.theme.SlateMuted
import com.dijitalabi.sahakarar.ui.theme.WarnBg
import com.dijitalabi.sahakarar.ui.theme.WarnInk
import java.io.ByteArrayOutputStream

@Composable
fun MainScreen(
    onItemClick: (NavKey) -> Unit = {},
    viewModel: MainScreenViewModel = viewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    val context = LocalContext.current

    val cameraLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.TakePicturePreview(),
    ) { bitmap: Bitmap? ->
        if (bitmap != null) {
            val out = ByteArrayOutputStream()
            bitmap.compress(Bitmap.CompressFormat.JPEG, 85, out)
            viewModel.analyzeCapturedPhoto(out.toByteArray(), photoType = "pano")
        }
    }

    val galleryLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent(),
    ) { uri ->
        if (uri != null) {
            val bytes = context.contentResolver.openInputStream(uri)?.use { it.readBytes() }
            if (bytes != null && bytes.isNotEmpty()) {
                viewModel.analyzeCapturedPhoto(bytes, photoType = "pano")
            }
        }
    }

    fun shareReport(markdown: String) {
        if (markdown.isBlank()) return
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_SUBJECT, "Saha Karar Teknik Karar Destek Raporu")
            putExtra(Intent.EXTRA_TEXT, markdown)
        }
        context.startActivity(Intent.createChooser(intent, "Raporu Paylaş"))
    }

    BoxWithConstraints(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .safeDrawingPadding(),
    ) {
        val isTablet = maxWidth >= 600.dp

        Column(modifier = Modifier.fillMaxSize()) {
            SahaTopBar(
                isTablet = isTablet,
                healthText = state.healthText,
                sessionId = state.sessionId,
            )

            if (state.isBusy) {
                LinearProgressIndicator(
                    modifier = Modifier.fillMaxWidth(),
                    color = AcidAccent,
                    trackColor = Graphite,
                )
            }

            if (isTablet) {
                // TABLET DENEYİMİ: Yatay 2 Sütunlu Stylus Plan-Saha Çizim Masası + Canlı Karar Paneli
                Row(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(14.dp),
                    horizontalArrangement = Arrangement.spacedBy(14.dp),
                ) {
                    TabletPlanCanvasPane(
                        strokes = state.planStrokes,
                        onStrokeFinished = viewModel::addPlanStroke,
                        onUndo = viewModel::undoPlanStroke,
                        onClear = viewModel::clearPlanStrokes,
                        modifier = Modifier
                            .weight(1.25f)
                            .fillMaxHeight(),
                    )
                    InspectionControlColumn(
                        state = state,
                        isTablet = true,
                        onAddressChange = viewModel::updateAddress,
                        onSelectRole = viewModel::selectRole,
                        onSelectTargetLang = viewModel::selectTargetLang,
                        onStartSession = { viewModel.startSession(isTablet = true) },
                        onCameraCapture = { cameraLauncher.launch(null) },
                        onPickGallery = { galleryLauncher.launch("image/*") },
                        onEarthChange = viewModel::updateEarthOhm,
                        onMegerChange = viewModel::updateMeger,
                        onSubmitK1 = viewModel::submitK1Measurements,
                        onGenerateReport = viewModel::generateModBReport,
                        onShareReport = { shareReport(state.reportMarkdown) },
                        modifier = Modifier
                            .weight(0.95f)
                            .fillMaxHeight(),
                    )
                }
            } else {
                // TELEFON DENEYİMİ: Tek Elde Saha Çekimi, Hızlı K1 ve Paylaşım
                InspectionControlColumn(
                    state = state,
                    isTablet = false,
                    onAddressChange = viewModel::updateAddress,
                    onSelectRole = viewModel::selectRole,
                    onSelectTargetLang = viewModel::selectTargetLang,
                    onStartSession = { viewModel.startSession(isTablet = false) },
                    onCameraCapture = { cameraLauncher.launch(null) },
                    onPickGallery = { galleryLauncher.launch("image/*") },
                    onEarthChange = viewModel::updateEarthOhm,
                    onMegerChange = viewModel::updateMeger,
                    onSubmitK1 = viewModel::submitK1Measurements,
                    onGenerateReport = viewModel::generateModBReport,
                    onShareReport = { shareReport(state.reportMarkdown) },
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(12.dp),
                )
            }
        }
    }
}

@Composable
private fun SahaTopBar(
    isTablet: Boolean,
    healthText: String,
    sessionId: String?,
) {
    Surface(color = Graphite, contentColor = PureWhite) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .border(0.dp, Color.Transparent)
                .padding(horizontal = 16.dp, vertical = 12.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column {
                    Text(
                        text = if (isTablet) "Saha Karar Tablet · Plan-Saha Masası" else "Saha Karar Mobil",
                        fontWeight = FontWeight.Bold,
                        fontSize = 17.sp,
                        color = PureWhite,
                    )
                    Text(
                        text = healthText,
                        fontSize = 12.sp,
                        color = Color(0xFFCBD5E1),
                    )
                }
                Surface(
                    color = AcidAccent,
                    shape = RoundedCornerShape(999.dp),
                ) {
                    Text(
                        text = sessionId ?: "Oturum yok",
                        color = Graphite,
                        fontWeight = FontWeight.Bold,
                        fontSize = 11.sp,
                        modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
                    )
                }
            }
        }
    }
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .height(2.dp)
            .background(AcidAccent),
    )
}

@Composable
private fun TabletPlanCanvasPane(
    strokes: List<List<Offset>>,
    onStrokeFinished: (List<Offset>) -> Unit,
    onUndo: () -> Unit,
    onClear: () -> Unit,
    modifier: Modifier = Modifier,
) {
    var activeStroke by remember { mutableStateOf<List<Offset>>(emptyList()) }

    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(containerColor = PureWhite),
        border = BorderStroke(1.dp, SlateBorder),
    ) {
        Column(modifier = Modifier.fillMaxSize().padding(14.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column {
                    Text("Plan-Saha Stylus Çizim Masası", fontWeight = FontWeight.Bold, fontSize = 15.sp)
                    Text("Ölçek tanımsız · Serbest işaretleme ve teyit katmanı", fontSize = 12.sp, color = SlateMuted)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = onUndo, enabled = strokes.isNotEmpty()) {
                        Text("Geri Al (${strokes.size})")
                    }
                    OutlinedButton(onClick = onClear, enabled = strokes.isNotEmpty()) {
                        Text("Temizle")
                    }
                }
            }

            Spacer(Modifier.height(10.dp))

            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color(0xFFFAFCFD), RoundedCornerShape(10.dp))
                    .border(1.5.dp, Graphite, RoundedCornerShape(10.dp))
                    .pointerInput(Unit) {
                        detectDragGestures(
                            onDragStart = { offset -> activeStroke = listOf(offset) },
                            onDrag = { change, _ ->
                                change.consume()
                                activeStroke = activeStroke + change.position
                            },
                            onDragEnd = {
                                onStrokeFinished(activeStroke)
                                activeStroke = emptyList()
                            },
                            onDragCancel = { activeStroke = emptyList() },
                        )
                    },
            ) {
                Canvas(modifier = Modifier.fillMaxSize()) {
                    // Kat planı temel oda bölmeleri
                    val pad = 32f
                    val midX = size.width * 0.44f
                    val midY = size.height * 0.52f
                    drawLine(Graphite, Offset(midX, pad), Offset(midX, size.height - pad), strokeWidth = 5f)
                    drawLine(Graphite, Offset(pad, midY), Offset(size.width - pad, midY), strokeWidth = 5f)

                    fun drawStrokePath(points: List<Offset>, color: Color) {
                        if (points.size < 2) return
                        val path = Path().apply {
                            moveTo(points.first().x, points.first().y)
                            points.drop(1).forEach { pt -> lineTo(pt.x, pt.y) }
                        }
                        drawPath(path, color = color, style = Stroke(width = 6f, cap = StrokeCap.Round))
                    }

                    strokes.forEach { drawStrokePath(it, Graphite) }
                    drawStrokePath(activeStroke, DangerInk)
                }
                Text(
                    text = "HOL / PANO",
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    color = SlateMuted,
                    modifier = Modifier.align(Alignment.TopStart).padding(12.dp),
                )
                Text(
                    text = "MUTFAK / PRİZ GRUBU",
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    color = SlateMuted,
                    modifier = Modifier.align(Alignment.TopEnd).padding(12.dp),
                )
                Text(
                    text = "Ölçek tanımsız · Kalem veya parmakla çizin",
                    fontSize = 11.sp,
                    color = SlateMuted,
                    modifier = Modifier.align(Alignment.BottomEnd).padding(10.dp),
                )
            }
        }
    }
}

@Composable
private fun InspectionControlColumn(
    state: SahaUiState,
    isTablet: Boolean,
    onAddressChange: (String) -> Unit,
    onSelectRole: (String) -> Unit,
    onSelectTargetLang: (String) -> Unit,
    onStartSession: () -> Unit,
    onCameraCapture: () -> Unit,
    onPickGallery: () -> Unit,
    onEarthChange: (String) -> Unit,
    onMegerChange: (String) -> Unit,
    onSubmitK1: () -> Unit,
    onGenerateReport: () -> Unit,
    onShareReport: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Column(
        modifier = modifier.verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        // Durum Şeridi
        Surface(
            color = WarnBg,
            shape = RoundedCornerShape(10.dp),
            border = BorderStroke(1.dp, Color(0xFFFDE68A)),
        ) {
            Text(
                text = state.statusMessage,
                color = WarnInk,
                fontSize = 13.sp,
                fontWeight = FontWeight.Medium,
                modifier = Modifier.fillMaxWidth().padding(12.dp),
            )
        }

        // 1. Oturum & Üye Rolü
        Card(
            colors = CardDefaults.cardColors(containerColor = PureWhite),
            border = BorderStroke(1.dp, SlateBorder),
        ) {
            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("1. Oturum ve Üye Rolü", fontWeight = FontWeight.Bold, fontSize = 15.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("eksper" to "Eksper", "alici" to "Alıcı", "emlakci" to "Emlakçı").forEach { (key, label) ->
                        FilterChip(
                            selected = state.userRole == key,
                            onClick = { onSelectRole(key) },
                            label = { Text(label) },
                        )
                    }
                }
                OutlinedTextField(
                    value = state.address,
                    onValueChange = onAddressChange,
                    label = { Text("Yapı / Daire Adresi") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                Button(
                    onClick = onStartSession,
                    enabled = !state.isBusy,
                    colors = ButtonDefaults.buttonColors(containerColor = AcidAccent, contentColor = Graphite),
                    modifier = Modifier.fillMaxWidth().height(48.dp),
                ) {
                    Text(
                        text = if (state.sessionId == null) "Canlı Oracle Oturumu Başlat" else "Yeni Oturum Başlat (${state.sessionId})",
                        fontWeight = FontWeight.Bold,
                    )
                }
            }
        }

        // 2. Kamera / Galeri Canlı AI Analizi
        Card(
            colors = CardDefaults.cardColors(containerColor = PureWhite),
            border = BorderStroke(1.dp, SlateBorder),
        ) {
            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("2. Canlı Fotoğraf Analizi (K2 Vision)", fontWeight = FontWeight.Bold, fontSize = 15.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                    Button(
                        onClick = onCameraCapture,
                        enabled = state.sessionId != null && !state.isBusy,
                        colors = ButtonDefaults.buttonColors(containerColor = AcidAccent, contentColor = Graphite),
                        modifier = Modifier.weight(1f).height(48.dp),
                    ) {
                        Text("Kamera Çek", fontWeight = FontWeight.Bold)
                    }
                    OutlinedButton(
                        onClick = onPickGallery,
                        enabled = state.sessionId != null && !state.isBusy,
                        modifier = Modifier.weight(1f).height(48.dp),
                    ) {
                        Text("Galeriden Seç")
                    }
                }
                if (state.visionModel != null) {
                    Text(
                        text = "Model: ${state.visionModel} · SHA-256: ${state.lastPhotoSha256?.take(14).orEmpty()}...",
                        fontSize = 12.sp,
                        color = SlateMuted,
                    )
                }
            }
        }

        // 3. K1 Cihaz Ölçümleri & Deterministik Karar
        Card(
            colors = CardDefaults.cardColors(containerColor = PureWhite),
            border = BorderStroke(1.dp, SlateBorder),
        ) {
            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("3. K1 Cihaz Ölçümleri ve Karar", fontWeight = FontWeight.Bold, fontSize = 15.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = state.earthOhmInput,
                        onValueChange = onEarthChange,
                        label = { Text("Topraklama (Ω)") },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                    OutlinedTextField(
                        value = state.megerInput,
                        onValueChange = onMegerChange,
                        label = { Text("Meger (MΩ)") },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                }
                Button(
                    onClick = onSubmitK1,
                    enabled = state.sessionId != null && !state.isBusy,
                    colors = ButtonDefaults.buttonColors(containerColor = Graphite, contentColor = PureWhite),
                    modifier = Modifier.fillMaxWidth().height(48.dp),
                ) {
                    Text("K1 Ölçümlerini Değerlendir")
                }

                state.evaluation?.let { ev ->
                    val bg = if (ev.k1Complete) OkBg else DangerBg
                    val ink = if (ev.k1Complete) OkInk else DangerInk
                    Surface(color = bg, shape = RoundedCornerShape(8.dp)) {
                        Column(modifier = Modifier.fillMaxWidth().padding(10.dp)) {
                            Text(
                                text = "${ev.decisionCode} · ${ev.statusLabel} (Skor: ${ev.score ?: "-"} / 100)",
                                color = ink,
                                fontWeight = FontWeight.Bold,
                                fontSize = 13.5.sp,
                            )
                            if (ev.missingK1.isNotEmpty()) {
                                Text(
                                    text = "Eksik K1: ${ev.missingK1.joinToString(", ")}",
                                    color = ink,
                                    fontSize = 12.sp,
                                )
                            }
                            ev.findings.forEach { f ->
                                Text(
                                    text = "• [Kat ${f.category}/${f.evidenceTier}] ${f.title}",
                                    color = Graphite,
                                    fontSize = 12.5.sp,
                                    modifier = Modifier.padding(top = 4.dp),
                                )
                            }
                        }
                    }
                }
            }
        }

        // 4. Mod B 3 Dilde Rapor & Paylaşım
        Card(
            colors = CardDefaults.cardColors(containerColor = PureWhite),
            border = BorderStroke(1.dp, SlateBorder),
        ) {
            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("4. Kök Karakter Raporu (Mod B)", fontWeight = FontWeight.Bold, fontSize = 15.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("alici" to "Alıcı", "eksper" to "Eksper", "emlakci" to "Emlakçı").forEach { (key, label) ->
                        FilterChip(
                            selected = state.targetLang == key,
                            onClick = { onSelectTargetLang(key) },
                            label = { Text(label) },
                        )
                    }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(
                        onClick = onGenerateReport,
                        enabled = state.sessionId != null && !state.isBusy,
                        colors = ButtonDefaults.buttonColors(containerColor = AcidAccent, contentColor = Graphite),
                        modifier = Modifier.weight(1f).height(48.dp),
                    ) {
                        Text("Rapor Üret (${state.reportLevel})", fontWeight = FontWeight.Bold)
                    }
                    OutlinedButton(
                        onClick = onShareReport,
                        enabled = state.reportMarkdown.isNotBlank(),
                        modifier = Modifier.height(48.dp),
                    ) {
                        Text("Paylaş")
                    }
                }
                if (state.reportMarkdown.isNotBlank()) {
                    Text(
                        text = state.reportMarkdown,
                        fontSize = 12.5.sp,
                        color = Graphite,
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(Color(0xFFF8FAFC), RoundedCornerShape(8.dp))
                            .padding(10.dp),
                    )
                }
            }
        }

        if (!isTablet) {
            Spacer(Modifier.height(16.dp))
        }
    }
}

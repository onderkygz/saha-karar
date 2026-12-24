package com.dijitalabi.sahakarar.ui.main

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.location.Location
import android.location.LocationManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.ImageProxy
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation3.runtime.NavKey
import com.dijitalabi.sahakarar.data.EvaluationSummary
import com.dijitalabi.sahakarar.ui.theme.PaletteBrass
import com.dijitalabi.sahakarar.ui.theme.PaletteObsidian
import com.dijitalabi.sahakarar.ui.theme.PaletteParchment
import com.dijitalabi.sahakarar.ui.theme.SahaTheme
import java.io.ByteArrayOutputStream

private val photoTypeOptions = listOf(
    "pano" to "Pano",
    "priz" to "Priz",
    "sayac_kofre" to "Sayaç",
    "banyo_islak_hacim" to "Islak",
    "asma_tavan_buat" to "Buat",
    "endustriyel_pano_kompanzasyon" to "Endüstriyel",
)

private val earthingOptions = listOf(
    "TT" to "TT",
    "TN-S" to "TN-S",
    "TN-C-S" to "TN-C-S",
    "IT" to "IT",
)

private val phaseOptions = listOf(
    "1F_230V" to "1F 230V",
    "3F_400V" to "3F 400V",
)

private val rcdOptions = listOf(
    "" to "Ölçülmedi",
    "pass" to "RCD Geçti",
    "fail" to "RCD Kaldı",
)

private fun photoTypeLabel(value: String): String = when (value) {
    "priz" -> "Priz / Anahtar"
    "sayac_kofre" -> "Sayaç / Kofre"
    "banyo_islak_hacim" -> "Banyo / Islak Hacim"
    "asma_tavan_buat" -> "Asma Tavan / Buat"
    "endustriyel_pano_kompanzasyon" -> "Endüstriyel Pano"
    else -> "Sigorta Panosu"
}

private val DeckShape = RoundedCornerShape(10.dp)
private val KeyShape = RoundedCornerShape(8.dp)

@Composable
private fun sahaChipColors() = FilterChipDefaults.filterChipColors(
    containerColor = SahaTheme.colors.chipBg,
    labelColor = SahaTheme.colors.chipInk,
    selectedContainerColor = SahaTheme.colors.chipSelectedBg,
    selectedLabelColor = SahaTheme.colors.chipSelectedInk,
    disabledContainerColor = SahaTheme.colors.btnDisabledBg,
    disabledLabelColor = SahaTheme.colors.btnDisabledInk,
)

@Composable
private fun sahaChipBorder(selected: Boolean) = BorderStroke(
    width = if (selected) 1.5.dp else 1.dp,
    color = if (selected) SahaTheme.colors.chipSelectedBorder else SahaTheme.colors.chipBorder,
)

@Composable
private fun sahaTextFieldColors() = OutlinedTextFieldDefaults.colors(
    focusedTextColor = SahaTheme.colors.inkPrimary,
    unfocusedTextColor = SahaTheme.colors.inkPrimary,
    focusedContainerColor = SahaTheme.colors.recessedWell,
    unfocusedContainerColor = SahaTheme.colors.recessedWell,
    focusedBorderColor = SahaTheme.colors.accent,
    unfocusedBorderColor = SahaTheme.colors.borderSoft,
    focusedLabelColor = SahaTheme.colors.inkPrimary,
    unfocusedLabelColor = SahaTheme.colors.inkMuted,
    cursorColor = SahaTheme.colors.accent,
)

@Composable
private fun sahaAccentButtonColors() = ButtonDefaults.buttonColors(
    containerColor = SahaTheme.colors.accent,
    contentColor = SahaTheme.colors.onAccent,
    disabledContainerColor = SahaTheme.colors.btnDisabledBg,
    disabledContentColor = SahaTheme.colors.btnDisabledInk,
)

@Composable
private fun sahaSecondaryButtonColors() = ButtonDefaults.buttonColors(
    containerColor = SahaTheme.colors.darkBtnBg,
    contentColor = SahaTheme.colors.darkBtnInk,
    disabledContainerColor = SahaTheme.colors.btnDisabledBg,
    disabledContentColor = SahaTheme.colors.btnDisabledInk,
)

@Composable
private fun sahaOutlinedButtonColors() = ButtonDefaults.outlinedButtonColors(
    containerColor = SahaTheme.colors.recessedWell,
    contentColor = SahaTheme.colors.inkPrimary,
    disabledContainerColor = SahaTheme.colors.btnDisabledBg,
    disabledContentColor = SahaTheme.colors.btnDisabledInk,
)

@Composable
private fun sahaOutlinedBorder(enabled: Boolean) = BorderStroke(
    width = 1.25.dp,
    color = if (enabled) SahaTheme.colors.borderStrong else SahaTheme.colors.btnDisabledBorder,
)

@Composable
private fun HardwareRulerStrip(
    color: Color,
    majorCount: Int = 12,
    modifier: Modifier = Modifier,
) {
    Canvas(modifier = modifier.height(8.dp)) {
        val totalTicks = majorCount * 2
        val gap = if (totalTicks > 0) size.width / totalTicks else size.width
        for (i in 0..totalTicks) {
            val x = i * gap
            val isMajor = i % 4 == 0
            val tickH = if (isMajor) size.height else size.height * 0.5f
            drawLine(
                color = color,
                start = Offset(x, size.height),
                end = Offset(x, size.height - tickH),
                strokeWidth = if (isMajor) 2f else 1.2f,
            )
        }
    }
}

@Composable
private fun MetricTickBar(
    valueText: String,
    maxScale: Float,
    unitLabel: String,
    title: String,
    modifier: Modifier = Modifier,
) {
    val c = SahaTheme.colors
    val parsed = valueText.trim().replace(",", ".").toFloatOrNull()
    val ratio = if (parsed != null && parsed >= 0f && maxScale > 0f) {
        (parsed / maxScale).coerceIn(0f, 1f)
    } else {
        0f
    }

    Column(
        modifier = modifier
            .clip(KeyShape)
            .background(c.recessedWell)
            .border(1.25.dp, c.borderSoft, KeyShape)
            .padding(horizontal = 9.dp, vertical = 7.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        Text(
            text = title,
            fontSize = 10.5.sp,
            fontWeight = FontWeight.Bold,
            color = c.inkMuted,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
        HardwareRulerStrip(
            color = c.borderSoft,
            majorCount = 8,
            modifier = Modifier.fillMaxWidth(),
        )
        Canvas(modifier = Modifier.fillMaxWidth().height(8.dp)) {
            drawRoundRect(
                color = c.tickInactive,
                size = size,
                cornerRadius = CornerRadius(3f, 3f),
            )
            if (ratio > 0f) {
                drawRoundRect(
                    color = c.tickActive,
                    size = Size(width = size.width * ratio, height = size.height),
                    cornerRadius = CornerRadius(3f, 3f),
                )
            }
        }
        Text(
            text = if (parsed != null) "$valueText $unitLabel" else "- - -",
            fontSize = 13.sp,
            fontFamily = FontFamily.Monospace,
            fontWeight = FontWeight.Bold,
            color = c.inkPrimary,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
    }
}

class CameraState {
    var imageCapture: ImageCapture? = null
    var isBound: Boolean = false
}

@Composable
fun rememberCameraState(): CameraState = remember { CameraState() }

@Composable
fun CameraPreviewBox(
    cameraState: CameraState,
    hasCameraPermission: Boolean,
    onRequestPermission: () -> Unit,
    onCameraError: (String) -> Unit,
    modifier: Modifier = Modifier,
) {
    val c = SahaTheme.colors
    val context = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current
    var cameraStatusText by remember { mutableStateOf("Kamera başlatılıyor...") }

    if (!hasCameraPermission) {
        Box(
            modifier = modifier
                .fillMaxWidth()
                .height(172.dp)
                .clip(KeyShape)
                .background(PaletteObsidian)
                .border(1.5.dp, c.displayBorder, KeyShape)
                .padding(14.dp),
            contentAlignment = Alignment.Center,
        ) {
            Column(
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text(
                    text = "Canlı CameraX önizleme için kamera izni gerekli",
                    fontSize = 12.sp,
                    color = PaletteParchment,
                    fontWeight = FontWeight.Medium,
                )
                OutlinedButton(
                    onClick = onRequestPermission,
                    shape = KeyShape,
                    border = BorderStroke(1.25.dp, PaletteBrass),
                    colors = ButtonDefaults.outlinedButtonColors(
                        containerColor = c.displayScreen,
                        contentColor = PaletteBrass,
                    ),
                    contentPadding = PaddingValues(horizontal = 14.dp, vertical = 6.dp),
                ) {
                    Text(
                        text = "Kamera İznini Aç",
                        color = PaletteBrass,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        softWrap = false,
                    )
                }
            }
        }
        return
    }

    val previewView = remember {
        PreviewView(context).apply {
            scaleType = PreviewView.ScaleType.FILL_CENTER
            implementationMode = PreviewView.ImplementationMode.COMPATIBLE
        }
    }

    DisposableEffect(lifecycleOwner, previewView) {
        val cameraProviderFuture = ProcessCameraProvider.getInstance(context)
        val executor = ContextCompat.getMainExecutor(context)
        var provider: ProcessCameraProvider? = null

        cameraProviderFuture.addListener(
            {
                runCatching {
                    val cp = cameraProviderFuture.get()
                    provider = cp
                    val preview = Preview.Builder().build().also {
                        it.surfaceProvider = previewView.surfaceProvider
                    }
                    val capture = ImageCapture.Builder()
                        .setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY)
                        .build()
                    cp.unbindAll()
                    val selector = when {
                        cp.hasCamera(CameraSelector.DEFAULT_BACK_CAMERA) -> CameraSelector.DEFAULT_BACK_CAMERA
                        cp.hasCamera(CameraSelector.DEFAULT_FRONT_CAMERA) -> CameraSelector.DEFAULT_FRONT_CAMERA
                        else -> throw IllegalStateException("Cihazda erişilebilir kamera bulunamadı.")
                    }
                    cp.bindToLifecycle(lifecycleOwner, selector, preview, capture)
                    cameraState.imageCapture = capture
                    cameraState.isBound = true
                    cameraStatusText = "Canlı CameraX hazır"
                }.onFailure { err ->
                    cameraState.imageCapture = null
                    cameraState.isBound = false
                    val msg = err.message ?: "Kamera başlatılamadı"
                    cameraStatusText = msg
                    onCameraError(msg)
                }
            },
            executor,
        )

        onDispose {
            runCatching { provider?.unbindAll() }
            cameraState.imageCapture = null
            cameraState.isBound = false
        }
    }

    Box(
        modifier = modifier
            .fillMaxWidth()
            .height(172.dp)
            .clip(KeyShape)
            .background(PaletteObsidian)
            .border(1.5.dp, c.displayBorder, KeyShape),
    ) {
        AndroidView(
            factory = { previewView },
            modifier = Modifier.fillMaxSize(),
        )
        Surface(
            color = PaletteObsidian.copy(alpha = 0.88f),
            shape = RoundedCornerShape(6.dp),
            border = BorderStroke(1.dp, PaletteBrass),
            modifier = Modifier
                .align(Alignment.TopStart)
                .padding(8.dp),
        ) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(5.dp),
                modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
            ) {
                Box(
                    modifier = Modifier
                        .size(6.dp)
                        .clip(CircleShape)
                        .background(PaletteBrass),
                )
                Text(
                    text = cameraStatusText,
                    fontSize = 10.sp,
                    color = PaletteParchment,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}

private fun captureWithCameraX(
    context: Context,
    cameraState: CameraState,
    onCaptured: (ByteArray) -> Unit,
    onFallbackSystemCamera: () -> Unit,
    onError: (String) -> Unit,
) {
    val capture = cameraState.imageCapture
    if (capture == null || !cameraState.isBound) {
        onFallbackSystemCamera()
        return
    }
    val executor = ContextCompat.getMainExecutor(context)
    capture.takePicture(
        executor,
        object : ImageCapture.OnImageCapturedCallback() {
            override fun onCaptureSuccess(image: ImageProxy) {
                try {
                    val bytes = imageProxyToJpegBytes(image)
                    if (bytes != null && bytes.isNotEmpty()) {
                        onCaptured(bytes)
                    } else {
                        onError("Fotoğraf verisi okunamadı.")
                    }
                } finally {
                    image.close()
                }
            }

            override fun onError(exception: ImageCaptureException) {
                onError("Çekim hatası: ${exception.message ?: "bilinmiyor"}")
            }
        },
    )
}

private fun imageProxyToJpegBytes(image: ImageProxy): ByteArray? {
    val plane = image.planes.firstOrNull() ?: return null
    val buffer = plane.buffer
    val bytes = ByteArray(buffer.remaining())
    buffer.get(bytes)
    return bytes
}

@SuppressLint("MissingPermission")
private fun readLastKnownLocation(context: Context): Location? {
    val lm = context.getSystemService(Context.LOCATION_SERVICE) as? LocationManager ?: return null
    val providers = listOf(
        LocationManager.GPS_PROVIDER,
        LocationManager.NETWORK_PROVIDER,
        LocationManager.PASSIVE_PROVIDER,
    )
    var best: Location? = null
    for (p in providers) {
        val loc = runCatching { lm.getLastKnownLocation(p) }.getOrNull() ?: continue
        if (best == null || loc.accuracy < best.accuracy) {
            best = loc
        }
    }
    return best
}

@Composable
fun MainScreen(
    onItemClick: (NavKey) -> Unit = {},
    isDarkMode: Boolean = false,
    onToggleDarkMode: () -> Unit = {},
    viewModel: MainScreenViewModel = viewModel(),
) {
    val c = SahaTheme.colors
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    val context = LocalContext.current
    val cameraState = rememberCameraState()
    val haptic = LocalHapticFeedback.current

    var hasCameraPermission by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
                PackageManager.PERMISSION_GRANTED,
        )
    }

    var hasLocationPermission by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) ==
                PackageManager.PERMISSION_GRANTED ||
                ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) ==
                PackageManager.PERMISSION_GRANTED,
        )
    }

    val cameraPermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission(),
    ) { granted ->
        hasCameraPermission = granted
        if (!granted) {
            viewModel.updateStatus("Kamera izni verilmedi. Galeri ile kanıt yükleyebilirsiniz.")
        }
    }

    fun fetchGpsNow() {
        val loc = readLastKnownLocation(context)
        if (loc != null) {
            viewModel.updateGps(loc.latitude, loc.longitude, loc.accuracy)
        } else {
            viewModel.updateStatus("GPS sinyali bekleniyor (emülatörde konum gönderin veya açık alanda deneyin).")
        }
    }

    val locationPermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestMultiplePermissions(),
    ) { results ->
        val granted = results[Manifest.permission.ACCESS_FINE_LOCATION] == true ||
            results[Manifest.permission.ACCESS_COARSE_LOCATION] == true
        hasLocationPermission = granted
        if (granted) {
            fetchGpsNow()
        } else {
            viewModel.updateStatus("Konum izni reddedildi. Strict modda konum doğrulaması gerekir.")
        }
    }

    val systemCameraLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.TakePicturePreview(),
    ) { bitmap: Bitmap? ->
        if (bitmap != null) {
            val out = ByteArrayOutputStream()
            bitmap.compress(Bitmap.CompressFormat.JPEG, 88, out)
            viewModel.analyzeCapturedPhoto(out.toByteArray(), photoType = viewModel.uiState.value.photoType)
        }
    }

    val galleryLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent(),
    ) { uri ->
        if (uri != null) {
            val bytes = context.contentResolver.openInputStream(uri)?.use { it.readBytes() }
            if (bytes != null && bytes.isNotEmpty()) {
                viewModel.analyzeCapturedPhoto(bytes, photoType = viewModel.uiState.value.photoType)
            }
        }
    }

    val planLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocument(),
    ) { uri ->
        if (uri != null) {
            val bytes = context.contentResolver.openInputStream(uri)?.use { it.readBytes() }
            if (bytes != null && bytes.isNotEmpty()) {
                viewModel.loadLocalPlan(uri.lastPathSegment ?: uri.toString(), bytes)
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

    fun tap() {
        haptic.performHapticFeedback(HapticFeedbackType.LongPress)
    }

    fun handleShortcut(action: String) {
        tap()
        when (action) {
            "pano", "priz", "termal", "sayac", "buat", "endustriyel" -> {
                val value = when (action) {
                    "priz" -> "priz"
                    "termal" -> "banyo_islak_hacim"
                    "sayac" -> "sayac_kofre"
                    "buat" -> "asma_tavan_buat"
                    "endustriyel" -> "endustriyel_pano_kompanzasyon"
                    else -> "pano"
                }
                viewModel.selectPhotoType(value)
            }
            "measure" -> viewModel.updateStatus("K1 ölçümlerini girip değerlendirin. K1 eksikse GÜVENLİ üretilmez.")
            "plan", "verify-plan" -> viewModel.updateStatus("Plan-Saha farkı otomatik uygunluk üretmez; insan teyidi esastır.")
            "gps" -> {
                if (hasLocationPermission) fetchGpsNow()
                else locationPermissionLauncher.launch(
                    arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION),
                )
            }
            "new" -> viewModel.startSession(isTablet = false)
            "ai" -> galleryLauncher.launch("image/*")
            "report" -> viewModel.generateModBReport()
            else -> viewModel.updateStatus("Saha komutu alındı.")
        }
    }

    fun requestGps() {
        tap()
        if (hasLocationPermission) {
            fetchGpsNow()
        } else {
            locationPermissionLauncher.launch(
                arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION),
            )
        }
    }

    fun triggerCapture() {
        tap()
        if (!hasCameraPermission) {
            cameraPermissionLauncher.launch(Manifest.permission.CAMERA)
            return
        }
        captureWithCameraX(
            context = context,
            cameraState = cameraState,
            onCaptured = { bytes -> viewModel.analyzeCapturedPhoto(bytes, photoType = state.photoType) },
            onFallbackSystemCamera = { systemCameraLauncher.launch(null) },
            onError = { msg -> viewModel.updateStatus(msg) },
        )
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(c.background)
            .safeDrawingPadding(),
    ) {
        // Üst Cihaz Şeridi (Konsept 2 + Konsept 3 Tema Anahtarı)
        TopInstrumentBar(
            state = state,
            isDarkMode = isDarkMode,
            onToggleDarkMode = {
                tap()
                onToggleDarkMode()
            },
        )

        if (state.isBusy) {
            LinearProgressIndicator(
                modifier = Modifier.fillMaxWidth().height(3.dp),
                color = c.accent,
                trackColor = c.displayScreen,
            )
        }

        BoxWithConstraints(modifier = Modifier.fillMaxSize()) {
            val isTablet = maxWidth >= 600.dp

            if (isTablet) {
                Row(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(12.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    TabletPlanCanvasPane(
                        strokes = state.planStrokes,
                        planBytes = state.planBytes,
                        onStrokeFinished = viewModel::addPlanStroke,
                        onUndo = viewModel::undoPlanStroke,
                        onClear = viewModel::clearPlanStrokes,
                        onPickPlan = { planLauncher.launch(arrayOf("image/*")) },
                        modifier = Modifier
                            .weight(1.08f)
                            .fillMaxHeight(),
                    )
                    Column(
                        modifier = Modifier
                            .weight(1.0f)
                            .fillMaxHeight()
                            .verticalScroll(rememberScrollState()),
                        verticalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        InstrumentReadoutDisplay(state = state)
                        SessionCard(
                            state = state,
                            onAddressChange = viewModel::updateAddress,
                            onSelectRole = viewModel::selectRole,
                            onSelectEarthing = viewModel::selectEarthingSystem,
                            onSelectPhase = viewModel::selectSupplyPhase,
                            onRequestGps = ::requestGps,
                            onStartSession = { viewModel.startSession(isTablet = true) },
                        )
                        SelectedFindingsCard(state = state.evaluation)
                        PhotoCard(
                            state = state,
                            cameraState = cameraState,
                            hasCameraPermission = hasCameraPermission,
                            onRequestCameraPermission = { cameraPermissionLauncher.launch(Manifest.permission.CAMERA) },
                            onCameraError = viewModel::updateStatus,
                            onCapturePhoto = ::triggerCapture,
                            onPickGallery = { galleryLauncher.launch("image/*") },
                            onSelectPhotoType = viewModel::selectPhotoType,
                            onPlanUpload = { planLauncher.launch(arrayOf("image/*")) },
                        )
                        K1Card(
                            state = state,
                            onEarthChange = viewModel::updateEarthOhm,
                            onMegerChange = viewModel::updateMeger,
                            onSelectRcd = viewModel::selectRcdResult,
                            onSubmitK1 = viewModel::submitK1Measurements,
                        )
                        ReportCard(
                            state = state,
                            onSelectTargetLang = viewModel::selectTargetLang,
                            onGenerateReport = viewModel::generateModBReport,
                            onShareReport = { shareReport(state.reportMarkdown) },
                        )
                        Spacer(Modifier.height(6.dp))
                    }
                }
            } else {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .verticalScroll(rememberScrollState())
                        .padding(horizontal = 12.dp, vertical = 10.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    InstrumentReadoutDisplay(state = state)
                    SessionCard(
                        state = state,
                        onAddressChange = viewModel::updateAddress,
                        onSelectRole = viewModel::selectRole,
                        onSelectEarthing = viewModel::selectEarthingSystem,
                        onSelectPhase = viewModel::selectSupplyPhase,
                        onRequestGps = ::requestGps,
                        onStartSession = { viewModel.startSession(isTablet = false) },
                    )
                    ActionPadGrid(
                        activePhotoType = state.photoType,
                        hasGps = state.gpsLatitude != null,
                        onShortcut = ::handleShortcut,
                    )
                    K1Card(
                        state = state,
                        onEarthChange = viewModel::updateEarthOhm,
                        onMegerChange = viewModel::updateMeger,
                        onSelectRcd = viewModel::selectRcdResult,
                        onSubmitK1 = viewModel::submitK1Measurements,
                    )
                    PhotoCard(
                        state = state,
                        cameraState = cameraState,
                        hasCameraPermission = hasCameraPermission,
                        onRequestCameraPermission = { cameraPermissionLauncher.launch(Manifest.permission.CAMERA) },
                        onCameraError = viewModel::updateStatus,
                        onCapturePhoto = ::triggerCapture,
                        onPickGallery = { galleryLauncher.launch("image/*") },
                        onSelectPhotoType = viewModel::selectPhotoType,
                        onPlanUpload = { planLauncher.launch(arrayOf("image/*")) },
                    )
                    ReportCard(
                        state = state,
                        onSelectTargetLang = viewModel::selectTargetLang,
                        onGenerateReport = viewModel::generateModBReport,
                        onShareReport = { shareReport(state.reportMarkdown) },
                    )
                    Spacer(Modifier.height(8.dp))
                }
            }
        }
    }
}

@Composable
private fun TopInstrumentBar(
    state: SahaUiState,
    isDarkMode: Boolean,
    onToggleDarkMode: () -> Unit,
) {
    val c = SahaTheme.colors
    Surface(
        color = c.cardPrimary,
        border = BorderStroke(1.dp, c.borderStrong),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 9.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Box(
                modifier = Modifier
                    .size(10.dp)
                    .clip(CircleShape)
                    .background(if (state.sessionId != null) c.ledActive else c.accent)
                    .border(1.dp, c.inkPrimary, CircleShape),
            )
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = "SAHA KARAR",
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Black,
                    letterSpacing = 1.2.sp,
                    color = c.inkPrimary,
                    maxLines = 1,
                )
                Text(
                    text = state.healthText,
                    fontSize = 10.sp,
                    color = c.inkMuted,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            OutlinedButton(
                onClick = onToggleDarkMode,
                shape = RoundedCornerShape(999.dp),
                colors = ButtonDefaults.outlinedButtonColors(
                    containerColor = if (isDarkMode) c.chipSelectedBg else c.recessedWell,
                    contentColor = if (isDarkMode) c.chipSelectedInk else c.inkPrimary,
                ),
                border = BorderStroke(1.25.dp, c.borderStrong),
                contentPadding = PaddingValues(horizontal = 11.dp, vertical = 5.dp),
                modifier = Modifier.height(34.dp),
            ) {
                Text(
                    text = if (isDarkMode) "Gece" else "Gündüz",
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    softWrap = false,
                )
            }
        }
    }
}

@Composable
private fun InstrumentReadoutDisplay(state: SahaUiState) {
    val c = SahaTheme.colors
    val phaseLabel = if (state.supplyPhase == "3F_400V") "3F 400V" else "1F 230V"
    val k1Complete = state.evaluation?.k1Complete == true
    val badgeBg = if (k1Complete) c.badgeCompleteBg else c.badgeMissingBg
    val badgeInk = if (k1Complete) c.badgeCompleteInk else c.badgeMissingInk
    val headline = state.evaluation?.let { "${it.decisionCode} · SKOR ${it.score ?: "-"}" }
        ?: "${state.earthingSystem} / $phaseLabel"
    val subStatus = state.evaluation?.statusLabel ?: state.statusMessage

    Box(
        modifier = Modifier
            .fillMaxWidth()
            .clip(DeckShape)
            .background(c.cardPrimary)
            .border(1.25.dp, c.borderStrong, DeckShape)
            .padding(6.dp),
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .clip(KeyShape)
                .background(c.displayScreen)
                .border(1.5.dp, c.displayBorder, KeyShape)
                .padding(horizontal = 12.dp, vertical = 10.dp),
            verticalArrangement = Arrangement.spacedBy(5.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Surface(
                    color = badgeBg,
                    shape = RoundedCornerShape(4.dp),
                    border = BorderStroke(1.dp, c.displayAccent),
                ) {
                    Text(
                        text = if (k1Complete) "K1 TAM" else "K1 EKSİK",
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        color = badgeInk,
                        maxLines = 1,
                        softWrap = false,
                        modifier = Modifier.padding(horizontal = 7.dp, vertical = 3.dp),
                    )
                }
                Text(
                    text = state.sessionId ?: "OTURUM HAZIR",
                    fontSize = 10.5.sp,
                    fontFamily = FontFamily.Monospace,
                    fontWeight = FontWeight.SemiBold,
                    color = c.displayText,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            HardwareRulerStrip(
                color = c.displayAccent.copy(alpha = 0.45f),
                majorCount = 12,
                modifier = Modifier.fillMaxWidth(),
            )
            Text(
                text = headline,
                fontSize = 21.sp,
                fontFamily = FontFamily.Monospace,
                fontWeight = FontWeight.Bold,
                letterSpacing = 0.8.sp,
                color = c.displayText,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                text = subStatus,
                fontSize = 11.sp,
                color = c.displayAccent,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

@Composable
private fun SessionCard(
    state: SahaUiState,
    onAddressChange: (String) -> Unit,
    onSelectRole: (String) -> Unit,
    onSelectEarthing: (String) -> Unit,
    onSelectPhase: (String) -> Unit,
    onRequestGps: () -> Unit,
    onStartSession: () -> Unit,
) {
    val c = SahaTheme.colors
    Card(
        shape = DeckShape,
        colors = CardDefaults.cardColors(containerColor = c.cardPrimary),
        border = BorderStroke(1.25.dp, c.borderStrong),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(
                    text = "SAHA OTURUMU",
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Black,
                    letterSpacing = 0.9.sp,
                    color = c.inkPrimary,
                )
                Text(
                    text = state.userRole.uppercase(),
                    fontSize = 10.sp,
                    fontFamily = FontFamily.Monospace,
                    fontWeight = FontWeight.Bold,
                    color = c.inkMuted,
                )
            }

            Row(
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                modifier = Modifier.horizontalScroll(rememberScrollState()),
            ) {
                listOf("eksper" to "Eksper", "alici" to "Alıcı", "emlakci" to "Emlakçı").forEach { (key, label) ->
                    val selected = state.userRole == key
                    FilterChip(
                        selected = selected,
                        onClick = { onSelectRole(key) },
                        shape = KeyShape,
                        colors = sahaChipColors(),
                        border = sahaChipBorder(selected),
                        label = {
                            Text(
                                text = label,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                softWrap = false,
                            )
                        },
                    )
                }
            }

            Row(
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                modifier = Modifier.horizontalScroll(rememberScrollState()),
            ) {
                earthingOptions.forEach { (key, label) ->
                    val selected = state.earthingSystem == key
                    FilterChip(
                        selected = selected,
                        onClick = { onSelectEarthing(key) },
                        shape = KeyShape,
                        colors = sahaChipColors(),
                        border = sahaChipBorder(selected),
                        label = {
                            Text(
                                text = label,
                                fontSize = 11.5.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                softWrap = false,
                            )
                        },
                    )
                }
                phaseOptions.forEach { (key, label) ->
                    val selected = state.supplyPhase == key
                    FilterChip(
                        selected = selected,
                        onClick = { onSelectPhase(key) },
                        shape = KeyShape,
                        colors = sahaChipColors(),
                        border = sahaChipBorder(selected),
                        label = {
                            Text(
                                text = label,
                                fontSize = 11.5.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                softWrap = false,
                            )
                        },
                    )
                }
            }

            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text(
                    text = "Yapı / Daire Adresi",
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    color = c.inkMuted,
                )
                OutlinedTextField(
                    value = state.address,
                    onValueChange = onAddressChange,
                    placeholder = { Text("Adres girin", color = c.inkMuted) },
                    singleLine = true,
                    shape = KeyShape,
                    colors = sahaTextFieldColors(),
                    modifier = Modifier.fillMaxWidth(),
                )
            }

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                OutlinedButton(
                    onClick = onRequestGps,
                    enabled = !state.isBusy,
                    shape = KeyShape,
                    colors = sahaOutlinedButtonColors(),
                    border = sahaOutlinedBorder(!state.isBusy),
                    contentPadding = PaddingValues(horizontal = 12.dp, vertical = 8.dp),
                    modifier = Modifier.height(40.dp),
                ) {
                    Text(
                        text = if (state.gpsLatitude != null) "GPS Güncelle" else "GPS Konumu Al",
                        fontWeight = FontWeight.Bold,
                        fontSize = 11.5.sp,
                        maxLines = 1,
                        softWrap = false,
                    )
                }
                Text(
                    text = state.gpsLatitude?.let { lat ->
                        val lon = state.gpsLongitude ?: 0.0
                        "%.4f, %.4f".format(lat, lon)
                    } ?: state.locationStamp,
                    fontSize = 10.5.sp,
                    fontFamily = FontFamily.Monospace,
                    color = c.inkMuted,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f),
                )
            }

            Button(
                onClick = onStartSession,
                enabled = !state.isBusy,
                shape = KeyShape,
                colors = sahaAccentButtonColors(),
                border = BorderStroke(1.5.dp, c.displayBorder),
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp),
                modifier = Modifier.fillMaxWidth().height(46.dp),
            ) {
                Text(
                    text = if (state.sessionId != null) "Yeni Oturum Başlat" else "Canlı Oracle Oturumu Başlat",
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    softWrap = false,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}

@Composable
private fun ActionPadGrid(
    activePhotoType: String,
    hasGps: Boolean,
    onShortcut: (String) -> Unit,
) {
    val items = listOf(
        Triple("pano", "Pano", "sigorta"),
        Triple("priz", "Priz", "bağlantı"),
        Triple("sayac", "Sayaç", "300mA"),
        Triple("termal", "Islak", "banyo/IP"),
        Triple("gps", "GPS", "konum al"),
        Triple("measure", "Ölçüm", "K1 giriş"),
        Triple("new", "Oturum", "başlat"),
        Triple("report", "Rapor", "Mod B"),
    )

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        items.chunked(4).forEach { row ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                row.forEach { (action, label, sub) ->
                    val isLit = (action == "pano" && activePhotoType == "pano") ||
                        (action == "priz" && activePhotoType == "priz") ||
                        (action == "sayac" && activePhotoType == "sayac_kofre") ||
                        (action == "termal" && activePhotoType == "banyo_islak_hacim") ||
                        (action == "gps" && hasGps)
                    ActionPadKey(
                        action = action,
                        label = label,
                        sub = sub,
                        isLit = isLit,
                        modifier = Modifier.weight(1f),
                        onClick = { onShortcut(action) },
                    )
                }
            }
        }
    }
}

@Composable
private fun ActionPadKey(
    action: String,
    label: String,
    sub: String,
    isLit: Boolean,
    modifier: Modifier = Modifier,
    onClick: () -> Unit,
) {
    val c = SahaTheme.colors
    val symbol = when (action) {
        "new" -> "+"
        "gps" -> "◎"
        "pano" -> "▤"
        "priz" -> "⌁"
        "termal" -> "◔"
        "sayac" -> "▥"
        "measure" -> "⌖"
        "report" -> "✦"
        else -> "•"
    }
    Column(
        modifier = modifier
            .clip(KeyShape)
            .background(if (isLit) c.chipSelectedBg else c.cardPrimary)
            .border(1.25.dp, if (isLit) c.chipSelectedBorder else c.borderStrong, KeyShape)
            .clickable(onClick = onClick)
            .padding(8.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = symbol,
                fontSize = 15.sp,
                color = if (isLit) c.chipSelectedInk else c.inkPrimary,
                fontWeight = FontWeight.Bold,
            )
            Box(
                modifier = Modifier
                    .size(7.dp)
                    .clip(CircleShape)
                    .background(
                        when {
                            isLit && c.isDark -> c.onAccent
                            isLit -> c.ledActive
                            else -> c.ledIdle
                        },
                    )
                    .border(0.75.dp, if (isLit) c.chipSelectedBorder else c.borderStrong, CircleShape),
            )
        }
        Text(
            text = label,
            fontSize = 11.sp,
            fontWeight = FontWeight.Bold,
            color = if (isLit) c.chipSelectedInk else c.inkPrimary,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
        Text(
            text = sub,
            fontSize = 9.5.sp,
            color = if (isLit) c.chipSelectedInk.copy(alpha = 0.85f) else c.inkMuted,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
    }
}

@Composable
private fun SelectedFindingsCard(state: EvaluationSummary?) {
    val c = SahaTheme.colors
    Card(
        shape = DeckShape,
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

@Composable
private fun PhotoCard(
    state: SahaUiState,
    cameraState: CameraState,
    hasCameraPermission: Boolean,
    onRequestCameraPermission: () -> Unit,
    onCameraError: (String) -> Unit,
    onCapturePhoto: () -> Unit,
    onPickGallery: () -> Unit,
    onSelectPhotoType: (String) -> Unit,
    onPlanUpload: () -> Unit,
) {
    val c = SahaTheme.colors
    val planBitmap = remember(state.planBytes) {
        state.planBytes?.let { bytes ->
            runCatching { BitmapFactory.decodeByteArray(bytes, 0, bytes.size)?.asImageBitmap() }.getOrNull()
        }
    }

    Card(
        shape = DeckShape,
        colors = CardDefaults.cardColors(containerColor = c.cardPrimary),
        border = BorderStroke(1.25.dp, c.borderStrong),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(
                text = "CANLI FOTOĞRAF ANALİZİ (K2 VISION)",
                fontWeight = FontWeight.Black,
                fontSize = 12.sp,
                letterSpacing = 0.8.sp,
                color = c.inkPrimary,
            )
            Row(
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                modifier = Modifier.horizontalScroll(rememberScrollState()),
            ) {
                photoTypeOptions.forEach { (value, label) ->
                    val selected = state.photoType == value
                    FilterChip(
                        selected = selected,
                        onClick = { onSelectPhotoType(value) },
                        shape = KeyShape,
                        colors = sahaChipColors(),
                        border = sahaChipBorder(selected),
                        label = {
                            Text(
                                text = label,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                softWrap = false,
                            )
                        },
                    )
                }
            }

            CameraPreviewBox(
                cameraState = cameraState,
                hasCameraPermission = hasCameraPermission,
                onRequestPermission = onRequestCameraPermission,
                onCameraError = onCameraError,
            )

            val captureEnabled = state.sessionId != null && !state.isBusy
            Button(
                onClick = onCapturePhoto,
                enabled = captureEnabled,
                shape = KeyShape,
                colors = sahaAccentButtonColors(),
                border = BorderStroke(1.25.dp, if (captureEnabled) c.displayBorder else c.btnDisabledBorder),
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp),
                modifier = Modifier.fillMaxWidth().height(46.dp),
            ) {
                Text(
                    text = "Kamera Çek ve Analiz Et",
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    softWrap = false,
                )
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                val galleryEnabled = state.sessionId != null && !state.isBusy
                OutlinedButton(
                    onClick = onPickGallery,
                    enabled = galleryEnabled,
                    shape = KeyShape,
                    colors = sahaOutlinedButtonColors(),
                    border = sahaOutlinedBorder(galleryEnabled),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 8.dp),
                    modifier = Modifier.weight(1f).height(42.dp),
                ) {
                    Text(
                        text = "Galeri",
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        softWrap = false,
                    )
                }
                OutlinedButton(
                    onClick = onPlanUpload,
                    enabled = !state.isBusy,
                    shape = KeyShape,
                    colors = sahaOutlinedButtonColors(),
                    border = sahaOutlinedBorder(!state.isBusy),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 8.dp),
                    modifier = Modifier.weight(1f).height(42.dp),
                ) {
                    Text(
                        text = "Plan Yükle",
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        softWrap = false,
                    )
                }
            }

            if (planBitmap != null) {
                Column(modifier = Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(
                        text = "Yüklü Kat Planı: ${state.planUri ?: "plan"}",
                        fontSize = 11.sp,
                        color = c.inkMuted,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Image(
                        bitmap = planBitmap,
                        contentDescription = "Yüklü kat planı önizlemesi",
                        contentScale = ContentScale.Fit,
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(106.dp)
                            .clip(KeyShape)
                            .background(c.canvasBg)
                            .border(1.25.dp, c.borderStrong, KeyShape),
                    )
                }
            }

            Text(
                text = "Tür: ${photoTypeLabel(state.photoType)}",
                fontSize = 11.sp,
                color = c.inkMuted,
                fontWeight = FontWeight.Medium,
            )
            if (state.visionModel != null) {
                Text(
                    text = "Model: ${state.visionModel} · SHA-256: ${state.lastPhotoSha256?.take(14).orEmpty()}...",
                    fontSize = 10.5.sp,
                    fontFamily = FontFamily.Monospace,
                    color = c.inkMuted,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}

@Composable
private fun K1Card(
    state: SahaUiState,
    onEarthChange: (String) -> Unit,
    onMegerChange: (String) -> Unit,
    onSelectRcd: (String) -> Unit,
    onSubmitK1: () -> Unit,
) {
    val c = SahaTheme.colors
    val k1Complete = state.evaluation?.k1Complete == true
    Card(
        shape = DeckShape,
        colors = CardDefaults.cardColors(containerColor = c.cardPrimary),
        border = BorderStroke(1.25.dp, c.borderStrong),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(
                    text = "K1 ÖLÇÜMLERİ VE KARAR",
                    fontWeight = FontWeight.Black,
                    fontSize = 12.sp,
                    letterSpacing = 0.8.sp,
                    color = c.inkPrimary,
                    modifier = Modifier.weight(1f),
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Surface(
                    color = if (k1Complete) c.badgeCompleteBg else c.badgeMissingBg,
                    shape = RoundedCornerShape(4.dp),
                    border = BorderStroke(1.dp, c.borderStrong),
                ) {
                    Text(
                        text = if (k1Complete) "K1 TAM" else "K1 EKSİK",
                        color = if (k1Complete) c.badgeCompleteInk else c.badgeMissingInk,
                        fontSize = 9.5.sp,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        softWrap = false,
                        modifier = Modifier.padding(horizontal = 7.dp, vertical = 3.dp),
                    )
                }
            }

            // Konsept 2'deki dokunsal ölçek çubukları (yalnız girilen veriyi gösterir)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                MetricTickBar(
                    valueText = state.earthOhmInput,
                    maxScale = 30f,
                    unitLabel = "Ω",
                    title = "Topraklama (Ω)",
                    modifier = Modifier.weight(1f),
                )
                MetricTickBar(
                    valueText = state.megerInput,
                    maxScale = 500f,
                    unitLabel = "MΩ",
                    title = "Meger (MΩ)",
                    modifier = Modifier.weight(1f),
                )
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text("Topraklama giriş", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = c.inkMuted)
                    OutlinedTextField(
                        value = state.earthOhmInput,
                        onValueChange = onEarthChange,
                        placeholder = { Text("Ω", color = c.inkMuted) },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                        singleLine = true,
                        shape = KeyShape,
                        colors = sahaTextFieldColors(),
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
                Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text("Meger giriş", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = c.inkMuted)
                    OutlinedTextField(
                        value = state.megerInput,
                        onValueChange = onMegerChange,
                        placeholder = { Text("MΩ", color = c.inkMuted) },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                        singleLine = true,
                        shape = KeyShape,
                        colors = sahaTextFieldColors(),
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
            }

            Row(
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                modifier = Modifier.horizontalScroll(rememberScrollState()),
            ) {
                rcdOptions.forEach { (key, label) ->
                    val selected = state.rcdResult == key
                    FilterChip(
                        selected = selected,
                        onClick = { onSelectRcd(key) },
                        shape = KeyShape,
                        colors = sahaChipColors(),
                        border = sahaChipBorder(selected),
                        label = {
                            Text(
                                text = label,
                                fontSize = 11.5.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                softWrap = false,
                            )
                        },
                    )
                }
            }

            val k1Enabled = state.sessionId != null && !state.isBusy
            Button(
                onClick = onSubmitK1,
                enabled = k1Enabled,
                shape = KeyShape,
                colors = sahaSecondaryButtonColors(),
                border = BorderStroke(1.25.dp, if (k1Enabled) c.displayBorder else c.btnDisabledBorder),
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp),
                modifier = Modifier.fillMaxWidth().height(46.dp),
            ) {
                Text(
                    text = "K1 Ölçümlerini Değerlendir",
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    softWrap = false,
                )
            }

            state.evaluation?.let { ev ->
                Surface(
                    color = c.displayScreen,
                    shape = KeyShape,
                    border = BorderStroke(1.25.dp, c.displayBorder),
                ) {
                    Column(
                        modifier = Modifier.fillMaxWidth().padding(10.dp),
                        verticalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        Text(
                            text = "${ev.decisionCode} · ${ev.statusLabel} (Skor: ${ev.score ?: "-"} / 100)",
                            color = c.displayText,
                            fontWeight = FontWeight.Bold,
                            fontSize = 12.5.sp,
                        )
                        if (ev.missingK1.isNotEmpty()) {
                            Text(
                                text = "Eksik K1: ${ev.missingK1.joinToString(", ")}",
                                color = c.displayAccent,
                                fontSize = 11.sp,
                            )
                        }
                        ev.findings.forEach { f ->
                            Text(
                                text = "• [Kat ${f.category}/${f.evidenceTier}] ${f.title}",
                                color = c.displayText,
                                fontSize = 11.sp,
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun ReportCard(
    state: SahaUiState,
    onSelectTargetLang: (String) -> Unit,
    onGenerateReport: () -> Unit,
    onShareReport: () -> Unit,
) {
    val c = SahaTheme.colors
    Card(
        shape = DeckShape,
        colors = CardDefaults.cardColors(containerColor = c.cardPrimary),
        border = BorderStroke(1.25.dp, c.borderStrong),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(
                text = "KÖK KARAKTER RAPORU (MOD B)",
                fontWeight = FontWeight.Black,
                fontSize = 12.sp,
                letterSpacing = 0.8.sp,
                color = c.inkPrimary,
            )
            Row(
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                modifier = Modifier.horizontalScroll(rememberScrollState()),
            ) {
                listOf("alici" to "Alıcı", "eksper" to "Eksper", "emlakci" to "Emlakçı").forEach { (key, label) ->
                    val selected = state.targetLang == key
                    FilterChip(
                        selected = selected,
                        onClick = { onSelectTargetLang(key) },
                        shape = KeyShape,
                        colors = sahaChipColors(),
                        border = sahaChipBorder(selected),
                        label = {
                            Text(
                                text = label,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                softWrap = false,
                            )
                        },
                    )
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                val reportEnabled = state.sessionId != null && !state.isBusy
                Button(
                    onClick = onGenerateReport,
                    enabled = reportEnabled,
                    shape = KeyShape,
                    colors = sahaAccentButtonColors(),
                    border = BorderStroke(1.25.dp, if (reportEnabled) c.displayBorder else c.btnDisabledBorder),
                    contentPadding = PaddingValues(horizontal = 12.dp, vertical = 10.dp),
                    modifier = Modifier.weight(1.2f).height(46.dp),
                ) {
                    Text(
                        text = "Rapor Üret (${state.reportLevel})",
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        softWrap = false,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                val shareEnabled = state.reportMarkdown.isNotBlank()
                OutlinedButton(
                    onClick = onShareReport,
                    enabled = shareEnabled,
                    shape = KeyShape,
                    colors = sahaOutlinedButtonColors(),
                    border = sahaOutlinedBorder(shareEnabled),
                    contentPadding = PaddingValues(horizontal = 12.dp, vertical = 10.dp),
                    modifier = Modifier.weight(0.8f).height(46.dp),
                ) {
                    Text(
                        text = "Paylaş",
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        softWrap = false,
                    )
                }
            }
            if (state.reportMarkdown.isNotBlank()) {
                Text(
                    text = state.reportMarkdown,
                    fontSize = 11.5.sp,
                    color = c.inkPrimary,
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(c.recessedWell, KeyShape)
                        .border(1.dp, c.borderSoft, KeyShape)
                        .padding(10.dp),
                )
            }
        }
    }
}

@Composable
private fun TabletPlanCanvasPane(
    strokes: List<List<Offset>>,
    planBytes: ByteArray?,
    onStrokeFinished: (List<Offset>) -> Unit,
    onUndo: () -> Unit,
    onClear: () -> Unit,
    onPickPlan: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val c = SahaTheme.colors
    var activeStroke by remember { mutableStateOf<List<Offset>>(emptyList()) }
    val planBitmap = remember(planBytes) {
        planBytes?.let { bytes ->
            runCatching { BitmapFactory.decodeByteArray(bytes, 0, bytes.size)?.asImageBitmap() }.getOrNull()
        }
    }

    Card(
        modifier = modifier,
        shape = DeckShape,
        colors = CardDefaults.cardColors(containerColor = c.cardPrimary),
        border = BorderStroke(1.25.dp, c.borderStrong),
    ) {
        Column(
            modifier = Modifier.fillMaxSize().padding(12.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(1.dp)) {
                    Text(
                        text = "PLAN-SAHA KATMANI",
                        fontWeight = FontWeight.Black,
                        fontSize = 12.5.sp,
                        letterSpacing = 0.8.sp,
                        color = c.inkPrimary,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = "Ölçek tanımsız · Serbest işaretleme ve teyit masası",
                        fontSize = 10.5.sp,
                        color = c.inkMuted,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                HardwareRulerStrip(
                    color = c.borderSoft,
                    majorCount = 6,
                    modifier = Modifier.padding(start = 8.dp).size(width = 76.dp, height = 8.dp),
                )
            }

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                OutlinedButton(
                    onClick = onUndo,
                    enabled = strokes.isNotEmpty(),
                    shape = KeyShape,
                    colors = sahaOutlinedButtonColors(),
                    border = sahaOutlinedBorder(strokes.isNotEmpty()),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                    modifier = Modifier.weight(1f).height(38.dp),
                ) {
                    Text("Geri Al", fontSize = 11.5.sp, fontWeight = FontWeight.Bold, maxLines = 1, softWrap = false)
                }
                OutlinedButton(
                    onClick = onClear,
                    enabled = strokes.isNotEmpty(),
                    shape = KeyShape,
                    colors = sahaOutlinedButtonColors(),
                    border = sahaOutlinedBorder(strokes.isNotEmpty()),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                    modifier = Modifier.weight(1f).height(38.dp),
                ) {
                    Text("Temizle", fontSize = 11.5.sp, fontWeight = FontWeight.Bold, maxLines = 1, softWrap = false)
                }
                OutlinedButton(
                    onClick = onPickPlan,
                    shape = KeyShape,
                    colors = ButtonDefaults.outlinedButtonColors(
                        containerColor = c.accent,
                        contentColor = c.onAccent,
                    ),
                    border = BorderStroke(1.25.dp, c.displayBorder),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                    modifier = Modifier.weight(1f).height(38.dp),
                ) {
                    Text("Plan Seç", fontSize = 11.5.sp, fontWeight = FontWeight.Bold, maxLines = 1, softWrap = false)
                }
            }

            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .clip(KeyShape)
                    .background(c.canvasBg)
                    .border(1.5.dp, c.borderStrong, KeyShape)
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
                if (planBitmap != null) {
                    Image(
                        bitmap = planBitmap,
                        contentDescription = "Kat planı altlığı",
                        contentScale = ContentScale.Fit,
                        modifier = Modifier.fillMaxSize().padding(12.dp),
                    )
                }

                Canvas(modifier = Modifier.fillMaxSize()) {
                    if (planBitmap == null) {
                        val step = 28.dp.toPx()
                        var gx = step
                        while (gx < size.width) {
                            drawLine(
                                color = c.canvasGrid.copy(alpha = 0.36f),
                                start = Offset(gx, 0f),
                                end = Offset(gx, size.height),
                                strokeWidth = 1f,
                            )
                            gx += step
                        }
                        var gy = step
                        while (gy < size.height) {
                            drawLine(
                                color = c.canvasGrid.copy(alpha = 0.36f),
                                start = Offset(0f, gy),
                                end = Offset(size.width, gy),
                                strokeWidth = 1f,
                            )
                            gy += step
                        }

                        val topPad = 40.dp.toPx()
                        val sidePad = 24.dp.toPx()
                        val bottomPad = 48.dp.toPx()
                        val midX = size.width * 0.44f
                        val midY = topPad + (size.height - topPad - bottomPad) * 0.50f
                        drawLine(
                            color = c.canvasDivider,
                            start = Offset(midX, topPad),
                            end = Offset(midX, size.height - bottomPad),
                            strokeWidth = 3.5f,
                        )
                        drawLine(
                            color = c.canvasDivider,
                            start = Offset(sidePad, midY),
                            end = Offset(size.width - sidePad, midY),
                            strokeWidth = 3.5f,
                        )
                        // Pirinç odak işareti (saha teyit noktası)
                        drawCircle(
                            color = c.accent.copy(alpha = 0.25f),
                            radius = 16.dp.toPx(),
                            center = Offset(midX, midY),
                        )
                        drawCircle(
                            color = c.accent,
                            radius = 5.dp.toPx(),
                            center = Offset(midX, midY),
                        )
                    }

                    fun drawStrokePath(points: List<Offset>, color: Color) {
                        if (points.size < 2) return
                        val path = Path().apply {
                            moveTo(points.first().x, points.first().y)
                            points.drop(1).forEach { pt -> lineTo(pt.x, pt.y) }
                        }
                        drawPath(path, color = color, style = Stroke(width = 6f, cap = StrokeCap.Round))
                    }

                    strokes.forEach { drawStrokePath(it, c.canvasStroke) }
                    drawStrokePath(activeStroke, c.canvasActiveStroke)
                }

                if (planBitmap == null) {
                    Text(
                        text = "HOL / PANO",
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        color = c.inkMuted,
                        modifier = Modifier.align(Alignment.TopStart).padding(12.dp),
                    )
                    Text(
                        text = "MUTFAK / PRİZ GRUBU",
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        color = c.inkMuted,
                        modifier = Modifier.align(Alignment.TopEnd).padding(12.dp),
                    )
                }

                Surface(
                    color = c.displayScreen,
                    shape = RoundedCornerShape(5.dp),
                    border = BorderStroke(1.dp, c.displayAccent),
                    modifier = Modifier.align(Alignment.BottomEnd).padding(10.dp),
                ) {
                    Text(
                        text = "Ölçek tanımsız · Kalem veya parmakla çizin",
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Medium,
                        color = c.displayText,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                    )
                }
            }
        }
    }
}

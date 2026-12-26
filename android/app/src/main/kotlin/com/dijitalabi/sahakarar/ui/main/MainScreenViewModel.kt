package com.dijitalabi.sahakarar.ui.main

import android.content.Context
import androidx.compose.ui.geometry.Offset
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.dijitalabi.sahakarar.data.EvaluationSummary
import com.dijitalabi.sahakarar.data.OracleRepository
import com.dijitalabi.sahakarar.di.AppContainer
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class SahaUiState(
    val healthText: String = "Oracle bağlantısı kontrol ediliyor...",
    val address: String = "İstanbul Kadıköy Caferağa Örnek Daire",
    val userRole: String = "eksper",
    val targetLang: String = "eksper",
    val reportLevel: String = "L3",
    val sessionId: String? = null,
    val locationStamp: String = "TEST_MODE_LOCATION_UNVERIFIED",
    val earthOhmInput: String = "",
    val megerInput: String = "",
    val rcdResult: String = "",
    val earthingSystem: String = "TT",
    val supplyPhase: String = "1F_230V",
    val photoType: String = "pano",
    val visionModel: String? = null,
    val lastPhotoSha256: String? = null,
    val evaluation: EvaluationSummary? = null,
    val reportMarkdown: String = "",
    val reportModel: String? = null,
    val statusMessage: String = "Hazır. Canlı Oracle oturumu başlatın.",
    val isBusy: Boolean = false,
    val planStrokes: List<List<Offset>> = emptyList(),
    val gpsLatitude: Double? = null,
    val gpsLongitude: Double? = null,
    val gpsAccuracy: Float? = null,
    val cameraResolution: String = "full",
    val cameraFlash: String = "auto",
    val planUri: String? = null,
    val planBytes: ByteArray? = null,
)

class MainScreenViewModel(
    private val repository: OracleRepository = OracleRepository(),
) : ViewModel() {

    private val _uiState = MutableStateFlow(SahaUiState())
    val uiState: StateFlow<SahaUiState> = _uiState.asStateFlow()

    init {
        refreshHealth()
    }

    companion object {
        /** F3-C madde 1: AppContainer'dan gerçek OracleRepository enjekte eden fabrika. */
        fun factory(context: Context): ViewModelProvider.Factory =
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T {
                    val container = AppContainer.getInstance(context)
                    return MainScreenViewModel(container.repository) as T
                }
            }
    }

    fun refreshHealth() {
        viewModelScope.launch {
            runCatching { repository.checkHealth() }
                .onSuccess { status -> _uiState.update { it.copy(healthText = status) } }
                .onFailure { err -> _uiState.update { it.copy(healthText = "Bağlantı hatası: ${err.message}") } }
        }
    }

    fun updateAddress(value: String) = _uiState.update { it.copy(address = value) }

    fun selectRole(role: String) = _uiState.update {
        it.copy(
            userRole = role,
            targetLang = role,
            reportLevel = if (role == "eksper") "L3" else "L2",
        )
    }

    fun selectTargetLang(lang: String) = _uiState.update { it.copy(targetLang = lang) }

    fun updateEarthOhm(value: String) = _uiState.update { it.copy(earthOhmInput = value) }

    fun updateMeger(value: String) = _uiState.update { it.copy(megerInput = value) }

    fun selectRcdResult(value: String) = _uiState.update { it.copy(rcdResult = value) }

    fun selectEarthingSystem(value: String) = _uiState.update { it.copy(earthingSystem = value) }

    fun selectSupplyPhase(value: String) = _uiState.update { it.copy(supplyPhase = value) }

    fun updateStatus(message: String) = _uiState.update { it.copy(statusMessage = message) }

    fun selectPhotoType(value: String) = _uiState.update {
        val label = when (value) {
            "priz" -> "Priz / Anahtar"
            "sayac_kofre" -> "Sayaç / Kofre"
            "banyo_islak_hacim" -> "Banyo / Islak Hacim"
            "asma_tavan_buat" -> "Asma Tavan / Buat"
            "endustriyel_pano_kompanzasyon" -> "Endüstriyel Pano"
            else -> "Sigorta Panosu"
        }
        it.copy(photoType = value, statusMessage = "Fotoğraf türü: $label. Kamera veya galeri ile kanıt yükleyin.")
    }

    fun addPlanStroke(stroke: List<Offset>) {
        if (stroke.size < 2) return
        _uiState.update { it.copy(planStrokes = it.planStrokes + listOf(stroke)) }
    }

    fun undoPlanStroke() {
        _uiState.update {
            if (it.planStrokes.isEmpty()) it else it.copy(planStrokes = it.planStrokes.dropLast(1))
        }
    }

    fun clearPlanStrokes() = _uiState.update { it.copy(planStrokes = emptyList()) }

    fun startSession(isTablet: Boolean) {
        val current = _uiState.value
        viewModelScope.launch {
            _uiState.update { it.copy(isBusy = true, statusMessage = "Oracle oturumu açılıyor...") }
            runCatching {
                repository.createSession(
                    address = current.address.ifBlank { "Örnek Saha Dairesi" },
                    userRole = current.userRole,
                    clientPlatform = if (isTablet) "tablet" else "mobile",
                    earthingSystem = current.earthingSystem,
                    supplyPhase = current.supplyPhase,
                )
            }.onSuccess { res ->
                _uiState.update {
                    it.copy(
                        isBusy = false,
                        sessionId = res.sessionId,
                        locationStamp = res.locationStamp,
                        reportLevel = res.defaultLevel,
                        statusMessage = "Oturum açıldı: ${res.sessionId} (${res.locationStamp})",
                    )
                }
                val lat = _uiState.value.gpsLatitude
                val lon = _uiState.value.gpsLongitude
                if (lat != null && lon != null) {
                    syncLocationToServer(res.sessionId, lat, lon, _uiState.value.gpsAccuracy)
                }
            }.onFailure { err ->
                _uiState.update { it.copy(isBusy = false, statusMessage = "Oturum hatası: ${err.message}") }
            }
        }
    }

    fun analyzeCapturedPhoto(jpegBytes: ByteArray, photoType: String = "pano") {
        val sid = _uiState.value.sessionId ?: run {
            _uiState.update { it.copy(statusMessage = "Önce canlı oturum başlatın.") }
            return
        }
        viewModelScope.launch {
            _uiState.update {
                it.copy(
                    isBusy = true,
                    statusMessage = "Fotoğraf Oracle sunucuya gönderildi; Vision + Kök Karakter analiz ediyor...",
                )
            }
            runCatching { repository.uploadPhoto(sid, jpegBytes, photoType = photoType) }
                .onSuccess { res ->
                    _uiState.update {
                        it.copy(
                            isBusy = false,
                            visionModel = res.model,
                            lastPhotoSha256 = res.sha256,
                            evaluation = res.evaluation,
                            statusMessage = "Analiz tamamlandı (${res.model}) · ${res.evaluation.decisionCode}",
                        )
                    }
                }
                .onFailure { err ->
                    _uiState.update { it.copy(isBusy = false, statusMessage = "Görsel analiz hatası: ${err.message}") }
                }
        }
    }

    fun submitK1Measurements() {
        val st = _uiState.value
        val sid = st.sessionId ?: run {
            _uiState.update { it.copy(statusMessage = "Önce canlı oturum başlatın.") }
            return
        }
        val earth = st.earthOhmInput.trim().toDoubleOrNull()
        val meger = st.megerInput.trim().toDoubleOrNull()
        viewModelScope.launch {
            _uiState.update { it.copy(isBusy = true, statusMessage = "K1 ölçümleri değerlendiriliyor...") }
            runCatching { repository.submitK1(sid, earth, meger, st.rcdResult.ifBlank { null }) }
                .onSuccess { eval ->
                    _uiState.update {
                        it.copy(
                            isBusy = false,
                            evaluation = eval,
                            statusMessage = "K1 güncellendi · ${eval.decisionCode} (${eval.statusLabel})",
                        )
                    }
                }
                .onFailure { err ->
                    _uiState.update { it.copy(isBusy = false, statusMessage = "K1 kayıt hatası: ${err.message}") }
                }
        }
    }

    fun generateModBReport() {
        val st = _uiState.value
        val sid = st.sessionId ?: run {
            _uiState.update { it.copy(statusMessage = "Önce canlı oturum başlatın.") }
            return
        }
        viewModelScope.launch {
            _uiState.update { it.copy(isBusy = true, statusMessage = "Kök Karakter (Mod B) raporu hazırlanıyor...") }
            runCatching { repository.fetchReport(sid, st.targetLang, st.reportLevel, narrate = true) }
                .onSuccess { rep ->
                    _uiState.update {
                        it.copy(
                            isBusy = false,
                            reportMarkdown = rep.markdown,
                            reportModel = rep.model,
                            statusMessage = "Rapor hazır (${rep.targetLang} / ${rep.level} · ${rep.model})",
                        )
                    }
                }
                .onFailure { err ->
                    _uiState.update { it.copy(isBusy = false, statusMessage = "Rapor hatası: ${err.message}") }
                }
        }
    }

    fun updateGps(latitude: Double, longitude: Double, accuracy: Float?) {
        _uiState.update {
            it.copy(
                gpsLatitude = latitude,
                gpsLongitude = longitude,
                gpsAccuracy = accuracy,
                statusMessage = "GPS alındı: %.5f, %.5f".format(latitude, longitude),
            )
        }
        val sid = _uiState.value.sessionId
        if (sid != null) {
            syncLocationToServer(sid, latitude, longitude, accuracy)
        }
    }

    private fun syncLocationToServer(sessionId: String, latitude: Double, longitude: Double, accuracy: Float?) {
        viewModelScope.launch {
            runCatching { repository.verifyLocation(sessionId, latitude, longitude, accuracy) }
                .onSuccess { gate ->
                    _uiState.update {
                        it.copy(
                            locationStamp = gate.locationStamp,
                            statusMessage = if (gate.allowed) {
                                "Konum doğrulandı: ${gate.locationStamp}"
                            } else {
                                "Konum kapısı uyarısı: ${gate.status}"
                            },
                        )
                    }
                }
                .onFailure { err ->
                    _uiState.update { it.copy(statusMessage = "Konum doğrulama hatası: ${err.message}") }
                }
        }
    }

    fun clearGps() {
        _uiState.update {
            it.copy(
                gpsLatitude = null,
                gpsLongitude = null,
                gpsAccuracy = null,
                locationStamp = "TEST_MODE_LOCATION_UNVERIFIED",
            )
        }
    }

    fun setCameraResolution(resolution: String) {
        _uiState.update { it.copy(cameraResolution = resolution) }
    }

    fun setCameraFlash(flash: String) {
        _uiState.update { it.copy(cameraFlash = flash) }
    }

    fun setPlanUri(uri: String?) {
        _uiState.update { it.copy(planUri = uri) }
    }

    fun setPlanBytes(bytes: ByteArray?) {
        _uiState.update { it.copy(planBytes = bytes) }
    }

    fun loadLocalPlan(uri: String?, bytes: ByteArray) {
        _uiState.update {
            it.copy(
                planUri = uri,
                planBytes = bytes,
                statusMessage = "Kat planı yüklendi (${bytes.size / 1024} KB). Çizim masasında işaretleme yapabilirsiniz.",
            )
        }
    }
}

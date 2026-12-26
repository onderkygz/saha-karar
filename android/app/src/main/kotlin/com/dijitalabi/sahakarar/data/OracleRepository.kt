package com.dijitalabi.sahakarar.data

import android.content.Context
import com.dijitalabi.sahakarar.BuildConfig
import com.dijitalabi.sahakarar.data.local.OfflineDatabase
import com.dijitalabi.sahakarar.data.remote.CreateSessionRequestDto
import com.dijitalabi.sahakarar.data.remote.DocumentDto
import com.dijitalabi.sahakarar.data.remote.EvaluationDto
import com.dijitalabi.sahakarar.data.remote.EvidenceRequestDto
import com.dijitalabi.sahakarar.data.remote.K1MeasurementsDto
import com.dijitalabi.sahakarar.data.remote.LocationCheckRequestDto
import com.dijitalabi.sahakarar.data.remote.LoginRequestDto
import com.dijitalabi.sahakarar.data.remote.RegisterRequestDto
import com.dijitalabi.sahakarar.data.remote.SahaKararApi
import com.dijitalabi.sahakarar.data.remote.SessionListItemDto
import com.dijitalabi.sahakarar.data.remote.TokenStore
import com.dijitalabi.sahakarar.data.remote.TwoFaVerifyRequestDto
import com.dijitalabi.sahakarar.data.remote.UserMeResponseDto
import com.dijitalabi.sahakarar.data.sync.SyncWorker
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.OkHttpClient
import okhttp3.RequestBody.Companion.toRequestBody
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import java.io.File
import java.util.concurrent.TimeUnit

data class FindingItem(
    val category: String,
    val code: String,
    val title: String,
    val detail: String,
    val standard: String,
    val evidenceTier: String,
)

data class EvaluationSummary(
    val decisionCode: String,
    val statusLabel: String,
    val score: Int?,
    val k1Complete: Boolean,
    val missingK1: List<String>,
    val findings: List<FindingItem>,
)

data class SessionStartResult(
    val sessionId: String,
    val userRole: String,
    val defaultLevel: String,
    val locationStamp: String,
)

data class VisionAnalyzeResult(
    val model: String,
    val sha256: String,
    val evaluation: EvaluationSummary,
)

data class ReportResult(
    val targetLang: String,
    val level: String,
    val model: String,
    val markdown: String,
)

data class LocationGateResult(
    val allowed: Boolean,
    val status: String,
    val locationStamp: String,
)

/**
 * Retrofit + OkHttp + Offline SQLite + WorkManager tabanlı depo katmanı.
 * Eski HttpURLConnection kodu ve var olmayan /plan/upload çağrısı kaldırıldı.
 */
open class OracleRepository(
    private val api: SahaKararApi = defaultApi(BuildConfig.API_BASE_URL),
    private val tokenStore: TokenStore? = null,
    private val offlineDb: OfflineDatabase? = null,
    private val appContext: Context? = null,
) {
    private val json = Json { ignoreUnknownKeys = true; encodeDefaults = true }

    open suspend fun checkHealth(): String = withContext(Dispatchers.IO) {
        val resp = api.health()
        "Canlı (${resp.deploymentProfile} · ${resp.visionChain.size} Vision · ${resp.geofenceMode})"
    }

    open suspend fun login(email: String, password: String): Boolean = withContext(Dispatchers.IO) {
        val tokens = api.login(LoginRequestDto(email = email, password = password))
        if (tokens.accessToken.isNotBlank()) {
            tokenStore?.saveTokens(tokens.accessToken, tokens.refreshToken)
        }
        tokens.requires2Fa
    }

    open suspend fun register(email: String, password: String, role: String = "alici"): Unit = withContext(Dispatchers.IO) {
        api.register(RegisterRequestDto(email = email, password = password, role = role))
    }

    open suspend fun verify2Fa(code: String): Unit = withContext(Dispatchers.IO) {
        api.verify2Fa(TwoFaVerifyRequestDto(code = code))
    }

    open suspend fun me(): UserMeResponseDto = withContext(Dispatchers.IO) {
        api.me()
    }

    open suspend fun listSessions(): List<SessionListItemDto> = withContext(Dispatchers.IO) {
        api.listSessions().sessions
    }

    open suspend fun createSession(
        address: String,
        userRole: String,
        clientPlatform: String,
        earthingSystem: String = "TT",
        supplyPhase: String = "1F_230V",
    ): SessionStartResult = withContext(Dispatchers.IO) {
        val resp = api.createSession(
            CreateSessionRequestDto(
                address = address,
                userRole = userRole,
                facilityClass = "konut",
                earthingSystem = earthingSystem,
                supplyPhase = supplyPhase,
                clientPlatform = clientPlatform,
            ),
        )
        val stamp = resp.locationGate?.locationStamp ?: "TEST_MODE_LOCATION_UNVERIFIED"
        offlineDb?.upsertSessionCache(resp.sessionId, address, null, null)
        SessionStartResult(
            sessionId = resp.sessionId,
            userRole = resp.userRole,
            defaultLevel = resp.defaultReportLevel,
            locationStamp = stamp,
        )
    }

    open suspend fun verifyLocation(
        sessionId: String,
        latitude: Double,
        longitude: Double,
        accuracyMeters: Float?,
    ): LocationGateResult = withContext(Dispatchers.IO) {
        val resp = api.verifyLocation(
            sessionId = sessionId,
            request = LocationCheckRequestDto(
                declaredLat = latitude,
                declaredLon = longitude,
                gpsLat = latitude,
                gpsLon = longitude,
                gpsAccuracyM = accuracyMeters?.toDouble(),
            ),
        )
        val gate = resp.locationGate
        LocationGateResult(
            allowed = gate?.allowed ?: false,
            status = gate?.status ?: "UNKNOWN",
            locationStamp = gate?.locationStamp ?: "TEST_MODE_LOCATION_UNVERIFIED",
        )
    }

    open suspend fun uploadPhoto(
        sessionId: String,
        jpegBytes: ByteArray,
        filename: String = "saha_pano.jpg",
        photoType: String = "pano",
    ): VisionAnalyzeResult = withContext(Dispatchers.IO) {
        try {
            val typeBody = photoType.toRequestBody("text/plain".toMediaType())
            val fileBody = jpegBytes.toRequestBody("image/jpeg".toMediaType())
            val part = MultipartBody.Part.createFormData("file", filename, fileBody)
            val resp = api.uploadPhoto(sessionId, typeBody, part)
            val eval = mapEvaluation(resp.evaluation)
            offlineDb?.upsertSessionCache(sessionId, "", eval.decisionCode, eval.score)
            VisionAnalyzeResult(
                model = resp.model,
                sha256 = resp.photoSha256,
                evaluation = eval,
            )
        } catch (e: Exception) {
            val ctx = appContext
            if (offlineDb != null && ctx != null) {
                val queueDir = File(ctx.filesDir, "offline_queue").apply { mkdirs() }
                val target = File(queueDir, "${sessionId}_${System.currentTimeMillis()}_$filename")
                target.writeBytes(jpegBytes)
                offlineDb.enqueueSync(SyncWorker.TASK_PHOTO_UPLOAD, sessionId, photoType, target.absolutePath)
                SyncWorker.enqueue(ctx)
            }
            throw e
        }
    }

    open suspend fun submitK1(
        sessionId: String,
        earthOhm: Double?,
        megerMOhm: Double?,
        rcdResult: String?,
    ): EvaluationSummary = withContext(Dispatchers.IO) {
        val request = EvidenceRequestDto(
            measurements = K1MeasurementsDto(
                earthResistanceOhm = earthOhm,
                megerInsulationMohm = megerMOhm,
                rcdTestResult = rcdResult?.takeIf { it.isNotBlank() },
            ),
        )
        try {
            val resp = api.submitEvidence(sessionId, request)
            val eval = mapEvaluation(resp.evaluation)
            offlineDb?.upsertSessionCache(sessionId, "", eval.decisionCode, eval.score)
            eval
        } catch (e: Exception) {
            val ctx = appContext
            if (offlineDb != null && ctx != null) {
                val payload = json.encodeToString(EvidenceRequestDto.serializer(), request)
                offlineDb.enqueueSync(SyncWorker.TASK_K1_EVIDENCE, sessionId, payload)
                SyncWorker.enqueue(ctx)
            }
            throw e
        }
    }

    open suspend fun fetchReport(
        sessionId: String,
        lang: String,
        level: String,
        narrate: Boolean = true,
    ): ReportResult = withContext(Dispatchers.IO) {
        try {
            val resp = api.getReport(sessionId, level, lang, narrate)
            val markdown = resp.narratedMarkdown?.takeIf { it.isNotBlank() } ?: resp.reportMarkdown
            offlineDb?.cacheReport(sessionId, markdown)
            ReportResult(
                targetLang = resp.targetLang,
                level = resp.level,
                model = resp.narrationModel,
                markdown = markdown,
            )
        } catch (e: Exception) {
            val cached = offlineDb?.getCachedReport(sessionId)
            if (cached != null) {
                return@withContext ReportResult(
                    targetLang = lang,
                    level = level,
                    model = "offline-cache",
                    markdown = cached,
                )
            }
            throw e
        }
    }

    open suspend fun uploadDocument(
        documentType: String,
        fileBytes: ByteArray,
        filename: String,
        mimeType: String,
    ): DocumentDto? = withContext(Dispatchers.IO) {
        val typeBody = documentType.toRequestBody("text/plain".toMediaType())
        val fileBody = fileBytes.toRequestBody(mimeType.toMediaType())
        val part = MultipartBody.Part.createFormData("file", filename, fileBody)
        api.uploadDocument(typeBody, part).document
    }

    open suspend fun myDocuments(): List<DocumentDto> = withContext(Dispatchers.IO) {
        api.myDocuments().documents
    }

    fun pendingSyncCount(): Int = offlineDb?.getPendingSyncItems()?.size ?: 0

    internal fun mapEvaluation(dto: EvaluationDto): EvaluationSummary = EvaluationSummary(
        decisionCode = dto.decisionCode,
        statusLabel = dto.statusLabel,
        score = dto.score,
        k1Complete = dto.k1Complete,
        missingK1 = dto.missingK1Fields,
        findings = dto.findings.map {
            FindingItem(
                category = it.category,
                code = it.code,
                title = it.title,
                detail = it.detail,
                standard = it.standard,
                evidenceTier = it.evidenceTier,
            )
        },
    )

    companion object {
        private val defaultJson = Json { ignoreUnknownKeys = true; isLenient = true; encodeDefaults = true }

        private fun defaultApi(rawBaseUrl: String): SahaKararApi {
            val base = if (rawBaseUrl.endsWith("/")) rawBaseUrl else "$rawBaseUrl/"
            val client = OkHttpClient.Builder()
                .connectTimeout(20, TimeUnit.SECONDS)
                .readTimeout(95, TimeUnit.SECONDS)
                .build()
            return Retrofit.Builder()
                .baseUrl(base)
                .client(client)
                .addConverterFactory(defaultJson.asConverterFactory("application/json; charset=utf-8".toMediaType()))
                .build()
                .create(SahaKararApi::class.java)
        }
    }
}

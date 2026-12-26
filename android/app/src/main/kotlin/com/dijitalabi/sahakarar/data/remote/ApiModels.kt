package com.dijitalabi.sahakarar.data.remote

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class VisionProviderDto(
    val provider: String = "",
    val model: String = "",
    val configured: Boolean = false,
)

@Serializable
data class HealthResponseDto(
    val status: String = "",
    @SerialName("deployment_profile") val deploymentProfile: String = "oracle-core",
    @SerialName("geofence_mode") val geofenceMode: String = "strict",
    @SerialName("vision_chain") val visionChain: List<VisionProviderDto> = emptyList(),
)

@Serializable
data class LoginRequestDto(
    val email: String,
    val password: String,
)

@Serializable
data class RegisterRequestDto(
    val email: String,
    val password: String,
    val role: String = "alici",
)

@Serializable
data class TokenResponseDto(
    @SerialName("access_token") val accessToken: String = "",
    @SerialName("refresh_token") val refreshToken: String = "",
    @SerialName("token_type") val tokenType: String = "bearer",
    @SerialName("requires_2fa") val requires2Fa: Boolean = false,
)

@Serializable
data class RefreshRequestDto(
    @SerialName("refresh_token") val refreshToken: String,
)

@Serializable
data class TwoFaVerifyRequestDto(
    val code: String,
)

@Serializable
data class UserMeResponseDto(
    val id: Int = 0,
    val email: String = "",
    val role: String = "alici",
    @SerialName("is_active") val isActive: Boolean = true,
    @SerialName("is_verified") val isVerified: Boolean = false,
    @SerialName("is_2fa_enabled") val is2FaEnabled: Boolean = false,
    @SerialName("subscription_status") val subscriptionStatus: String = "trial",
    @SerialName("plan_code") val planCode: String? = null,
    @SerialName("trial_ends_at") val trialEndsAt: String? = null,
    @SerialName("document_status") val documentStatus: String = "none",
)

@Serializable
data class CreateSessionRequestDto(
    val address: String,
    @SerialName("user_role") val userRole: String,
    @SerialName("facility_class") val facilityClass: String = "konut",
    @SerialName("earthing_system") val earthingSystem: String = "TT",
    @SerialName("supply_phase") val supplyPhase: String = "1F_230V",
    @SerialName("client_platform") val clientPlatform: String = "android",
)

@Serializable
data class LocationGateDto(
    val allowed: Boolean = false,
    val status: String = "UNKNOWN",
    @SerialName("location_stamp") val locationStamp: String = "TEST_MODE_LOCATION_UNVERIFIED",
)

@Serializable
data class CreateSessionResponseDto(
    @SerialName("session_id") val sessionId: String,
    @SerialName("user_role") val userRole: String = "eksper",
    @SerialName("default_report_level") val defaultReportLevel: String = "L2",
    @SerialName("location_gate") val locationGate: LocationGateDto? = null,
)

@Serializable
data class SessionListItemDto(
    @SerialName("session_id") val sessionId: String,
    val address: String = "",
    @SerialName("facility_class") val facilityClass: String = "konut",
    @SerialName("user_role") val userRole: String = "alici",
    @SerialName("decision_code") val decisionCode: String? = null,
    val score: Int? = null,
    @SerialName("has_k1") val hasK1: Boolean = false,
    @SerialName("updated_at") val updatedAt: String = "",
)

@Serializable
data class SessionListResponseDto(
    val count: Int = 0,
    val sessions: List<SessionListItemDto> = emptyList(),
)

@Serializable
data class LocationCheckRequestDto(
    @SerialName("declared_lat") val declaredLat: Double,
    @SerialName("declared_lon") val declaredLon: Double,
    @SerialName("gps_lat") val gpsLat: Double,
    @SerialName("gps_lon") val gpsLon: Double,
    @SerialName("gps_accuracy_m") val gpsAccuracyM: Double? = null,
)

@Serializable
data class LocationCheckResponseDto(
    @SerialName("location_gate") val locationGate: LocationGateDto? = null,
)

@Serializable
data class FindingDto(
    val category: String = "C",
    val code: String = "",
    val title: String = "",
    val detail: String = "",
    val standard: String = "",
    @SerialName("evidence_tier") val evidenceTier: String = "K2",
)

@Serializable
data class EvaluationDto(
    @SerialName("decision_code") val decisionCode: String = "KARAR-2",
    @SerialName("status_label") val statusLabel: String = "VERİ YETERSİZ",
    val score: Int? = null,
    @SerialName("k1_complete") val k1Complete: Boolean = false,
    @SerialName("missing_k1_fields") val missingK1Fields: List<String> = emptyList(),
    val findings: List<FindingDto> = emptyList(),
)

@Serializable
data class VisionUploadResponseDto(
    val model: String = "vision",
    @SerialName("photo_sha256") val photoSha256: String = "",
    val evaluation: EvaluationDto,
)

@Serializable
data class K1MeasurementsDto(
    @SerialName("earth_resistance_ohm") val earthResistanceOhm: Double? = null,
    @SerialName("meger_insulation_mohm") val megerInsulationMohm: Double? = null,
    @SerialName("rcd_test_result") val rcdTestResult: String? = null,
)

@Serializable
data class EvidenceRequestDto(
    val measurements: K1MeasurementsDto,
)

@Serializable
data class EvidenceResponseDto(
    val evaluation: EvaluationDto,
)

@Serializable
data class ReportResponseDto(
    @SerialName("target_lang") val targetLang: String = "tr",
    val level: String = "L2",
    @SerialName("narration_model") val narrationModel: String = "deterministik",
    @SerialName("narrated_markdown") val narratedMarkdown: String? = null,
    @SerialName("report_markdown") val reportMarkdown: String = "",
)

@Serializable
data class DocumentDto(
    val id: Int = 0,
    @SerialName("document_type") val documentType: String = "",
    val status: String = "beklemede",
    @SerialName("rejection_reason") val rejectionReason: String? = null,
    val sha256: String = "",
    @SerialName("created_at") val createdAt: String? = null,
)

@Serializable
data class MyDocumentsResponseDto(
    val count: Int = 0,
    val documents: List<DocumentDto> = emptyList(),
)

@Serializable
data class UploadDocumentResponseDto(
    val message: String = "",
    val document: DocumentDto? = null,
)

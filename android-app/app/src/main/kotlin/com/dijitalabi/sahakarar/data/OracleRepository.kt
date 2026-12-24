package com.dijitalabi.sahakarar.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.BufferedOutputStream
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL
import java.util.UUID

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

class OracleRepository(
    private val baseUrl: String = "http://92.6.72.58:8080",
) {
    suspend fun checkHealth(): String = withContext(Dispatchers.IO) {
        val json = getJson("$baseUrl/health")
        val profile = json.optString("deployment_profile", "oracle-core")
        val mode = json.optString("geofence_mode", "test_bypass")
        val chain = json.optJSONArray("vision_chain")
        val count = chain?.length() ?: 0
        "Canlı ($profile · $count Vision · $mode)"
    }

    suspend fun createSession(
        address: String,
        userRole: String,
        clientPlatform: String,
        earthingSystem: String = "TT",
        supplyPhase: String = "1F_230V",
    ): SessionStartResult = withContext(Dispatchers.IO) {
        val body = JSONObject().apply {
            put("address", address)
            put("user_role", userRole)
            put("facility_class", "konut")
            put("earthing_system", earthingSystem)
            put("supply_phase", supplyPhase)
            put("client_platform", clientPlatform)
        }
        val json = postJson("$baseUrl/api/v1/sessions", body)
        val gate = json.optJSONObject("location_gate")
        SessionStartResult(
            sessionId = json.getString("session_id"),
            userRole = json.optString("user_role", userRole),
            defaultLevel = json.optString("default_report_level", "L2"),
            locationStamp = gate?.optString("location_stamp", "TEST_MODE_LOCATION_UNVERIFIED")
                ?: "TEST_MODE_LOCATION_UNVERIFIED",
        )
    }

    suspend fun verifyLocation(
        sessionId: String,
        latitude: Double,
        longitude: Double,
        accuracyMeters: Float?,
    ): LocationGateResult = withContext(Dispatchers.IO) {
        val body = JSONObject().apply {
            put("declared_lat", latitude)
            put("declared_lon", longitude)
            put("gps_lat", latitude)
            put("gps_lon", longitude)
            if (accuracyMeters != null) put("gps_accuracy_m", accuracyMeters.toDouble())
        }
        val json = postJson("$baseUrl/api/v1/sessions/$sessionId/location", body)
        val gate = json.optJSONObject("location_gate")
        LocationGateResult(
            allowed = gate?.optBoolean("allowed", false) ?: false,
            status = gate?.optString("status", "UNKNOWN") ?: "UNKNOWN",
            locationStamp = gate?.optString("location_stamp", "TEST_MODE_LOCATION_UNVERIFIED")
                ?: "TEST_MODE_LOCATION_UNVERIFIED",
        )
    }

    suspend fun uploadPhoto(
        sessionId: String,
        jpegBytes: ByteArray,
        filename: String = "saha_pano.jpg",
        photoType: String = "pano",
    ): VisionAnalyzeResult = withContext(Dispatchers.IO) {
        val boundary = "----SahaKararBoundary${UUID.randomUUID().toString().replace("-", "")}"
        val conn = (URL("$baseUrl/api/v1/sessions/$sessionId/vision/upload").openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"
            doOutput = true
            connectTimeout = 20_000
            readTimeout = 95_000
            setRequestProperty("Content-Type", "multipart/form-data; boundary=$boundary")
        }

        BufferedOutputStream(conn.outputStream).use { out ->
            out.write("--$boundary\r\n".toByteArray())
            out.write("Content-Disposition: form-data; name=\"photo_type\"\r\n\r\n".toByteArray())
            out.write("$photoType\r\n".toByteArray())

            out.write("--$boundary\r\n".toByteArray())
            out.write("Content-Disposition: form-data; name=\"file\"; filename=\"$filename\"\r\n".toByteArray())
            out.write("Content-Type: image/jpeg\r\n\r\n".toByteArray())
            out.write(jpegBytes)
            out.write("\r\n--$boundary--\r\n".toByteArray())
            out.flush()
        }

        val json = readResponseJson(conn)
        VisionAnalyzeResult(
            model = json.optString("model", "vision"),
            sha256 = json.optString("photo_sha256", ""),
            evaluation = parseEvaluation(json.getJSONObject("evaluation")),
        )
    }

    suspend fun submitK1(
        sessionId: String,
        earthOhm: Double?,
        megerMOhm: Double?,
        rcdResult: String?,
    ): EvaluationSummary = withContext(Dispatchers.IO) {
        val meas = JSONObject()
        if (earthOhm != null) meas.put("earth_resistance_ohm", earthOhm)
        if (megerMOhm != null) meas.put("meger_insulation_mohm", megerMOhm)
        if (!rcdResult.isNullOrBlank()) meas.put("rcd_test_result", rcdResult)

        val body = JSONObject().put("measurements", meas)
        val json = postJson("$baseUrl/api/v1/sessions/$sessionId/evidence", body)
        parseEvaluation(json.getJSONObject("evaluation"))
    }

    suspend fun uploadPlan(
        sessionId: String,
        planBytes: ByteArray,
        filename: String = "kat_plani.jpg",
    ): Map<String, Any> = withContext(Dispatchers.IO) {
        val boundary = "----SahaKararPlan${UUID.randomUUID().toString().replace("-", "")}"
        val conn = (URL("$baseUrl/api/v1/sessions/$sessionId/plan/upload").openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"
            doOutput = true
            connectTimeout = 20_000
            readTimeout = 95_000
            setRequestProperty("Content-Type", "multipart/form-data; boundary=$boundary")
        }

        BufferedOutputStream(conn.outputStream).use { out ->
            out.write("--$boundary\r\n".toByteArray())
            out.write("Content-Disposition: form-data; name=\"file\"; filename=\"$filename\"\r\n".toByteArray())
            out.write("Content-Type: image/jpeg\r\n\r\n".toByteArray())
            out.write(planBytes)
            out.write("\r\n--$boundary--\r\n".toByteArray())
            out.flush()
        }

        val json = readResponseJson(conn)
        val map = mutableMapOf<String, Any>()
        val keys = json.keys()
        while (keys.hasNext()) {
            val k = keys.next()
            map[k] = json.get(k)
        }
        map
    }

    suspend fun fetchReport(
        sessionId: String,
        lang: String,
        level: String,
        narrate: Boolean = true,
    ): ReportResult = withContext(Dispatchers.IO) {
        val url = "$baseUrl/api/v1/sessions/$sessionId/report?level=$level&lang=$lang&narrate=$narrate"
        val json = getJson(url, readTimeoutMs = 70_000)
        val narrated = json.optString("narrated_markdown", "")
        val fallback = json.optString("report_markdown", "")
        ReportResult(
            targetLang = json.optString("target_lang", lang),
            level = json.optString("level", level),
            model = json.optString("narration_model", "deterministik"),
            markdown = narrated.ifBlank { fallback },
        )
    }

    private fun parseEvaluation(evalObj: JSONObject): EvaluationSummary {
        val findingsArr = evalObj.optJSONArray("findings")
        val findings = buildList {
            if (findingsArr != null) {
                for (i in 0 until findingsArr.length()) {
                    val f = findingsArr.getJSONObject(i)
                    add(
                        FindingItem(
                            category = f.optString("category", "C"),
                            code = f.optString("code", ""),
                            title = f.optString("title", ""),
                            detail = f.optString("detail", ""),
                            standard = f.optString("standard", ""),
                            evidenceTier = f.optString("evidence_tier", "K2"),
                        )
                    )
                }
            }
        }
        val missingArr = evalObj.optJSONArray("missing_k1_fields")
        val missing = buildList {
            if (missingArr != null) {
                for (i in 0 until missingArr.length()) {
                    add(missingArr.getString(i))
                }
            }
        }
        val scoreVal = if (evalObj.has("score") && !evalObj.isNull("score")) evalObj.optInt("score") else null
        return EvaluationSummary(
            decisionCode = evalObj.optString("decision_code", "KARAR-2"),
            statusLabel = evalObj.optString("status_label", "VERİ YETERSİZ"),
            score = scoreVal,
            k1Complete = evalObj.optBoolean("k1_complete", false),
            missingK1 = missing,
            findings = findings,
        )
    }

    private fun getJson(urlStr: String, readTimeoutMs: Int = 25_000): JSONObject {
        val conn = (URL(urlStr).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = 15_000
            readTimeout = readTimeoutMs
        }
        return readResponseJson(conn)
    }

    private fun postJson(urlStr: String, payload: JSONObject): JSONObject {
        val conn = (URL(urlStr).openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"
            doOutput = true
            connectTimeout = 15_000
            readTimeout = 45_000
            setRequestProperty("Content-Type", "application/json; charset=utf-8")
        }
        conn.outputStream.use { it.write(payload.toString().toByteArray(Charsets.UTF_8)) }
        return readResponseJson(conn)
    }

    private fun readResponseJson(conn: HttpURLConnection): JSONObject {
        val code = conn.responseCode
        val stream = if (code in 200..299) conn.inputStream else conn.errorStream
        val text = BufferedReader(InputStreamReader(stream, Charsets.UTF_8)).use { it.readText() }
        if (code !in 200..299) {
            throw IllegalStateException("Sunucu hatası ($code): ${text.take(220)}")
        }
        return JSONObject(text)
    }
}

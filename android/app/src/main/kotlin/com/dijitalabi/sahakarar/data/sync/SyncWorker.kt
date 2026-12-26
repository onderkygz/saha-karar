package com.dijitalabi.sahakarar.data.sync

import android.content.Context
import android.util.Log
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import com.dijitalabi.sahakarar.data.remote.EvidenceRequestDto
import com.dijitalabi.sahakarar.di.AppContainer
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File
import java.util.concurrent.TimeUnit

/**
 * Bağlantı geldiğinde bekleyen K1 ölçüm ve fotoğraf kayıtlarını sunucuya gönderen
 * WorkManager senkron işçisi.
 */
class SyncWorker(
    appContext: Context,
    params: WorkerParameters,
) : CoroutineWorker(appContext, params) {

    private val json = Json { ignoreUnknownKeys = true }

    override suspend fun doWork(): Result {
        val container = AppContainer.getInstance(applicationContext)
        val db = container.offlineDb
        val api = container.api
        val items = db.getPendingSyncItems()
        if (items.isEmpty()) return Result.success()

        var anyRetry = false
        for (item in items) {
            try {
                when (item.taskType) {
                    TASK_K1_EVIDENCE -> {
                        val req = json.decodeFromString(EvidenceRequestDto.serializer(), item.payloadJson)
                        val resp = api.submitEvidence(item.sessionId, req)
                        db.upsertSessionCache(
                            item.sessionId,
                            "",
                            resp.evaluation.decisionCode,
                            resp.evaluation.score,
                        )
                        db.deletePendingSync(item.id)
                    }
                    TASK_PHOTO_UPLOAD -> {
                        val path = item.filePath
                        val file = path?.let { File(it) }
                        if (file == null || !file.exists()) {
                            db.deletePendingSync(item.id)
                            continue
                        }
                        val typeBody = item.payloadJson.toRequestBody("text/plain".toMediaType())
                        val part = MultipartBody.Part.createFormData(
                            "file",
                            file.name,
                            file.asRequestBody("image/jpeg".toMediaType()),
                        )
                        val resp = api.uploadPhoto(item.sessionId, typeBody, part)
                        db.upsertSessionCache(
                            item.sessionId,
                            "",
                            resp.evaluation.decisionCode,
                            resp.evaluation.score,
                        )
                        db.deletePendingSync(item.id)
                        file.delete()
                    }
                    else -> db.deletePendingSync(item.id)
                }
            } catch (e: Exception) {
                Log.w(TAG, "Senkron hatası (id=${item.id}): ${e.message}")
                db.incrementRetry(item.id)
                anyRetry = true
            }
        }
        return if (anyRetry) Result.retry() else Result.success()
    }

    companion object {
        const val TAG = "SyncWorker"
        const val UNIQUE_WORK_NAME = "saha_karar_offline_sync"
        const val TASK_K1_EVIDENCE = "k1_evidence"
        const val TASK_PHOTO_UPLOAD = "photo_upload"

        fun enqueue(context: Context) {
            val constraints = Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build()
            val req = OneTimeWorkRequestBuilder<SyncWorker>()
                .setConstraints(constraints)
                .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 15, TimeUnit.SECONDS)
                .build()
            WorkManager.getInstance(context).enqueueUniqueWork(
                UNIQUE_WORK_NAME,
                ExistingWorkPolicy.KEEP,
                req,
            )
        }
    }
}

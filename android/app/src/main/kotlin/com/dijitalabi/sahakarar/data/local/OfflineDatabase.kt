package com.dijitalabi.sahakarar.data.local

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

data class PendingSyncEntity(
    val id: Long,
    val taskType: String, // "k1_evidence" | "photo_upload"
    val sessionId: String,
    val payloadJson: String,
    val filePath: String?,
    val createdAtMs: Long,
    val retryCount: Int,
)

data class CachedSessionEntity(
    val sessionId: String,
    val address: String,
    val decisionCode: String?,
    val score: Int?,
    val updatedAtMs: Long,
)

/**
 * Offline-first yerel SQLite katmanı (KSP/Room annotation çatışması olmadan
 * AGP 9.3.3 + Kotlin 2.3.20 ile tam uyumlu).
 */
class OfflineDatabase(context: Context) :
    SQLiteOpenHelper(context, DB_NAME, null, DB_VERSION) {

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL(
            """
            CREATE TABLE pending_sync (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_type TEXT NOT NULL,
                session_id TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                file_path TEXT,
                created_at_ms INTEGER NOT NULL,
                retry_count INTEGER NOT NULL DEFAULT 0
            )
            """.trimIndent(),
        )
        db.execSQL(
            """
            CREATE TABLE cached_sessions (
                session_id TEXT PRIMARY KEY,
                address TEXT NOT NULL,
                decision_code TEXT,
                score INTEGER,
                updated_at_ms INTEGER NOT NULL
            )
            """.trimIndent(),
        )
        db.execSQL(
            """
            CREATE TABLE cached_reports (
                session_id TEXT PRIMARY KEY,
                markdown TEXT NOT NULL,
                cached_at_ms INTEGER NOT NULL
            )
            """.trimIndent(),
        )
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        db.execSQL("DROP TABLE IF EXISTS pending_sync")
        db.execSQL("DROP TABLE IF EXISTS cached_sessions")
        db.execSQL("DROP TABLE IF EXISTS cached_reports")
        onCreate(db)
    }

    fun enqueueSync(taskType: String, sessionId: String, payloadJson: String, filePath: String? = null): Long {
        val values = ContentValues().apply {
            put("task_type", taskType)
            put("session_id", sessionId)
            put("payload_json", payloadJson)
            put("file_path", filePath)
            put("created_at_ms", System.currentTimeMillis())
            put("retry_count", 0)
        }
        return writableDatabase.insert("pending_sync", null, values)
    }

    fun getPendingSyncItems(): List<PendingSyncEntity> {
        val items = mutableListOf<PendingSyncEntity>()
        readableDatabase.rawQuery(
            "SELECT id, task_type, session_id, payload_json, file_path, created_at_ms, retry_count FROM pending_sync ORDER BY id ASC",
            null,
        ).use { cursor ->
            while (cursor.moveToNext()) {
                items.add(
                    PendingSyncEntity(
                        id = cursor.getLong(0),
                        taskType = cursor.getString(1),
                        sessionId = cursor.getString(2),
                        payloadJson = cursor.getString(3),
                        filePath = cursor.getString(4),
                        createdAtMs = cursor.getLong(5),
                        retryCount = cursor.getInt(6),
                    ),
                )
            }
        }
        return items
    }

    fun deletePendingSync(id: Long) {
        writableDatabase.delete("pending_sync", "id = ?", arrayOf(id.toString()))
    }

    fun incrementRetry(id: Long) {
        writableDatabase.execSQL("UPDATE pending_sync SET retry_count = retry_count + 1 WHERE id = ?", arrayOf(id))
    }

    fun upsertSessionCache(sessionId: String, address: String, decisionCode: String?, score: Int?) {
        val values = ContentValues().apply {
            put("session_id", sessionId)
            put("address", address)
            put("decision_code", decisionCode)
            put("score", score)
            put("updated_at_ms", System.currentTimeMillis())
        }
        writableDatabase.insertWithOnConflict("cached_sessions", null, values, SQLiteDatabase.CONFLICT_REPLACE)
    }

    fun getCachedSessions(): List<CachedSessionEntity> {
        val list = mutableListOf<CachedSessionEntity>()
        readableDatabase.rawQuery(
            "SELECT session_id, address, decision_code, score, updated_at_ms FROM cached_sessions ORDER BY updated_at_ms DESC",
            null,
        ).use { cursor ->
            while (cursor.moveToNext()) {
                list.add(
                    CachedSessionEntity(
                        sessionId = cursor.getString(0),
                        address = cursor.getString(1),
                        decisionCode = cursor.getString(2),
                        score = if (cursor.isNull(3)) null else cursor.getInt(3),
                        updatedAtMs = cursor.getLong(4),
                    ),
                )
            }
        }
        return list
    }

    fun cacheReport(sessionId: String, markdown: String) {
        val values = ContentValues().apply {
            put("session_id", sessionId)
            put("markdown", markdown)
            put("cached_at_ms", System.currentTimeMillis())
        }
        writableDatabase.insertWithOnConflict("cached_reports", null, values, SQLiteDatabase.CONFLICT_REPLACE)
    }

    fun getCachedReport(sessionId: String): String? {
        readableDatabase.rawQuery(
            "SELECT markdown FROM cached_reports WHERE session_id = ?",
            arrayOf(sessionId),
        ).use { cursor ->
            return if (cursor.moveToFirst()) cursor.getString(0) else null
        }
    }

    companion object {
        private const val DB_NAME = "saha_karar_offline.db"
        private const val DB_VERSION = 1
    }
}

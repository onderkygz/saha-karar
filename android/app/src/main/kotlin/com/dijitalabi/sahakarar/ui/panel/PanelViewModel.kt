package com.dijitalabi.sahakarar.ui.panel

import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.dijitalabi.sahakarar.data.local.CachedSessionEntity
import com.dijitalabi.sahakarar.data.local.PendingSyncEntity
import com.dijitalabi.sahakarar.data.sync.SyncWorker
import com.dijitalabi.sahakarar.di.AppContainer
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

enum class PanelTab(val title: String) {
    OZET("Özet"), OTURUMLAR("Oturumlar"), KUYRUK("Kuyruk")
}

data class PanelUiState(
    val activeTab: PanelTab = PanelTab.OZET,
    val isLoading: Boolean = true,
    val isOnline: Boolean = false,
    val cachedSessions: List<CachedSessionEntity> = emptyList(),
    val pendingItems: List<PendingSyncEntity> = emptyList(),
    val emergencyVetoActive: Boolean = false,
    val syncMessage: String? = null,
    val errorMessage: String? = null,
    val lastRefreshedMs: Long? = null,
) {
    val pendingCount: Int get() = pendingItems.size
}

interface PanelOfflineSource {
    suspend fun loadCachedSessions(): List<CachedSessionEntity>
    suspend fun loadPendingItems(): List<PendingSyncEntity>
    fun isNetworkConnected(): Boolean
    fun enqueueSync()
}

class DefaultPanelOfflineSource(context: Context) : PanelOfflineSource {
    private val app = context.applicationContext
    private val db get() = AppContainer.getInstance(app).offlineDb

    override suspend fun loadCachedSessions() = withContext(Dispatchers.IO) { db.getCachedSessions() }
    override suspend fun loadPendingItems() = withContext(Dispatchers.IO) { db.getPendingSyncItems() }

    override fun isNetworkConnected(): Boolean = try {
        val manager = app.getSystemService(ConnectivityManager::class.java)
        val caps = manager?.getNetworkCapabilities(manager.activeNetwork)
        caps?.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) == true &&
            caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED)
    } catch (_: RuntimeException) {
        false
    }

    override fun enqueueSync() = SyncWorker.enqueue(app)
}

class PanelViewModel(private val source: PanelOfflineSource) : ViewModel() {
    private val state = MutableStateFlow(PanelUiState())
    val uiState = state.asStateFlow()
    private var refreshJob: Job? = null
    private var feedbackJob: Job? = null

    init {
        refresh()
    }

    fun refresh() {
        refreshJob?.cancel()
        refreshJob = viewModelScope.launch {
            state.update { it.copy(isLoading = true, errorMessage = null) }
            try {
                val online = source.isNetworkConnected()
                state.update { it.copy(isOnline = online) }
                val sessions = source.loadCachedSessions()
                val pending = source.loadPendingItems()
                state.update {
                    it.copy(
                        cachedSessions = sessions,
                        pendingItems = pending,
                        lastRefreshedMs = System.currentTimeMillis(),
                        isLoading = false,
                    )
                }
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                state.update { it.copy(isLoading = false, errorMessage = "Yerel kayıtlar okunamadı.") }
            }
        }
    }

    fun selectTab(tab: PanelTab) {
        state.update { it.copy(activeTab = tab) }
    }

    fun triggerSyncNow() {
        if (state.value.emergencyVetoActive) return
        try {
            val online = source.isNetworkConnected()
            source.enqueueSync()
            showFeedback(if (online) "Senkronizasyon istendi." else "Bağlantı bekleniyor.")
            refresh()
        } catch (_: Exception) {
            showFeedback("Senkronizasyon başlatılamadı.")
        }
    }

    private fun showFeedback(message: String) {
        feedbackJob?.cancel()
        state.update { it.copy(syncMessage = message) }
        feedbackJob = viewModelScope.launch {
            delay(5000)
            state.update { it.copy(syncMessage = null) }
        }
    }

    fun toggleEmergencyVeto() {
        state.update { it.copy(emergencyVetoActive = !it.emergencyVetoActive) }
    }

    fun clearMessage() {
        state.update { it.copy(syncMessage = null, errorMessage = null) }
    }

    companion object {
        fun factory(context: Context): ViewModelProvider.Factory =
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T =
                    PanelViewModel(DefaultPanelOfflineSource(context)) as T
            }
    }
}

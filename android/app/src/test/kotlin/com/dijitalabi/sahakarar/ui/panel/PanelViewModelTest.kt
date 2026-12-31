package com.dijitalabi.sahakarar.ui.panel

import com.dijitalabi.sahakarar.data.local.CachedSessionEntity
import com.dijitalabi.sahakarar.data.local.PendingSyncEntity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class PanelViewModelTest {
    private class FakeSource : PanelOfflineSource {
        val sessions = listOf(CachedSessionEntity("s1", "Ankara", null, null, 1L))
        var pending = listOf(PendingSyncEntity(1L, "photo_upload", "s1", "{}", null, 2L, 3))
        var online = true
        var failRead = false
        var calls = 0

        override suspend fun loadCachedSessions() = sessions
        override suspend fun loadPendingItems(): List<PendingSyncEntity> {
            check(!failRead)
            return pending
        }
        override fun isNetworkConnected() = online
        override fun enqueueSync() {
            calls++
        }
    }

    private val source = FakeSource()
    private lateinit var model: PanelViewModel
    private val state get() = model.uiState.value

    @Before
    fun setup() {
        Dispatchers.setMain(UnconfinedTestDispatcher())
        model = PanelViewModel(source)
    }

    @After
    fun teardown() = Dispatchers.resetMain()

    @Test
    fun initialLoad() {
        assertEquals(source.sessions, state.cachedSessions)
        assertEquals(source.pending, state.pendingItems)
        assertEquals(1, state.pendingCount)
        assertTrue(state.isOnline)
        assertFalse(state.isLoading)
        assertNotNull(state.lastRefreshedMs)
    }

    @Test
    fun changesTabs() {
        assertEquals(PanelTab.OZET, state.activeTab)
        model.selectTab(PanelTab.OTURUMLAR)
        assertEquals(PanelTab.OTURUMLAR, state.activeTab)
        model.selectTab(PanelTab.KUYRUK)
        assertEquals(PanelTab.KUYRUK, state.activeTab)
    }

    @Test
    fun requestsSyncAndClearsFeedback() {
        model.triggerSyncNow()
        assertEquals(1, source.calls)
        assertNotNull(state.syncMessage)
        model.clearMessage()
        assertNull(state.syncMessage)
    }

    @Test
    fun offlineSyncWaitsForNetwork() {
        source.online = false
        model.refresh()
        model.triggerSyncNow()
        assertFalse(state.isOnline)
        assertEquals(1, source.calls)
        assertEquals("Bağlantı bekleniyor.", state.syncMessage)
        assertEquals(1, state.pendingCount)
    }

    @Test
    fun vetoSurvivesRefreshAndBlocksManualSyncUntilResolved() {
        assertFalse(state.emergencyVetoActive)
        model.toggleEmergencyVeto()
        model.refresh()
        model.triggerSyncNow()
        assertTrue(state.emergencyVetoActive)
        assertEquals(0, source.calls)
        model.toggleEmergencyVeto()
        assertFalse(state.emergencyVetoActive)
    }

    @Test
    fun failedRefreshKeepsSnapshotAndAllowsRetry() {
        source.failRead = true
        model.refresh()
        assertNotNull(state.errorMessage)
        assertFalse(state.isLoading)
        assertEquals(1, state.pendingCount)
        source.failRead = false
        source.pending = emptyList()
        model.refresh()
        assertNull(state.errorMessage)
        assertEquals(0, state.pendingCount)
    }
}

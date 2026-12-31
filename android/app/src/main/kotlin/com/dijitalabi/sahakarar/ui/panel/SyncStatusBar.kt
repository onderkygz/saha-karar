package com.dijitalabi.sahakarar.ui.panel

import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalInspectionMode
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.repeatOnLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.work.WorkManager
import com.dijitalabi.sahakarar.data.sync.SyncWorker
import com.dijitalabi.sahakarar.ui.theme.SahaTheme
import kotlinx.coroutines.awaitCancellation
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.launch

@Composable
internal fun CompactSyncStatusBar() {
    if (LocalInspectionMode.current) {
        SyncStatusBar(PanelUiState(), {}, compact = true)
        return
    }
    val model: PanelViewModel = viewModel(factory = PanelViewModel.factory(LocalContext.current))
    val state by model.uiState.collectAsStateWithLifecycle()
    ObserveSync(model)
    SyncStatusBar(state, model::triggerSyncNow, compact = true)
}

@Composable
internal fun ObserveSync(model: PanelViewModel) {
    val app = LocalContext.current.applicationContext
    val owner = LocalLifecycleOwner.current
    LaunchedEffect(owner, model) {
        owner.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            model.refresh()
            val work = runCatching { WorkManager.getInstance(app) }.getOrNull()
            if (work != null) launch {
                work.getWorkInfosForUniqueWorkFlow(SyncWorker.UNIQUE_WORK_NAME)
                    .drop(1) // Resumed durumuna girişte ilk okuma zaten yapıldı.
                    .catch { model.refresh() }
                    .collect { model.refresh() }
            }
            val manager = runCatching { app.getSystemService(ConnectivityManager::class.java) }.getOrNull()
            val callback = object : ConnectivityManager.NetworkCallback() {
                override fun onLost(network: Network) {
                    launch { model.refresh() }
                }

                override fun onCapabilitiesChanged(network: Network, caps: NetworkCapabilities) {
                    val online = caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED) &&
                        caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                    if (online != model.uiState.value.isOnline) launch { model.refresh() }
                }
            }
            if (manager != null && runCatching { manager.registerDefaultNetworkCallback(callback) }.isSuccess) {
                try {
                    awaitCancellation()
                } finally {
                    runCatching { manager.unregisterNetworkCallback(callback) }
                }
            }
        }
    }
}

@Composable
fun SyncStatusBar(state: PanelUiState, onSync: () -> Unit, compact: Boolean = false) {
    val c = SahaTheme.colors
    val available = state.lastRefreshedMs != null && state.errorMessage == null
    val count = if (available) state.pendingCount.toString() else "—"
    val label = when {
        state.lastRefreshedMs == null && state.isLoading -> "Kontrol ediliyor"
        state.isOnline -> "Çevrimiçi"
        else -> "Çevrimdışı"
    }
    Surface(
        color = c.displayScreen,
        contentColor = c.displayText,
        shape = RoundedCornerShape(if (compact) 0.dp else 10.dp),
        border = BorderStroke(1.dp, c.displayBorder),
    ) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = if (compact) 4.dp else 10.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Box(Modifier.size(10.dp).background(if (state.isOnline) c.ledActive else c.ledIdle, CircleShape))
                Column(Modifier.weight(1f)) {
                    Text(label, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                    if (compact) {
                        Text(
                            "Bekleyen · $count",
                            Modifier.background(c.accent, RoundedCornerShape(4.dp)).padding(horizontal = 6.dp),
                            color = c.onAccent,
                            fontSize = 12.sp,
                            lineHeight = 16.sp,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                }
                if (compact) {
                    SyncButton(onSync, Modifier.weight(1.2f))
                } else {
                    Surface(color = c.accent, contentColor = c.onAccent, shape = RoundedCornerShape(6.dp)) {
                        Text("Bekleyen · $count", Modifier.padding(8.dp, 4.dp), fontWeight = FontWeight.Bold)
                    }
                }
            }
            if (!compact) {
                Spacer(Modifier.height(8.dp))
                SyncButton(onSync, Modifier.fillMaxWidth())
            }
            val message = if (compact) state.errorMessage ?: state.syncMessage else state.syncMessage
            message?.let {
                Text(it, Modifier.semantics { liveRegion = LiveRegionMode.Polite }, fontSize = 13.sp)
            }
        }
    }
}

@Composable
private fun SyncButton(onSync: () -> Unit, modifier: Modifier) {
    val c = SahaTheme.colors
    Surface(
        onClick = onSync,
        modifier = modifier.heightIn(min = 48.dp),
        color = c.cardSecondary,
        contentColor = c.inkPrimary,
        shape = RoundedCornerShape(6.dp),
    ) {
        Box(contentAlignment = Alignment.Center) {
            Text("Şimdi Senkronize Et", fontWeight = FontWeight.Bold, fontSize = 13.sp, textAlign = TextAlign.Center)
        }
    }
}

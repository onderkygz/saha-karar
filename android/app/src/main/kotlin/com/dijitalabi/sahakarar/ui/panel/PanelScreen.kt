package com.dijitalabi.sahakarar.ui.panel

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.dijitalabi.sahakarar.ui.theme.SahaTheme

@Composable
fun PanelScreen(
    isDarkMode: Boolean,
    onToggleDarkMode: () -> Unit,
    onMain: () -> Unit,
    onAuth: () -> Unit,
    onDocuments: () -> Unit,
    model: PanelViewModel = viewModel(factory = PanelViewModel.factory(LocalContext.current)),
) {
    val state by model.uiState.collectAsStateWithLifecycle()
    val c = SahaTheme.colors
    ObserveSync(model)
    BackHandler(enabled = state.emergencyVetoActive) {}
    Column(
        Modifier.fillMaxSize().background(c.background).safeDrawingPadding().padding(12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        if (state.emergencyVetoActive) {
            EmergencyStop(model::toggleEmergencyVeto)
            return@Column
        }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Column(Modifier.weight(1f)) {
                Text("SAHA KARAR", fontSize = 20.sp, fontWeight = FontWeight.Black, color = c.inkPrimary)
                Text("KOKPİT", letterSpacing = 2.sp, fontSize = 12.sp, color = c.inkMuted)
            }
            PanelKey(if (isDarkMode) "Gündüz" else "Gece", onToggleDarkMode)
            PanelKey("Yeni Ekspertiz", onMain, emphasized = true)
        }
        PanelKey("KARAR-5   /   Acil tehlike bildir", model::toggleEmergencyVeto, Modifier.fillMaxWidth())
        LazyColumn(verticalArrangement = Arrangement.spacedBy(10.dp)) {
            item { SyncStatusBar(state, model::triggerSyncNow) }
            item {
                Row(Modifier.selectableGroup(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    PanelTab.entries.forEach { tab ->
                        val active = state.activeTab == tab
                        PanelKey(
                            tab.title,
                            { model.selectTab(tab) },
                            Modifier.weight(1f).semantics {
                                selected = active
                                role = Role.Tab
                            },
                            emphasized = active,
                        )
                    }
                }
            }
            if (state.activeTab == PanelTab.OZET) {
                item {
                    val ready = state.lastRefreshedMs != null && state.errorMessage == null
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.height(IntrinsicSize.Min)) {
                        Meter("Önbellekli oturum", if (ready) state.cachedSessions.size.toString() else "—")
                        Meter("Bekleyen kuyruk", if (ready) state.pendingCount.toString() else "—")
                        Meter("Bağlantı durumu", when {
                            !ready -> "—"
                            state.isOnline -> "Var"
                            else -> "Yok"
                        })
                    }
                }
                item { RouteCard("01", "Yeni Ekspertiz", "Ölçüm ve saha kaydı", onMain) }
                item { RouteCard("02", "Hesap ve 2FA", "Giriş ve iki adımlı doğrulama", onAuth) }
                item { RouteCard("03", "Mesleki Belge", "Belgeleri görüntüle veya yükle", onDocuments) }
            }
            when {
                state.errorMessage != null -> item {
                    Record("Veri hatası", state.errorMessage.orEmpty())
                }
                state.isLoading -> item { Text("Kayıtlar yükleniyor…", color = c.inkPrimary) }
                state.activeTab == PanelTab.OTURUMLAR -> {
                    if (state.cachedSessions.isEmpty()) item {
                        Record("Henüz oturum yok", "Yerel kayıtlar burada görünecek.")
                    }
                    items(state.cachedSessions, key = { it.sessionId }) { session ->
                        val code = session.decisionCode
                        val score = session.score?.takeUnless { code == "KARAR-6" }
                        Record(
                            session.address.ifBlank { "Oturum" },
                            listOfNotNull(session.sessionId, code, score?.let { "Puan $it" }).joinToString("  ·  "),
                        )
                    }
                }
                state.activeTab == PanelTab.KUYRUK -> {
                    if (state.pendingItems.isEmpty()) item {
                        Record("Kuyruk boş", "Gönderilmeyi bekleyen görev yok.")
                    }
                    items(state.pendingItems, key = { it.id }) { task ->
                        Record(task.taskType, "Oturum ${task.sessionId}\nTekrar sayısı · ${task.retryCount}")
                    }
                }
            }
            item {
                PanelKey(if (state.errorMessage == null) "Yenile" else "Tekrar dene", model::refresh, Modifier.fillMaxWidth())
            }
        }
    }
}

@Composable
private fun EmergencyStop(onResolved: () -> Unit) {
    val c = SahaTheme.colors
    var confirming by remember { mutableStateOf(false) }
    Surface(
        color = c.displayScreen,
        contentColor = c.displayText,
        shape = RoundedCornerShape(10.dp),
        border = BorderStroke(5.dp, c.accent),
        modifier = Modifier.fillMaxSize().semantics { liveRegion = LiveRegionMode.Assertive },
    ) {
        Column(
            Modifier.padding(20.dp).verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(18.dp),
        ) {
            Text("KARAR-5  /  ACİL TEHLİKE", fontWeight = FontWeight.Black, color = c.displayAccent)
            Text("İşlemi durdurun", fontSize = 28.sp, lineHeight = 34.sp, fontWeight = FontWeight.Black)
            Text("Tehlikeli alandan uzaklaşın. Elektrik çarpan kişiye enerji kesilmeden dokunmayın.")
            Text("Yalnızca güvenliyse ana şalterden enerjiyi kesin. 112’yi arayın.", fontWeight = FontWeight.Bold)
            if (confirming) {
                Text("Yetkili kişi tehlikenin giderildiğini doğruladı mı?")
                PanelKey("Hayır, tehlike sürüyor", { confirming = false }, Modifier.fillMaxWidth(), true)
                PanelKey("Evet, doğrulandı", onResolved, Modifier.fillMaxWidth())
            } else {
                PanelKey("Tehlike giderildi", { confirming = true }, Modifier.fillMaxWidth())
            }
        }
    }
}

@Composable
private fun PanelKey(label: String, click: () -> Unit, modifier: Modifier = Modifier, emphasized: Boolean = false) {
    val c = SahaTheme.colors
    Surface(
        onClick = click,
        modifier = modifier.defaultMinSize(minWidth = 48.dp, minHeight = 48.dp),
        shape = RoundedCornerShape(8.dp),
        color = if (emphasized) c.chipSelectedBg else c.chipBg,
        contentColor = if (emphasized) c.chipSelectedInk else c.chipInk,
        border = BorderStroke(1.dp, if (emphasized) c.chipSelectedBorder else c.chipBorder),
        shadowElevation = 2.dp,
    ) {
        Box(Modifier.padding(8.dp), contentAlignment = Alignment.Center) {
            Text(label, fontSize = 13.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center)
        }
    }
}

@Composable
private fun RowScope.Meter(label: String, value: String) {
    val c = SahaTheme.colors
    Surface(
        modifier = Modifier.weight(1f).fillMaxHeight(),
        color = c.displayScreen,
        shape = RoundedCornerShape(8.dp),
        border = BorderStroke(1.dp, c.displayBorder),
    ) {
        Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(value, color = c.displayText, fontFamily = FontFamily.Monospace, fontSize = 23.sp, fontWeight = FontWeight.Bold)
            Box(Modifier.width(24.dp).height(3.dp).background(c.displayAccent))
            Text(label, color = c.displayText, fontSize = 12.sp, lineHeight = 16.sp)
        }
    }
}

@Composable
private fun RouteCard(number: String, title: String, detail: String, click: () -> Unit) {
    val c = SahaTheme.colors
    Surface(
        onClick = click,
        color = c.cardPrimary,
        shape = RoundedCornerShape(10.dp),
        border = BorderStroke(1.dp, c.borderSoft),
        modifier = Modifier.fillMaxWidth().heightIn(min = 60.dp),
    ) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Text(number, color = c.inkMuted, fontFamily = FontFamily.Monospace)
            Column(Modifier.weight(1f).padding(horizontal = 14.dp)) {
                Text(title, color = c.inkPrimary, fontWeight = FontWeight.Bold)
                Text(detail, color = c.inkMuted, fontSize = 13.sp)
            }
            Text("›", color = c.inkPrimary, fontSize = 24.sp)
        }
    }
}

@Composable
private fun Record(title: String, detail: String) {
    val c = SahaTheme.colors
    Column(Modifier.fillMaxWidth().background(c.cardPrimary, RoundedCornerShape(8.dp)).padding(14.dp)) {
        Text(title, color = c.inkPrimary, fontWeight = FontWeight.Bold)
        Text(detail, color = c.inkMuted, fontSize = 14.sp)
    }
}

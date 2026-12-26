package com.dijitalabi.sahakarar.ui.main

import androidx.compose.ui.geometry.Offset
import com.dijitalabi.sahakarar.data.OracleRepository
import com.dijitalabi.sahakarar.data.remote.EvaluationDto
import com.dijitalabi.sahakarar.data.remote.FindingDto
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class MainScreenViewModelTest {
    private val testDispatcher = StandardTestDispatcher()

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun selectRole_updatesReportLevelAndTargetLang() = runTest {
        val vm = MainScreenViewModel(FakeOracleRepository())
        advanceUntilIdle()

        vm.selectRole("alici")
        assertEquals("alici", vm.uiState.value.userRole)
        assertEquals("alici", vm.uiState.value.targetLang)
        assertEquals("L2", vm.uiState.value.reportLevel)

        vm.selectRole("eksper")
        assertEquals("L3", vm.uiState.value.reportLevel)
    }

    @Test
    fun planStrokes_addUndoAndClear() = runTest {
        val vm = MainScreenViewModel(FakeOracleRepository())
        advanceUntilIdle()

        vm.addPlanStroke(listOf(Offset(0f, 0f))) // <2 nokta yoksayılır
        assertTrue(vm.uiState.value.planStrokes.isEmpty())

        vm.addPlanStroke(listOf(Offset(0f, 0f), Offset(10f, 20f)))
        assertEquals(1, vm.uiState.value.planStrokes.size)

        vm.undoPlanStroke()
        assertTrue(vm.uiState.value.planStrokes.isEmpty())

        vm.addPlanStroke(listOf(Offset(1f, 1f), Offset(2f, 2f)))
        vm.clearPlanStrokes()
        assertTrue(vm.uiState.value.planStrokes.isEmpty())
    }

    @Test
    fun repository_mapsEvaluationDtoAccurately() {
        val repo = OracleRepository()
        val mapped = repo.mapEvaluation(
            EvaluationDto(
                decisionCode = "KARAR-4",
                statusLabel = "VERİ YETERSİZ",
                score = null,
                k1Complete = false,
                missingK1Fields = listOf("earth_resistance_ohm"),
                findings = listOf(
                    FindingDto(
                        category = "A",
                        code = "K1-MISSING",
                        title = "Ölçüm eksik",
                        detail = "Topraklama girilmedi",
                        standard = "TS HD 60364-6",
                        evidenceTier = "K1",
                    ),
                ),
            ),
        )
        assertEquals("KARAR-4", mapped.decisionCode)
        assertFalse(mapped.k1Complete)
        assertEquals(listOf("earth_resistance_ohm"), mapped.missingK1)
        assertEquals(1, mapped.findings.size)
    }
}

private class FakeOracleRepository : OracleRepository() {
    override suspend fun checkHealth(): String = "Test OK"
}

package com.dijitalabi.sahakarar.ui.auth

import com.dijitalabi.sahakarar.testdata.FakeOracleRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

/**
 * AuthViewModel birim testleri (F3-C A5).
 */
@OptIn(ExperimentalCoroutinesApi::class)
class AuthViewModelTest {

    private val dispatcher = UnconfinedTestDispatcher()

    @Before
    fun setup() {
        Dispatchers.setMain(dispatcher)
    }

    @After
    fun teardown() {
        Dispatchers.resetMain()
    }

    @Test
    fun `login without 2fa marks authenticated`() {
        val repo = FakeOracleRepository().apply { loginReturnValue = false }
        val vm = AuthViewModel(repo)
        vm.login("kullanici@saha.app", "sifre123")
        assertEquals(1, repo.loginCalls)
        assertEquals(true, vm.uiState.value.isAuthenticated)
        assertEquals(false, vm.uiState.value.requires2Fa)
        assertNull(vm.uiState.value.errorMessage)
    }

    @Test
    fun `login with 2fa requires verification`() {
        val repo = FakeOracleRepository().apply { loginReturnValue = true }
        val vm = AuthViewModel(repo)
        vm.login("kullanici@saha.app", "sifre123")
        assertEquals(true, vm.uiState.value.requires2Fa)
        assertEquals(false, vm.uiState.value.isAuthenticated)
    }

    @Test
    fun `register calls repository`() {
        val repo = FakeOracleRepository()
        val vm = AuthViewModel(repo)
        vm.register("yeni@saha.app", "sifre123")
        assertEquals(1, repo.registerCalls)
        assertNull(vm.uiState.value.errorMessage)
    }

    @Test
    fun `verify2fa marks authenticated`() {
        val repo = FakeOracleRepository()
        val vm = AuthViewModel(repo)
        vm.verify2Fa("123456")
        assertEquals(1, repo.verify2FaCalls)
        assertEquals(true, vm.uiState.value.isAuthenticated)
    }
}

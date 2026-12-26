package com.dijitalabi.sahakarar.ui.documents

import com.dijitalabi.sahakarar.testdata.FakeOracleRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

/**
 * DocumentsViewModel birim testleri (F3-C A5): 10 MB sınırı ve yükleme akışı.
 */
@OptIn(ExperimentalCoroutinesApi::class)
class DocumentsViewModelTest {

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
    fun `refresh loads documents from repository`() {
        val repo = FakeOracleRepository()
        val vm = DocumentsViewModel(repo)
        // init zaten refresh çağırır
        assertEquals(1, repo.myDocumentsCalls)
        assertEquals(emptyList<Any>(), vm.uiState.value.documents)
        assertNull(vm.uiState.value.errorMessage)
    }

    @Test
    fun `upload over 10MB is rejected without calling repository`() {
        val repo = FakeOracleRepository()
        val vm = DocumentsViewModel(repo)
        val oversize = ByteArray((10L * 1024 * 1024 + 1).toInt())
        vm.upload(oversize, "belge.pdf", "application/pdf")
        assertEquals(0, repo.uploadDocumentCalls)
        assertNotNull(vm.uiState.value.errorMessage)
    }

    @Test
    fun `upload within limit calls repository`() {
        val repo = FakeOracleRepository()
        val vm = DocumentsViewModel(repo)
        val small = ByteArray(1024)
        vm.upload(small, "belge.pdf", "application/pdf")
        assertEquals(1, repo.uploadDocumentCalls)
        assertNull(vm.uiState.value.errorMessage)
    }

    @Test
    fun `max bytes constant is 10MB`() {
        assertEquals(10L * 1024 * 1024, DOCUMENT_MAX_BYTES)
    }
}

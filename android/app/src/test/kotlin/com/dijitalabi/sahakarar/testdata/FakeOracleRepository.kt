package com.dijitalabi.sahakarar.testdata

import com.dijitalabi.sahakarar.data.OracleRepository
import com.dijitalabi.sahakarar.data.remote.DocumentDto

/**
 * Birim testleri için sahte OracleRepository (F3-C A5).
 * Ağ çağrısı yapmaz; overridden metodlar kontrollü değer döner.
 */
open class FakeOracleRepository : OracleRepository() {
    var loginCalls = 0
    var loginReturnValue = true
    var registerCalls = 0
    var verify2FaCalls = 0
    var myDocumentsCalls = 0
    var uploadDocumentCalls = 0
    var lastUploadBytes: ByteArray? = null
    var documentsToReturn: List<DocumentDto> = emptyList()

    override suspend fun login(email: String, password: String): Boolean {
        loginCalls++
        return loginReturnValue
    }

    override suspend fun register(email: String, password: String, role: String) {
        registerCalls++
    }

    override suspend fun verify2Fa(code: String) {
        verify2FaCalls++
    }

    override suspend fun myDocuments(): List<DocumentDto> {
        myDocumentsCalls++
        return documentsToReturn
    }

    override suspend fun uploadDocument(
        documentType: String,
        fileBytes: ByteArray,
        filename: String,
        mimeType: String,
    ): DocumentDto? {
        uploadDocumentCalls++
        lastUploadBytes = fileBytes
        return null
    }
}

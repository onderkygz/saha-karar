package com.dijitalabi.sahakarar.data.remote

import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.Call
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part
import retrofit2.http.Path
import retrofit2.http.Query

interface SahaKararApi {
    @GET("health")
    suspend fun health(): HealthResponseDto

    // Auth
    @POST("api/v1/auth/register")
    suspend fun register(@Body request: RegisterRequestDto): Map<String, kotlinx.serialization.json.JsonElement>

    @POST("api/v1/auth/login")
    suspend fun login(@Body request: LoginRequestDto): TokenResponseDto

    @POST("api/v1/auth/refresh")
    fun refreshSync(@Body request: RefreshRequestDto): Call<TokenResponseDto>

    @POST("api/v1/auth/2fa/verify")
    suspend fun verify2Fa(@Body request: TwoFaVerifyRequestDto): Map<String, kotlinx.serialization.json.JsonElement>

    @GET("api/v1/auth/me")
    suspend fun me(): UserMeResponseDto

    // Sessions & Core Ekspertiz
    @GET("api/v1/sessions")
    suspend fun listSessions(
        @Query("limit") limit: Int = 50,
        @Query("offset") offset: Int = 0,
    ): SessionListResponseDto

    @POST("api/v1/sessions")
    suspend fun createSession(@Body request: CreateSessionRequestDto): CreateSessionResponseDto

    @POST("api/v1/sessions/{sessionId}/location")
    suspend fun verifyLocation(
        @Path("sessionId") sessionId: String,
        @Body request: LocationCheckRequestDto,
    ): LocationCheckResponseDto

    @Multipart
    @POST("api/v1/sessions/{sessionId}/vision/upload")
    suspend fun uploadPhoto(
        @Path("sessionId") sessionId: String,
        @Part("photo_type") photoType: RequestBody,
        @Part file: MultipartBody.Part,
    ): VisionUploadResponseDto

    @POST("api/v1/sessions/{sessionId}/evidence")
    suspend fun submitEvidence(
        @Path("sessionId") sessionId: String,
        @Body request: EvidenceRequestDto,
    ): EvidenceResponseDto

    @GET("api/v1/sessions/{sessionId}/report")
    suspend fun getReport(
        @Path("sessionId") sessionId: String,
        @Query("level") level: String,
        @Query("lang") lang: String,
        @Query("narrate") narrate: Boolean = true,
    ): ReportResponseDto

    // Mesleki Belgeler
    @Multipart
    @POST("api/v1/documents/upload")
    suspend fun uploadDocument(
        @Part("document_type") documentType: RequestBody,
        @Part file: MultipartBody.Part,
    ): UploadDocumentResponseDto

    @GET("api/v1/documents/me/documents")
    suspend fun myDocuments(): MyDocumentsResponseDto
}

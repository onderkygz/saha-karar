package com.dijitalabi.sahakarar.di

import android.content.Context
import com.dijitalabi.sahakarar.BuildConfig
import com.dijitalabi.sahakarar.data.OracleRepository
import com.dijitalabi.sahakarar.data.local.OfflineDatabase
import com.dijitalabi.sahakarar.data.remote.AuthInterceptor
import com.dijitalabi.sahakarar.data.remote.SahaKararApi
import com.dijitalabi.sahakarar.data.remote.TokenAuthenticator
import com.dijitalabi.sahakarar.data.remote.TokenStore
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import java.util.concurrent.TimeUnit

/**
 * Hafif bağımlılık enjeksiyonu konteyneri (AGP 9.3.3 + Kotlin 2.3.20 tam uyumlu).
 */
class AppContainer private constructor(context: Context) {
    private val appContext = context.applicationContext

    private val json = Json {
        ignoreUnknownKeys = true
        isLenient = true
        encodeDefaults = true
    }

    val tokenStore: TokenStore = TokenStore(appContext)
    val offlineDb: OfflineDatabase = OfflineDatabase(appContext)

    private val baseUrl: String = BuildConfig.API_BASE_URL.let {
        if (it.endsWith("/")) it else "$it/"
    }

    private val refreshApi: SahaKararApi by lazy {
        Retrofit.Builder()
            .baseUrl(baseUrl)
            .addConverterFactory(json.asConverterFactory("application/json; charset=utf-8".toMediaType()))
            .build()
            .create(SahaKararApi::class.java)
    }

    private val okHttpClient: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(95, TimeUnit.SECONDS)
            .writeTimeout(60, TimeUnit.SECONDS)
            .addInterceptor(AuthInterceptor { tokenStore.getAccessToken() })
            .authenticator(TokenAuthenticator(tokenStore) { refreshApi })
            .build()
    }

    val api: SahaKararApi by lazy {
        Retrofit.Builder()
            .baseUrl(baseUrl)
            .client(okHttpClient)
            .addConverterFactory(json.asConverterFactory("application/json; charset=utf-8".toMediaType()))
            .build()
            .create(SahaKararApi::class.java)
    }

    val repository: OracleRepository by lazy {
        OracleRepository(
            api = api,
            tokenStore = tokenStore,
            offlineDb = offlineDb,
            appContext = appContext,
        )
    }

    companion object {
        @Volatile
        private var instance: AppContainer? = null

        fun getInstance(context: Context): AppContainer {
            return instance ?: synchronized(this) {
                instance ?: AppContainer(context).also { instance = it }
            }
        }
    }
}

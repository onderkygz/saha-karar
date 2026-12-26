package com.dijitalabi.sahakarar.data.remote

import okhttp3.Authenticator
import okhttp3.Interceptor
import okhttp3.Request
import okhttp3.Response
import okhttp3.Route

/**
 * Her API isteğine varsa Bearer access token ekler.
 */
class AuthInterceptor(
    private val tokenProvider: () -> String?,
) : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val token = tokenProvider()
        val req = if (!token.isNullOrBlank() && chain.request().header("Authorization") == null) {
            chain.request().newBuilder()
                .header("Authorization", "Bearer $token")
                .build()
        } else {
            chain.request()
        }
        return chain.proceed(req)
    }
}

/**
 * 401 yanıtında refresh token ile otomatik yeni access token alıp isteği bir kez tekrar dener.
 */
class TokenAuthenticator(
    private val tokenStore: TokenStore,
    private val refreshApiProvider: () -> SahaKararApi,
) : Authenticator {
    override fun authenticate(route: Route?, response: Response): Request? {
        if (responseCount(response) >= 2) return null
        if (response.request.url.encodedPath.contains("/auth/refresh")) return null

        val refreshToken = tokenStore.getRefreshToken() ?: return null
        synchronized(this) {
            val currentAccess = tokenStore.getAccessToken()
            val reqAuth = response.request.header("Authorization")
            if (!currentAccess.isNullOrBlank() && reqAuth != "Bearer $currentAccess") {
                return response.request.newBuilder()
                    .header("Authorization", "Bearer $currentAccess")
                    .build()
            }

            val refreshed = runCatching {
                refreshApiProvider().refreshSync(RefreshRequestDto(refreshToken)).execute()
            }.getOrNull()

            val body = refreshed?.body()
            if (refreshed?.isSuccessful == true && body != null && body.accessToken.isNotBlank()) {
                tokenStore.saveTokens(body.accessToken, body.refreshToken.ifBlank { refreshToken })
                return response.request.newBuilder()
                    .header("Authorization", "Bearer ${body.accessToken}")
                    .build()
            }
            tokenStore.clear()
            return null
        }
    }

    private fun responseCount(response: Response): Int {
        var count = 1
        var prior = response.priorResponse
        while (prior != null) {
            count++
            prior = prior.priorResponse
        }
        return count
    }
}

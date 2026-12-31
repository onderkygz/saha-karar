package com.dijitalabi.sahakarar

import androidx.navigation3.runtime.NavKey
import kotlinx.serialization.Serializable

@Serializable data object Main : NavKey

/** F3-C A2: Kimlik doğrulama rotası (Giriş / Kayıt / 2FA). */
@Serializable data object Auth : NavKey

/** F3-C A2: Mesleki belge rotası (CameraX + 10 MB dosya). */
@Serializable data object Documents : NavKey

@Serializable data object Panel : NavKey

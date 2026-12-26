package com.dijitalabi.sahakarar.ui.capture

import android.annotation.SuppressLint
import android.content.Context
import android.location.Location
import android.location.LocationManager
import android.os.Build
import android.os.CancellationSignal
import androidx.core.content.ContextCompat

/**
 * Konum yardımcı modülü (F3-C).
 * API 30+ cihazlarda emülatör / soğuk açılışta boş dönen getLastKnownLocation()
 * yerine önce LocationManager.getCurrentLocation() çağrılır.
 */
object LocationHelper {

    @SuppressLint("MissingPermission")
    fun fetchCurrentLocation(
        context: Context,
        onResult: (Location?) -> Unit,
    ) {
        val lm = context.getSystemService(Context.LOCATION_SERVICE) as? LocationManager
        if (lm == null) {
            onResult(null)
            return
        }

        val lastBest = readBestLastKnown(lm)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            val provider = when {
                lm.isProviderEnabled(LocationManager.GPS_PROVIDER) -> LocationManager.GPS_PROVIDER
                lm.isProviderEnabled(LocationManager.NETWORK_PROVIDER) -> LocationManager.NETWORK_PROVIDER
                else -> {
                    onResult(lastBest)
                    return
                }
            }
            val signal = CancellationSignal()
            runCatching {
                lm.getCurrentLocation(
                    provider,
                    signal,
                    ContextCompat.getMainExecutor(context),
                ) { current ->
                    onResult(current ?: lastBest)
                }
            }.onFailure {
                onResult(lastBest)
            }
        } else {
            onResult(lastBest)
        }
    }

    @SuppressLint("MissingPermission")
    fun readBestLastKnown(lm: LocationManager): Location? {
        val providers = listOf(
            LocationManager.GPS_PROVIDER,
            LocationManager.NETWORK_PROVIDER,
            LocationManager.PASSIVE_PROVIDER,
        )
        var best: Location? = null
        for (p in providers) {
            val loc = runCatching { lm.getLastKnownLocation(p) }.getOrNull() ?: continue
            if (best == null || loc.accuracy < best.accuracy) {
                best = loc
            }
        }
        return best
    }
}

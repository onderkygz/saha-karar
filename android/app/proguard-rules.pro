# Saha Karar — R8 / ProGuard kuralları (F3)

# Compose + Kotlin metadata korunur (varsayılan proguard-android-optimize ile uyumlu)
-dontwarn kotlin.**
-dontwarn kotlinx.**

# CameraX
-dontwarn androidx.camera.**

# Serialization (kotlinx.serialization) — @Serializable sınıfların serializer'ları korunur
-keepattributes *Annotation*, InnerClasses
-dontnote kotlinx.serialization.**
-keepclassmembers class kotlinx.serialization.json.** {
    *** Companion;
}
-keepclasseswithmembers class kotlinx.serialization.json.** {
    kotlinx.serialization.KSerializer serializer(...);
}

# Uygulama kendi sınıfları (debug symbol ile)
-keep class com.dijitalabi.sahakarar.** { *; }

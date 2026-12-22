// AGP 8.5.2 -> Gradle 8.7 + JDK 17 (matches AndroidForge's config/toolchain-rules.yaml)
plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}

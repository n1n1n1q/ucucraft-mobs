plugins {
    id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0"
}

rootProject.name = "ucucraft-mobs"

if (file("../ucucraft-countries").isDirectory) includeBuild("../ucucraft-countries")

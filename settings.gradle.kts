plugins {
    id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0"
}

rootProject.name = "ucucraft-mobs"

if (file("../ucucraft-countries").isDirectory) includeBuild("../ucucraft-countries")
if (file("../ucucraft-weather").isDirectory) includeBuild("../ucucraft-weather")
if (file("../ucucraft-natural-resources").isDirectory) includeBuild("../ucucraft-natural-resources")
if (file("../ucucraft-items").isDirectory) includeBuild("../ucucraft-items")

plugins {
    id("java")
    id("xyz.jpenilla.run-paper") version "3.0.2"
}

group = "net.ucucraft"
version = "1.3.0"

repositories {
    mavenCentral()
    maven("https://repo.papermc.io/repository/maven-public/")
    maven("https://mvn.lumine.io/repository/maven-public/")
}

dependencies {
    compileOnly("io.papermc.paper:paper-api:26.4.build.61-alpha")
    compileOnly("io.lumine:Mythic-Dist:5.14.1-SNAPSHOT")
    if (file("../ucucraft-countries").isDirectory) {
        compileOnly("com.ucucraft:countries:1.3.0")
    } else {
        compileOnly(files("libs/countries-1.3.0.jar"))
    }
}

java {
    toolchain.languageVersion = JavaLanguageVersion.of(25)
}

tasks {
    compileJava {
        options.encoding = "UTF-8"
    }

    processResources {
        filesMatching("paper-plugin.yml") {
            expand("version" to project.version)
        }
    }

    runServer {
        minecraftVersion("26.4")
    }
}

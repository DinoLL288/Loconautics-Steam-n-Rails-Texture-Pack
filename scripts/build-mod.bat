@echo off
REM Build the Loconautics mod with Java 21.
REM Gradle 8.8 cannot run on newer Java (Java 25 = class file major
REM version 69), and Minecraft 1.21.1 / NeoForge needs Java 21 anyway.
REM Finds a Java 21 install, points JAVA_HOME at it, then runs gradlew.
setlocal EnableDelayedExpansion
cd /d "%~dp0..\mod"

if defined JAVA_HOME (
  "%JAVA_HOME%\bin\java.exe" -version 2>&1 | findstr /C:"version ""21" >nul
  if not errorlevel 1 goto :found
)
for /D %%D in ("C:\Program Files\Eclipse Adoptium\jdk-21*" "C:\Program Files\Java\jdk-21*" "C:\Program Files\Microsoft\jdk-21*" "C:\Program Files\Amazon Corretto\jdk21*") do (
  if exist "%%D\bin\java.exe" (
    "%%D\bin\java.exe" -version 2>&1 | findstr /C:"version ""21" >nul
    if not errorlevel 1 set "JAVA_HOME=%%D" & goto :found
  )
)
echo Java 21 not found, and Gradle 8.8 cannot run on your default Java (Java 25).
echo Install Java 21 (e.g. Eclipse Temurin 21) or set JAVA_HOME to a Java 21 install,
echo then press Ctrl+Shift+B again.
exit /b 1

:found
echo Using Java 21: %JAVA_HOME%
call gradlew.bat %*

#!/usr/bin/env bash
# Build the Loconautics mod with Java 21.
# Gradle 8.8 cannot run on newer Java (Java 25 = class file major
# version 69, which is what "Unsupported class file major version 69"
# means), and Minecraft 1.21.1 / NeoForge needs Java 21 anyway.
# So this finds a Java 21 install, points JAVA_HOME at it, and then
# runs ./gradlew in mod/. Run it from anywhere in the repo.
set -e
cd "$(dirname "$0")/../mod"

is_java21() {
  [ -x "$1/bin/java" ] && "$1/bin/java" -version 2>&1 | grep -q 'version "21'
}

# 1. JAVA_HOME, if it is already Java 21.
if [ -n "$JAVA_HOME" ] && is_java21 "$JAVA_HOME"; then
  :
# 2. macOS: ask the system for a Java 21.
elif command -v /usr/libexec/java_home >/dev/null 2>&1 && JAVA21_HOME="$(/usr/libexec/java_home -v 21 2>/dev/null)" && [ -n "$JAVA21_HOME" ]; then
  JAVA_HOME="$JAVA21_HOME"
# 3. Common install spots (Linux package managers, sdkman, and the
#    JDKs Gradle's toolchain downloads itself to ~/.gradle/jdks/).
else
  JAVA_HOME=""
  for d in \
    "$HOME/.gradle/jdks/"*21* \
    /usr/lib/jvm/java-21* \
    /usr/lib/jvm/*21* \
    "$HOME/.sdkman/candidates/java/"*21* \
    /opt/*21* \
    /Library/Java/JavaVirtualMachines/*21*/Contents/Home ; do
    if is_java21 "$d"; then JAVA_HOME="$d"; break; fi
  done
fi

if [ -z "$JAVA_HOME" ] || ! is_java21 "$JAVA_HOME"; then
  echo "Java 21 not found, and Gradle 8.8 cannot run on your default Java (Java 25)."
  echo "Install Java 21 — e.g. 'sudo apt install openjdk-21-jdk' — or set JAVA_HOME to a Java 21 install,"
  echo "then press Ctrl+Shift+B again."
  exit 1
fi

echo "Using Java 21: $JAVA_HOME"
export JAVA_HOME
exec ./gradlew "$@"

#!/bin/sh
# Build the mod in a different colour: copies that colour's textures from
# ../variants/<colour>/assets into the mod's resources, then builds.
# Usage: ./build-colour.sh <colour>     (e.g. ./build-colour.sh blue)
# The jar lands at build/libs/loconautics-snr-0.5.jar.
set -e
cd "$(dirname "$0")"
COLOUR="${1:-red}"
if [ ! -d "../variants/$COLOUR/assets" ]; then
    echo "unknown colour: $COLOUR (pick one of: $(ls ../variants | tr '\n' ' '))"
    exit 1
fi
rm -rf src/main/resources/assets/loconautics/textures
mkdir -p src/main/resources/assets/loconautics
cp -r "../variants/$COLOUR/assets/loconautics/textures" src/main/resources/assets/loconautics/
./gradlew build
echo "built loconautics-snr in $COLOUR: build/libs/loconautics-snr-0.5.jar"

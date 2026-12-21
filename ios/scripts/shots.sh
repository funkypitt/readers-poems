#!/bin/bash
# Builds ReadersPoems + ReadersPoemsWidget on the current iOS Simulator SDK, verifies the app stays
# alive at 3s and 10s (ios-launch-diag check for iOS 27 scene lifecycle), and captures screenshots.
set -e -o pipefail

cd "$(dirname "$0")/.."
BUNDLE="com.freedomfighter.readerspoems"

xcodebuild -project ReadersPoems.xcodeproj -scheme ReadersPoems -sdk iphonesimulator -configuration Debug \
  -derivedDataPath build -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build > build.log 2>&1 || true
grep -E "error:|warning:|BUILD (SUCCEEDED|FAILED)" build.log | sort -u | head -80 || true
grep -q "BUILD SUCCEEDED" build.log
[ "$1" = "--build-only" ] && exit 0

APP="build/Build/Products/Debug-iphonesimulator/ReadersPoems.app"
mkdir -p shots

for kind in "iPhone 16 Pro Max" "iPad Pro 13-inch"; do
  TYPE=$(xcrun simctl list devicetypes | grep -F "$kind" | head -1 | sed -E 's/.*\((com\.apple[^)]*)\).*/\1/')
  [ -z "$TYPE" ] && TYPE=$(xcrun simctl list devicetypes | grep -E "iPhone 1[5-9] Pro \(" | tail -1 | sed -E 's/.*\((com\.apple[^)]*)\).*/\1/')
  TAG=$(echo "$kind" | cut -d' ' -f1 | tr 'A-Z' 'a-z')
  echo "== Device: $kind -> $TYPE ($TAG)"
  UDID=$(xcrun simctl create "shots-$TAG" "$TYPE")
  xcrun simctl boot "$UDID"
  xcrun simctl bootstatus "$UDID" -b
  xcrun simctl status_bar "$UDID" override --time "9:41" --batteryState charged --batteryLevel 100 --cellularBars 4 --wifiBars 3
  xcrun simctl install "$UDID" "$APP"
  sleep "${SETTLE:-110}"

  # Live launch diagnostic (verify process stays alive at 3s and 10s on current iOS runtime)
  PID_OUT=$(xcrun simctl launch "$UDID" "$BUNDLE" -poemLang fr -AppleLanguages "(fr)" -AppleLocale "fr_CH")
  echo "Launch: $PID_OUT"
  sleep 3
  xcrun simctl spawn "$UDID" launchctl list | grep -F "$BUNDLE"
  sleep 7
  xcrun simctl spawn "$UDID" launchctl list | grep -F "$BUNDLE"
  xcrun simctl io "$UDID" screenshot "shots/${TAG}-fr-today.png"

  for scene in yesterday previous languages menu settings terracotta; do
    xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
    xcrun simctl launch "$UDID" "$BUNDLE" -poemLang fr,en -scene "$scene" -AppleLanguages "(fr)" -AppleLocale "fr_CH"
    sleep 4
    xcrun simctl io "$UDID" screenshot "shots/${TAG}-fr-${scene}.png"
  done

  xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
  xcrun simctl launch "$UDID" "$BUNDLE" -poemLang en -AppleLanguages "(en)" -AppleLocale "en_GB"
  sleep 4
  xcrun simctl io "$UDID" screenshot "shots/${TAG}-en-today.png"

  xcrun simctl spawn "$UDID" log show --last 3m --predicate 'process == "ReadersPoems"' --style compact 2>/dev/null | tail -40 > "shots/${TAG}-app.log" || true
  xcrun simctl shutdown "$UDID"
done

ls -lh shots/

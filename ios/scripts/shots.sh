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
  # A fresh simulator sometimes hangs in "Waiting on Data Migration": give the boot 4 minutes,
  # then erase and boot again (three tries).
  for try in 1 2 3; do
    xcrun simctl boot "$UDID" 2>/dev/null || true
    xcrun simctl bootstatus "$UDID" -b > "boot-$TAG.log" 2>&1 &
    BPID=$!
    for i in $(seq 1 48); do kill -0 "$BPID" 2>/dev/null || break; sleep 5; done
    if kill -0 "$BPID" 2>/dev/null; then
      echo "Boot of $kind stuck (try $try), erasing"
      kill "$BPID" 2>/dev/null || true
      xcrun simctl shutdown "$UDID" 2>/dev/null || true
      xcrun simctl erase "$UDID"
      [ "$try" = 3 ] && { echo "Simulator never booted"; exit 1; }
    else
      echo "Booted $kind (try $try)"; break
    fi
  done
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

  for scene in yesterday previous languages menu settings dark terracotta; do
    xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
    xcrun simctl launch "$UDID" "$BUNDLE" -poemLang fr,en -scene "$scene" -AppleLanguages "(fr)" -AppleLocale "fr_CH"
    sleep 4
    xcrun simctl io "$UDID" screenshot "shots/${TAG}-fr-${scene}.png"
  done

  xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
  xcrun simctl launch "$UDID" "$BUNDLE" -poemLang en -AppleLanguages "(en)" -AppleLocale "en_GB"
  sleep 4
  xcrun simctl io "$UDID" screenshot "shots/${TAG}-en-today.png"

  # English set for the en-US listing (the French set serves fr-FR)
  for scene in yesterday previous languages dark terracotta; do
    xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
    xcrun simctl launch "$UDID" "$BUNDLE" -poemLang en,fr -scene "$scene" -AppleLanguages "(en)" -AppleLocale "en_GB"
    sleep 4
    xcrun simctl io "$UDID" screenshot "shots/${TAG}-en-${scene}.png"
  done

  xcrun simctl spawn "$UDID" log show --last 3m --predicate 'process == "ReadersPoems"' --style compact 2>/dev/null | tail -40 > "shots/${TAG}-app.log" || true
  xcrun simctl shutdown "$UDID"
done

# Prepare App Store Connect opaque RGB screenshots (no alpha channel!) in exact required slots:
# - iPhone 6.3" required slot: 1206x2622
# - iPhone 6.9" slot: 1320x2868
# - iPad 13" required slot: 2064x2752
python3 - << 'PY'
from pathlib import Path
import subprocess

shots = Path("shots")
for sub, w, h, prefix in [
    ("appstore/iphone-6.3", 1206, 2622, "iphone-"),
    ("appstore/iphone-6.9", 1320, 2868, "iphone-"),
    ("appstore/ipad-13", 2064, 2752, "ipad-"),
]:
    out_dir = shots / sub
    out_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted(shots.glob(f"{prefix}*.png")):
        dst_jpg = out_dir / (src.stem + ".jpg")
        dst_png = out_dir / src.name
        # Convert through sips JPEG/BMP or Pillow if present to guarantee zero alpha channel and exact pixel dimensions
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "98", "-z", str(h), str(w), str(src), "--out", str(dst_jpg)], check=True)
        subprocess.run(["sips", "-s", "format", "png", str(dst_jpg), "--out", str(dst_png)], check=True)
        dst_jpg.unlink(missing_ok=True)
print("Prepared opaque RGB App Store Connect screenshots in shots/appstore/")
PY

ls -lh shots/ shots/appstore/*

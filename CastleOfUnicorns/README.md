# 🏰 Castle of Unicorns

*Straight lines & stories with Starline the Unicorn.* A calm, ad-free tablet app that helps a
young child practise straight lines and straight-stroke capital letters (**I L T H E F N M V W X Y Z**)
between a top cap line, a middle dashed line and a baseline, plus six read-aloud stories.

| Path | What it is |
|---|---|
| `web/index.html` | Ready-to-run single-file HTML5/JS prototype. No libraries, works offline. |
| `android/` | Android app: Kotlin, Jetpack Compose + Canvas (AGP 8.5.2, Kotlin 1.9.24, minSdk 24). |
| `android/.../StraightLineGameScreen.kt` | Models, practice catalog, stroke scorer, `StraightLineGameState` state holder, game UI + Canvas drawing. |
| `android/.../StoryBook.kt` | The six stories, `StoryReader` (Android Text-to-Speech) and the Story Book UI. |
| `android/.../MainActivity.kt` | App shell (tabs + sound toggle) and `Chime` (gentle synthesized sounds, no audio files). |
| `tools/starline_art.py` | Starline's artwork, written once and exported as the web SVG and the Android vector `starline_unicorn.xml`. |

## How it plays

1. **Straight Bridges first**: Cloud Bridge (across), Rainbow Ladder (down), Slide Down, Slide Up.
   Then the letters, in the order shown in the strip at the top. Tap any chip to jump to it.
2. Starline waits next to the glowing, numbered start dot (**1, 2, 3…**). An arrow and a marching
   rainbow of dots show which way to go. Later strokes appear as faint dots.
3. While the finger or stylus stays near the path, star sparkles appear (and a soft twinkle plays if sound is on).
4. When the stroke ends it is scored by how straight it is and how much of the line it covers.
   A neat stroke keeps its ink and fills the **1-to-3 star meter**. A wobbly or short stroke fades away
   and a soft dotted **"Straighten Me!"** line pulses over the path. There are no red marks, buzzers or timers.
5. **🧽 Clear** starts the item again, **✨ Show Starline's Demo** traces every stroke in gold (tap the lane
   to stop it), and **Next ▶** goes to the next item. It pulses when the current one is done.
   The best stars for each item are saved on the device.
6. **📖 Story Book**: six stories. **🔊 Read to Me** reads them aloud, highlighting each paragraph.
   **✏️ Practice H for Hop** (etc.) jumps straight to that letter.
7. **🔊 / 🔇** in the header turns all sounds on or off, and the choice is remembered.

Scoring is the same on both platforms (letter-height units: mean / max distance from the line):
3 stars < 0.045 / 0.12, 2 stars < 0.08 / 0.20, 1 star < 0.13 / 0.30, and at least 70% of the line must
be covered. Drawing a line backwards is accepted. To make it easier or stricter, change those numbers
in `scoreStroke` (web) and `StrokeScorer` (Android).

## Test the web prototype on an Android tablet

The page is a single file, so any of these works:

- **Easiest:** copy `web/index.html` to the tablet (USB, Google Drive, email) and open it with **Chrome**.
- **From a computer on the same Wi-Fi:** `cd web && python3 -m http.server 8000`, then on the tablet open
  `http://<computer-ip>:8000`. In Chrome's menu, choose **Add to Home screen** to get a full-screen icon.
- **Inside a WebView app:** load it with `webView.loadUrl("file:///android_asset/index.html")` and
  `settings.javaScriptEnabled = true`. Read-aloud uses the Web Speech API, which Chrome supports but most
  Android WebViews do not. When it is missing, the **Read to Me** button hides itself. The native app below always has read-aloud.

Checklist: draw a straight line (stars and sparkles), draw a zig-zag ("Straighten Me!"), try the demo,
rotate the tablet (the ink stays), toggle sound, open a story, tap **Read to Me** and **Practice**.

## Build and install the Android app

**Option A: Android Studio (Koala or newer).** *File › Open* the `android/` folder, let Gradle sync
(Studio adds the Gradle wrapper), enable *Developer options › USB debugging* on the tablet, plug it in and press **Run ▶**.

**Option B: AndroidForge (this repo's own build service).**
`input/CastleOfUnicorns-Android-Source.zip` contains the `android/` project. Run the
**Build Android APK** workflow with `zip_source = input-directory` and
`zip_path = input/CastleOfUnicorns-Android-Source.zip`, or drop the zip on the AndroidForge web UI. Download the APK
from the run's artifacts, copy it to the tablet, and open it (allow *Install unknown apps* for your file manager when asked).
After changing the code, rebuild the zip:
`cd CastleOfUnicorns/android && zip -r ../../input/CastleOfUnicorns-Android-Source.zip . -x '.gradle/*' 'build/*' 'app/build/*'`

**Option C: command line** (JDK 17 + Android SDK installed):
`cd android && gradle wrapper --gradle-version 8.7 && ./gradlew installDebug`

Read-aloud uses the tablet's Text-to-Speech engine. If **Read to Me** is missing, install an English voice in
*Settings › System › Languages › Text-to-speech output*.

## Privacy & safety

No ads, no accounts, no analytics, no network permission. Progress and the sound setting stay on the device
(`localStorage` on the web, `SharedPreferences` on Android).

## Changing Starline

Edit the shapes in `tools/starline_art.py`, then run:
`python3 tools/starline_art.py /tmp/starline.svg android/app/src/main/res/drawable/starline_unicorn.xml`
and paste the SVG into `STARLINE_SVG` in `web/index.html`. Keep her hooves at (95,212) and her horn tip at (150,12),
because the demo uses that point to put the horn on the ink.

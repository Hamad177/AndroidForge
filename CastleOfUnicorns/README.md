# 🏰 Castle of Unicorns

*Straight lines & stories with Starline the Unicorn.* A calm, ad-free tablet app that helps a
young child practise straight lines and straight-stroke capital letters (**I L T H E F N M V W X Y Z**)
between a top cap line, a middle dashed line and a baseline, plus six short narrated story videos
and read-aloud stories, with sparkles everywhere and a soft music-box lullaby.

| Path | What it is |
|---|---|
| `web/index.html` | Ready-to-run single-file HTML5/JS prototype. No libraries, works offline (music included). |
| `web/videos/` | The six story videos (720p) and their poster pictures. Keep this folder next to `index.html`; without it the books still work, just without video. |
| `android/` | Android app: Kotlin, Jetpack Compose + Canvas (AGP 8.5.2, Kotlin 1.9.24, minSdk 24). |
| `android/.../StraightLineGameScreen.kt` | Models, practice catalog, stroke scorer, `StraightLineGameState` state holder, game UI + Canvas drawing. |
| `android/.../StoryBook.kt` | The six stories, `StoryReader` (Android Text-to-Speech) and the Story Book UI. |
| `android/.../MainActivity.kt` | App shell (tabs, music and sound toggles, floating sparkle sky), `Music` (looped lullaby) and `Chime` (synthesized sound effects). |
| `android/app/src/main/res/raw/` | `lullaby.ogg` and the six `story_<id>.mp4` videos. |
| `content/stories.json` | The six stories (one short line per scene). The apps' text, the narration and the videos all come from it. |
| `content/audio/lullaby.ogg` | The 40-second music-box lullaby that loops seamlessly. |
| `tools/starline_art.py` | Starline's artwork, written once and exported as the web SVG and the Android vector `starline_unicorn.xml`. |
| `tools/make_music.py` | Composes the lullaby (music box, soft pad and bass, sparkles, reverb) with numpy. |
| `tools/narrate.py`, `tools/storybook_art.py`, `tools/make_story_videos.py` | The story-video pipeline: narration, the friends and places, and the HyperFrames projects (see below). |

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
6. **📖 Story Book**: six short stories. Each opens with a narrated video in which Starline helps a friend,
   draws the letter with her horn and invites the child to try. Below it are the words, and **🔊 Read to Me**
   reads them aloud, highlighting each line. **✏️ Practice H for Hop** (etc.) jumps straight to that letter.
7. **🎵** turns the lullaby on or off (it starts off, and the choice is remembered). The music steps aside while
   a video or the read-aloud voice plays. **🔊 / 🔇** turns the sound effects on or off.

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

## The story videos

Each video is about 45 seconds at 1920×1080, 30 fps: a title card, seven scenes (meet Starline, meet the friend,
the problem, Starline draws the letter stroke by stroke as the narrator names each stroke, "H is for Hop!",
the happy ending, "Now it is your turn") and "The End". Karaoke captions highlight each word as it is spoken.
The apps use 1280×720 copies.

How they are made (all offline once the models are downloaded):

1. `content/stories.json` holds the words.
2. `tools/narrate.py` reads every line with the Kokoro text-to-speech model (voice `af_heart`, a little slower than normal).
3. `npx hyperframes transcribe` gives each spoken word its start and end time, for the captions and the strokes.
4. `tools/make_story_videos.py stories.json NARR_DIR WORDS_DIR OUT_DIR ASSETS_DIR` writes one HyperFrames project per story
   (Starline, the friends and places come from `tools/storybook_art.py` and `tools/starline_art.py`).
5. `npx hyperframes check`, then `npx hyperframes render -o story.mp4` in each project.

## Privacy & safety

No ads, no accounts, no analytics, no network permission. Progress and the sound and music settings stay on the device
(`localStorage` on the web, `SharedPreferences` on Android).

## Changing Starline

Edit the shapes in `tools/starline_art.py`, then run:
`python3 tools/starline_art.py /tmp/starline.svg android/app/src/main/res/drawable/starline_unicorn.xml`
and paste the SVG into `STARLINE_SVG` in `web/index.html`. Keep her hooves at (95,212) and her horn tip at (150,12),
because the demo uses that point to put the horn on the ink.

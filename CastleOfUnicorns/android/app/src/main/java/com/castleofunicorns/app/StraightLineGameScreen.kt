@file:OptIn(ExperimentalTextApi::class, ExperimentalComposeUiApi::class)

package com.castleofunicorns.app

import android.content.SharedPreferences
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.ExperimentalComposeUiApi
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke as InkStyle
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.rememberVectorPainter
import androidx.compose.ui.res.vectorResource
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.ExperimentalTextApi
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.*
import kotlin.random.Random

/* ============================================================================
 *  Starline the Unicorn: Straight-Line game screen (Jetpack Compose + Canvas)
 *
 *  Layers in this file, top to bottom:
 *    1. Models          – Stroke, PracticeItem, Story, DoneStroke, Spark
 *    2. PracticeCatalog – Straight Bridges first, then straight-stroke capitals
 *    3. StrokeScorer    – how straight a drawn stroke is -> 0..3 stars (pure, testable)
 *    4. LaneGeometry    – letter units <-> pixels for any tablet size/orientation
 *    5. StraightLineGameState – the state holder (ink, stars, demo, nudge, progress)
 *    6. StraightLineGameScreen – the composable UI, touch input and Canvas drawing
 *
 *  Letter units: y = 0 top cap line, 0.5 middle dashed line, 1 baseline; 1 unit = letter height.
 *  Ink is stored in letter units, so rotating the tablet never distorts the child's drawing.
 *  The web prototype (web/index.html) uses the exact same data and scoring rules.
 * ========================================================================== */

// ---------------------------------------------------------------- 1. Models

/** One straight stroke from (x1,y1) to (x2,y2) in letter units. */
data class Stroke(val x1: Float, val y1: Float, val x2: Float, val y2: Float) {
    val start get() = Offset(x1, y1)
    val end get() = Offset(x2, y2)
}

/** A bridge or letter on the lane. [width] is in letter units; strokes are in teaching order. */
data class PracticeItem(
    val id: String,
    val chip: String,
    val label: String,
    val width: Float,
    val strokes: List<Stroke>,
) {
    val isLetter get() = id.length == 1
}

/** A Story Book entry. [letter] must match a PracticeItem id so "Practice" can jump to it. */
data class Story(
    val id: String,
    val video: Int,          // res/raw/story_<id>.mp4
    val title: String,
    val art: String,
    val letter: String,
    val word: String,
    val color: Color,
    val paragraphs: List<String>,
)

/** A stroke the child finished neatly enough to keep. */
data class DoneStroke(val points: List<Offset>, val stars: Int)

/** A sparkle particle (pixels; short-lived, so rotation does not matter). */
class Spark(var x: Float, var y: Float, var vx: Float, var vy: Float, val hue: Float, val r: Float) {
    var life = 1f
    var rot = Random.nextFloat() * 3f
}

// ---------------------------------------------------------------- 2. Catalog

private fun st(x1: Float, y1: Float, x2: Float, y2: Float) = Stroke(x1, y1, x2, y2)

object PracticeCatalog {
    val items: List<PracticeItem> = listOf(
        // Straight Bridges first
        PracticeItem("flat", "➖", "Cloud Bridge", 2f, listOf(st(0f, 0.5f, 2f, 0.5f))),
        PracticeItem("ladder", "│", "Rainbow Ladder", 0.6f, listOf(st(0.3f, 0f, 0.3f, 1f))),
        PracticeItem("down", "╲", "Slide Down", 1f, listOf(st(0f, 0f, 1f, 1f))),
        PracticeItem("up", "╱", "Slide Up", 1f, listOf(st(0f, 1f, 1f, 0f))),
        // Straight-stroke capital letters
        PracticeItem("I", "I", "Light", 0.8f, listOf(st(0.4f, 0f, 0.4f, 1f), st(0f, 0f, 0.8f, 0f), st(0f, 1f, 0.8f, 1f))),
        PracticeItem("L", "L", "Line", 0.7f, listOf(st(0f, 0f, 0f, 1f), st(0f, 1f, 0.7f, 1f))),
        PracticeItem("T", "T", "Track", 0.9f, listOf(st(0f, 0f, 0.9f, 0f), st(0.45f, 0f, 0.45f, 1f))),
        PracticeItem("H", "H", "Hop", 0.8f, listOf(st(0f, 0f, 0f, 1f), st(0.8f, 0f, 0.8f, 1f), st(0f, 0.5f, 0.8f, 0.5f))),
        PracticeItem("E", "E", "Envelope", 0.7f, listOf(st(0f, 0f, 0f, 1f), st(0f, 0f, 0.7f, 0f), st(0f, 0.5f, 0.55f, 0.5f), st(0f, 1f, 0.7f, 1f))),
        PracticeItem("F", "F", "Fly", 0.7f, listOf(st(0f, 0f, 0f, 1f), st(0f, 0f, 0.7f, 0f), st(0f, 0.5f, 0.55f, 0.5f))),
        PracticeItem("N", "N", "Nest", 0.8f, listOf(st(0f, 0f, 0f, 1f), st(0f, 0f, 0.8f, 1f), st(0.8f, 1f, 0.8f, 0f))),
        PracticeItem("M", "M", "Moon", 1f, listOf(st(0f, 0f, 0f, 1f), st(0f, 0f, 0.5f, 1f), st(0.5f, 1f, 1f, 0f), st(1f, 0f, 1f, 1f))),
        PracticeItem("V", "V", "Valley", 0.9f, listOf(st(0f, 0f, 0.45f, 1f), st(0.45f, 1f, 0.9f, 0f))),
        PracticeItem("W", "W", "Wave", 1.3f, listOf(st(0f, 0f, 0.325f, 1f), st(0.325f, 1f, 0.65f, 0f), st(0.65f, 0f, 0.975f, 1f), st(0.975f, 1f, 1.3f, 0f))),
        PracticeItem("X", "X", "X marks", 0.9f, listOf(st(0f, 0f, 0.9f, 1f), st(0.9f, 0f, 0f, 1f))),
        PracticeItem("Y", "Y", "Yay", 0.9f, listOf(st(0f, 0f, 0.45f, 0.5f), st(0.9f, 0f, 0.45f, 0.5f), st(0.45f, 0.5f, 0.45f, 1f))),
        PracticeItem("Z", "Z", "Zoom", 0.8f, listOf(st(0f, 0f, 0.8f, 0f), st(0.8f, 0f, 0f, 1f), st(0f, 1f, 0.8f, 1f))),
    )

    fun indexOf(id: String) = items.indexOfFirst { it.id == id }.coerceAtLeast(0)
}

// ---------------------------------------------------------------- 3. Scoring

object StrokeScorer {
    /** stars = 0 means "show the Straighten Me! nudge"; [tooShort] picks the gentler hint. */
    data class Result(val stars: Int, val tooShort: Boolean = false)

    /** Distance from [p] to the segment, plus the unclamped projection t (0 = start, 1 = end). */
    fun distance(p: Offset, s: Stroke): Pair<Float, Float> {
        val dx = s.x2 - s.x1
        val dy = s.y2 - s.y1
        val t = ((p.x - s.x1) * dx + (p.y - s.y1) * dy) / (dx * dx + dy * dy)
        val tc = t.coerceIn(0f, 1f)
        return hypot(p.x - (s.x1 + tc * dx), p.y - (s.y1 + tc * dy)) to t
    }

    fun score(points: List<Offset>, s: Stroke): Result {
        if (points.size < 3) return Result(0, tooShort = true)
        var sum = 0f
        var max = 0f
        var tMin = Float.MAX_VALUE
        var tMax = -Float.MAX_VALUE
        for (p in points) {
            val (d, t) = distance(p, s)
            sum += d; max = max(max, d)
            tMin = min(tMin, t); tMax = max(tMax, t)
        }
        val mean = sum / points.size
        // Drawing the right line backwards still counts: praise first, rules later.
        val cover = min(1f, tMax) - max(0f, tMin)
        if (cover < 0.7f) return Result(0, tooShort = true)
        // Tuned for small fingers: ~4.5% of the letter height average wobble = 3 stars.
        return when {
            mean < 0.045f && max < 0.12f -> Result(3)
            mean < 0.08f && max < 0.20f -> Result(2)
            mean < 0.13f && max < 0.30f -> Result(1)
            else -> Result(0)
        }
    }
}

// ---------------------------------------------------------------- 4. Geometry

/** Maps letter units to pixels. [dp] = pixels per dp. Same layout rules as the web version. */
class LaneGeometry(val width: Float, val height: Float, itemWidth: Float, val dp: Float) {
    val letterH = max(80f * dp, min(height * 0.58f, (width - 160f * dp) / max(itemWidth, 1.3f)))
    val top = height * 0.56f - letterH / 2f + 10f * dp
    val x0 = (width - itemWidth * letterH) / 2f
    val left = 24f * dp
    val right = width - 24f * dp
    val inkWidth = (letterH * 0.06f).coerceIn(10f * dp, 24f * dp)
    /** Starline shrinks on narrow screens so she always fits left of the letter. */
    val starlineSize = max(40f * dp, min(letterH * 0.42f, x0 / 1.9f))

    fun toPx(u: Float, v: Float) = Offset(x0 + u * letterH, top + v * letterH)
    fun toPx(p: Offset) = toPx(p.x, p.y)
    fun toUnits(p: Offset) = Offset((p.x - x0) / letterH, (p.y - top) / letterH)
    fun lineY(v: Float) = top + v * letterH
}

// ---------------------------------------------------------------- 5. State holder

private const val DEMO_STROKE_NS = 1_100_000_000L
private const val NUDGE_NS = 2_200_000_000L
private const val FADE_NS = 800_000_000L
private const val CHEER_NS = 2_400_000_000L

class StraightLineGameState(private val prefs: SharedPreferences) {
    var index by mutableIntStateOf(0)
        private set
    val item: PracticeItem get() = PracticeCatalog.items[index]

    val done = mutableStateListOf<DoneStroke>()
    val live = mutableStateListOf<Offset>()
    var drawing by mutableStateOf(false)
        private set
    val fading = mutableStateListOf<Pair<List<Offset>, Long>>()      // wobbly ink + start time
    var nudge by mutableStateOf<Pair<Int, Long>?>(null)               // stroke index + start time
        private set
    var demoStart by mutableStateOf<Long?>(null)
        private set
    var cheerStart by mutableLongStateOf(0L)
    var cheerWord by mutableStateOf("Hooray!")
        private set
    var message by mutableStateOf("")
        private set
    var soundOn by mutableStateOf(prefs.getBoolean("sound", true))
        private set
    var bestVersion by mutableIntStateOf(0)                           // bumped when a best score changes
        private set

    /** Current frame time; the Canvas reads it so it redraws every frame. */
    var frameNanos by mutableLongStateOf(0L)
        private set
    /** Plain lists, redrawn every frame via [frameNanos]. */
    val sparks = ArrayList<Spark>()
    /** Last geometry the Canvas used (for spawning demo sparkles in pixels). */
    var geometry: LaneGeometry? = null

    private var lastTwinkle = 0L

    val finished get() = done.size == item.strokes.size
    val demoRunning get() = demoStart != null

    fun best(id: String) = prefs.getInt("best_$id", 0)

    /** Average neatness of accepted strokes, rounded (0 when nothing is drawn yet). */
    val letterStars: Int get() = if (done.isEmpty()) 0 else (done.sumOf { it.stars }.toFloat() / done.size).roundToInt()

    /** Stars shown in the meter: fills as strokes are accepted. */
    val meterStars: Int
        get() = when {
            finished -> letterStars
            done.isEmpty() -> 0
            else -> floor(letterStars * done.size.toFloat() / item.strokes.size + 0.5f).toInt()
        }

    init { load(0) }

    fun load(i: Int) {
        val n = PracticeCatalog.items.size
        index = ((i % n) + n) % n
        done.clear(); live.clear(); fading.clear()
        drawing = false; nudge = null; demoStart = null; cheerStart = 0L
        sayNext()
    }

    fun next() = load(index + 1)
    fun clear() = load(index)

    fun toggleSound() {
        soundOn = !soundOn
        prefs.edit().putBoolean("sound", soundOn).apply()
        if (soundOn) Chime.play(floatArrayOf(784f))
    }

    fun startDemo() {
        drawing = false; live.clear(); nudge = null
        demoStart = System.nanoTime()
        message = "Watch Starline! Follow the numbers: 1, 2, 3… (tap the lane to stop)"
    }

    private fun stopDemo() { demoStart = null; sayNext() }

    // -------- touch --------

    /** Returns true if a new stroke started. */
    fun onDown(p: Offset): Boolean {
        if (demoRunning) { stopDemo(); return false }   // a tap stops the demo
        if (finished) return false
        live.clear(); live.add(p)
        drawing = true; nudge = null
        return true
    }

    fun onMove(geo: LaneGeometry, p: Offset) {
        if (!drawing) return
        val last = live.last()
        if (hypot(p.x - last.x, p.y - last.y) < 0.004f) return       // skip finger jitter
        live.add(p)
        // On the path? Sparkle and twinkle as live encouragement.
        if (StrokeScorer.distance(p, item.strokes[done.size]).first < 0.07f) {
            val px = geo.toPx(p)
            spawnSparks(px.x, px.y, 2, 1f, geo.dp)
            val now = System.nanoTime()
            if (soundOn && now - lastTwinkle > 140_000_000L) {
                lastTwinkle = now
                Chime.play(floatArrayOf(floatArrayOf(1046f, 1174f, 1318f, 1568f, 1760f).random()), durSec = 0.2f, vol = 0.08f)
            }
        }
    }

    fun onCancel() { drawing = false; live.clear() }

    fun onUp(geo: LaneGeometry) {
        if (!drawing) return
        drawing = false
        val pts = live.toList()
        live.clear()
        if (pts.size < 3) return                                      // a stray tap: ignore
        val k = done.size
        val res = StrokeScorer.score(pts, item.strokes[k])
        if (res.stars > 0) {
            done.add(DoneStroke(pts, res.stars))
            val end = geo.toPx(pts.last())
            spawnSparks(end.x, end.y, 10 + res.stars * 6, 2f, geo.dp)
            if (soundOn) Chime.play(floatArrayOf(659f, 784f, 1047f).copyOf(res.stars))
            if (finished) complete(geo) else sayNext()
        } else {
            fading.add(pts to System.nanoTime())
            nudge = k to System.nanoTime()
            if (soundOn) Chime.play(floatArrayOf(440f, 392f), stepSec = 0.16f, vol = 0.1f) // soft "hmm-mm"
            message = if (res.tooShort) "Almost! Follow the rainbow dots from dot ${k + 1} all the way to the end."
            else "Straighten me! Let's glide nice and steady along the rainbow. 💜"
        }
    }

    private fun complete(geo: LaneGeometry) {
        val stars = letterStars
        if (stars > best(item.id)) {
            prefs.edit().putInt("best_${item.id}", stars).apply()
            bestVersion++
        }
        cheerStart = System.nanoTime()
        if (soundOn) Chime.play(floatArrayOf(523f, 659f, 784f, 1047f, 1319f), stepSec = 0.11f, durSec = 0.5f)
        spawnSparks(geo.width / 2, geo.lineY(0.5f), 60, 3f, geo.dp)
        cheerWord = listOf("Hooray!", "Sparkly!", "Magic!", "Yay!").random()
        val cheer = listOf("Hooray!", "Sparkly work!", "Super straight!", "Rainbow-tastic!").random()
        message = "$cheer You earned ${"⭐".repeat(stars)} Tap Next when you're ready!"
    }

    private fun sayNext() {
        if (finished) return
        val n = done.size
        val name = if (item.isLetter) "the letter ${item.id}" else "the ${item.label}"
        val hint = hintFor(item.strokes[n])
        message = if (n == 0) "Let's draw $name! Start at dot 1 and $hint" else "Great! Now start at dot ${n + 1} and $hint"
    }

    // -------- animation tick (called once per frame) --------

    fun tick(now: Long) {
        frameNanos = now
        // Demo: end after the last stroke plus one beat; sparkle at Starline's horn.
        demoStart?.let { t0 ->
            val e = max(0L, now - t0)
            val i = (e / DEMO_STROKE_NS).toInt()
            val n = item.strokes.size
            if (i >= n + 1) stopDemo()
            else if (i < n) geometry?.let { g ->
                val tip = demoTip(i, (e % DEMO_STROKE_NS).toFloat() / DEMO_STROKE_NS, g)
                if (Random.nextBoolean()) spawnSparks(tip.x, tip.y, 1, 1f, g.dp)
            }
        }
        nudge?.let { if (now - it.second > NUDGE_NS) nudge = null }
        // Celebration: little bursts of sparkles pop around the lane for the first second.
        if (finished && cheerStart != 0L && now - cheerStart < 1_000_000_000L && Random.nextFloat() < 0.12f) geometry?.let { g ->
            spawnSparks(g.width * (0.15f + 0.7f * Random.nextFloat()), g.lineY(Random.nextFloat()), 18, 2.2f, g.dp)
        }
        if (fading.isNotEmpty()) fading.removeAll { now - it.second > FADE_NS }
        val iter = sparks.iterator()
        val dp = geometry?.dp ?: 1f
        while (iter.hasNext()) {
            val p = iter.next()
            p.life -= 0.022f
            if (p.life <= 0f) { iter.remove(); continue }
            p.x += p.vx * dp; p.y += p.vy * dp; p.vy += 0.05f; p.rot += 0.08f
        }
    }

    fun demoTip(i: Int, t: Float, g: LaneGeometry): Offset {
        val s = item.strokes[i]
        val a = g.toPx(s.start); val b = g.toPx(s.end)
        return Offset(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t)
    }

    private fun spawnSparks(x: Float, y: Float, n: Int, spread: Float, dp: Float) {
        if (sparks.size > 400) return
        repeat(n) {
            sparks += Spark(
                x, y,
                (Random.nextFloat() - 0.5f) * 3f * spread,
                (Random.nextFloat() - 0.8f) * 3f * spread,
                Random.nextFloat() * 360f,
                (4f + Random.nextFloat() * 7f) * dp,
            )
        }
    }

    companion object {
        /** Kid-friendly direction hint for a stroke. */
        fun hintFor(s: Stroke): String {
            val dx = s.x2 - s.x1
            val dy = s.y2 - s.y1
            return when {
                abs(dy) < 0.01f -> if (dx > 0) "slide straight across ➡️" else "slide straight across ⬅️"
                abs(dx) < 0.01f -> if (dy > 0) "go straight down ⬇️" else "go straight up ⬆️"
                dy > 0 -> if (dx > 0) "slide down the hill ↘️" else "slide down the hill ↙️"
                else -> if (dx > 0) "slide up the hill ↗️" else "slide up the hill ↖️"
            }
        }
    }
}

// ---------------------------------------------------------------- 6. UI

val Lilac = Color(0xFFC7A8FF)
val PinkSoft = Color(0xFFFF9ECF)
val InkPlum = Color(0xFF4B3A6B)
val SoftPlum = Color(0xFF7D6A9E)
val ShadowLilac = Color(0xFFE2D4FB)
private val Paper = Color(0xFFFFFDFA)
private val DotColors = listOf(Color(0xFFFF7EB6), Color(0xFF8A5CF6), Color(0xFF2FB4FF), Color(0xFF33C28A))
private val InkColors = listOf(Color(0xFF8A5CF6), Color(0xFFFF6FAE), Color(0xFF2FB4FF), Color(0xFF24B47E))

/** Large, soft "candy" pill button: every tap target is at least 64dp tall. */
@Composable
fun PillButton(
    text: String,
    modifier: Modifier = Modifier,
    brush: Brush = SolidColor(Color.White),
    textColor: Color = InkPlum,
    compact: Boolean = false,   // phones: less padding, smaller text, still a big tap target
    onClick: () -> Unit,
) {
    Box(
        modifier
            .heightIn(min = if (compact) 56.dp else 64.dp)
            .shadow(3.dp, RoundedCornerShape(50))
            .clip(RoundedCornerShape(50))
            .background(brush)
            .clickable(onClick = onClick)
            .padding(horizontal = if (compact) 14.dp else 26.dp, vertical = if (compact) 8.dp else 12.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text, color = textColor, fontSize = if (compact) 17.sp else 21.sp, fontWeight = FontWeight.ExtraBold,
            textAlign = TextAlign.Center, maxLines = 1,
        )
    }
}

/** True on phones (narrow in portrait, short in landscape): compact buttons and text so the lane keeps its room. */
@Composable
fun isNarrow(): Boolean = LocalConfiguration.current.let { it.screenWidthDp < 600 || it.screenHeightDp < 500 }

/** True when the header can't fit title, tabs and toggles in one row (phones and tablets held upright). */
@Composable
fun stackHeader(): Boolean = LocalConfiguration.current.screenWidthDp < 840

@Composable
fun StraightLineGameScreen(state: StraightLineGameState, modifier: Modifier = Modifier) {
    // Frame clock: drives sparkles, the demo, the nudge pulse and Starline's bobbing.
    LaunchedEffect(state) { while (true) withFrameNanos { state.tick(it) } }

    Column(modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        LevelStrip(state)

        Box(
            Modifier
                .weight(1f)
                .fillMaxWidth()
                .shadow(4.dp, RoundedCornerShape(28.dp))
                .clip(RoundedCornerShape(28.dp))
                .background(Paper)
                .border(3.dp, Color(0xFFF1E7FF), RoundedCornerShape(28.dp)),
        ) {
            WritingLane(state, Modifier.fillMaxSize())
            // Starline's speech pill
            Text(
                state.message,
                modifier = Modifier
                    .align(Alignment.TopCenter)
                    .padding(top = 14.dp)
                    .fillMaxWidth(0.75f)
                    .clip(RoundedCornerShape(50))
                    .background(Color.White.copy(alpha = 0.93f))
                    .padding(horizontal = 22.dp, vertical = 10.dp),
                color = InkPlum, fontSize = if (isNarrow()) 15.sp else 20.sp, fontWeight = FontWeight.ExtraBold, textAlign = TextAlign.Center,
            )
            StarMeter(state.meterStars, Modifier.align(Alignment.TopEnd).padding(12.dp))
            // Big "🦄 ⭐⭐⭐ Hooray!" that pops up and floats away when a letter is finished.
            val e = (state.frameNanos - state.cheerStart) / 1e9f
            if (state.finished && state.cheerStart != 0L && e in 0f..2.2f) {
                val pop = if (e < 0.3f) 0.3f + e / 0.3f * 0.9f else if (e < 0.5f) 1.2f - (e - 0.3f) else 1f
                Text(
                    "🦄 ${"⭐".repeat(state.letterStars)}\n${state.cheerWord}",
                    modifier = Modifier
                        .align(Alignment.Center)
                        .graphicsLayer {
                            scaleX = pop; scaleY = pop
                            alpha = if (e > 1.8f) (2.2f - e) / 0.4f else 1f
                            translationY = if (e > 1.8f) -(e - 1.8f) * 120f * density else 0f
                        },
                    color = Color(0xFF8A5CF6), fontSize = 64.sp, lineHeight = 74.sp, fontWeight = FontWeight.Black, textAlign = TextAlign.Center,
                    style = TextStyle(shadow = Shadow(Color(0xFFFFE58A), blurRadius = 24f)),
                )
            }
        }

        val narrow = isNarrow()
        val m = if (narrow) Modifier.weight(1f) else Modifier
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(if (narrow) 8.dp else 12.dp, Alignment.CenterHorizontally)) {
            PillButton("🧽 Clear", m, compact = narrow) { state.clear() }
            PillButton(
                if (narrow) "✨ Demo" else "✨ Show Starline's Demo", m,
                brush = Brush.linearGradient(listOf(Color(0xFFFFF3C4), Color(0xFFFFD9EC))),
                compact = narrow,
            ) { state.startDemo() }
            PillButton(
                if (state.finished) "Next ▶ 🌟" else "Next ▶", m,
                brush = Brush.linearGradient(listOf(Color(0xFF9BE7C9), Color(0xFF9FD3FF))),
                compact = narrow,
            ) { state.next() }
        }
    }
}

@Composable
private fun StarMeter(filled: Int, modifier: Modifier = Modifier) {
    Row(modifier.semantics { contentDescription = "Star meter: $filled of 3 stars" }) {
        repeat(3) { i ->
            Text(
                "★", fontSize = if (isNarrow()) 28.sp else 40.sp,
                color = if (i < filled) Color(0xFFFFCF33) else Color(0xFFE9E1F5),
                modifier = Modifier.padding(horizontal = 2.dp),
            )
        }
    }
}

@Composable
private fun LevelStrip(state: StraightLineGameState) {
    val listState = rememberLazyListState()
    LaunchedEffect(state.index) { listState.animateScrollToItem(max(0, state.index - 2)) }
    @Suppress("UNUSED_VARIABLE") val refresh = state.bestVersion   // re-read saved stars when they change
    // Phones in landscape are short: drop the chip labels so the lane keeps its height.
    val compact = LocalConfiguration.current.screenHeightDp < 500
    LazyRow(state = listState, horizontalArrangement = Arrangement.spacedBy(10.dp), contentPadding = PaddingValues(4.dp)) {
        itemsIndexed(PracticeCatalog.items) { i, entry ->
            val current = i == state.index
            val stars = state.best(entry.id)
            Column(
                Modifier
                    .sizeIn(minWidth = if (compact) 56.dp else 76.dp, minHeight = if (compact) 52.dp else 76.dp)
                    .shadow(2.dp, RoundedCornerShape(22.dp))
                    .clip(RoundedCornerShape(22.dp))
                    .background(if (current) Brush.linearGradient(listOf(Color(0xFFFFF6C9), Color(0xFFFFE0F1))) else SolidColor(Color.White))
                    .then(if (current) Modifier.border(4.dp, PinkSoft, RoundedCornerShape(22.dp)) else Modifier)
                    .clickable { state.load(i) }
                    .semantics { contentDescription = "${if (entry.isLetter) "Letter ${entry.id}" else entry.label}, $stars stars" }
                    .padding(horizontal = 10.dp, vertical = 4.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center,
            ) {
                Text(entry.chip, fontSize = if (compact) 22.sp else 28.sp, fontWeight = FontWeight.Black, color = InkPlum)
                if (!compact) Text(entry.label, fontSize = 12.sp, fontWeight = FontWeight.Bold, color = SoftPlum)
                Text("★".repeat(stars), fontSize = 12.sp, color = Color(0xFFE0B400))
            }
        }
    }
}

/** The Canvas: guides, rainbow path, start dots, ink, nudge, Starline and sparkles + touch input. */
@Composable
private fun WritingLane(state: StraightLineGameState, modifier: Modifier) {
    val textMeasurer = rememberTextMeasurer()
    val starlineArt = rememberVectorPainter(ImageVector.vectorResource(R.drawable.starline_unicorn))
    Canvas(
        modifier
            .semantics { contentDescription = "Writing lane. Trace the rainbow path with your finger." }
            .pointerInput(Unit) {
                // One finger or stylus at a time; extra fingers and palms are ignored.
                awaitEachGesture {
                    val down = awaitFirstDown()
                    val geo = LaneGeometry(size.width.toFloat(), size.height.toFloat(), state.item.width, density)
                    if (!state.onDown(geo.toUnits(down.position))) return@awaitEachGesture
                    down.consume()
                    var ended = false
                    try {
                        while (true) {
                            val change = awaitPointerEvent().changes.firstOrNull { it.id == down.id } ?: break
                            // Historical samples give every stylus point between frames -> smoother ink.
                            change.historical.forEach { h -> state.onMove(geo, geo.toUnits(h.position)) }
                            state.onMove(geo, geo.toUnits(change.position))
                            change.consume()
                            if (!change.pressed) { ended = true; break }
                        }
                    } finally {
                        if (ended) state.onUp(geo) else state.onCancel()
                    }
                }
            },
    ) {
        val now = state.frameNanos                     // reading it = redraw every frame
        val geo = LaneGeometry(size.width, size.height, state.item.width, density)
        state.geometry = geo
        val strokes = state.item.strokes
        val cur = state.done.size
        val tSec = now / 1e9f

        twinkles(geo, tSec)
        drawGuides(geo)

        val demoStart = state.demoStart
        if (demoStart != null) {
            // ---- Starline's demo: golden ink grows stroke by stroke, Starline's horn leads it.
            strokes.forEach { rainbowPath(it, geo, tSec, 0.25f) }
            val e = max(0L, now - demoStart)
            val n = strokes.size
            val i = min((e / DEMO_STROKE_NS).toInt(), n - 1)
            val t = if (e / DEMO_STROKE_NS >= n) 1f else (e % DEMO_STROKE_NS).toFloat() / DEMO_STROKE_NS
            var tip = Offset.Zero
            for (k in 0..i) {
                val a = geo.toPx(strokes[k].start)
                tip = state.demoTip(k, if (k < i) 1f else t, geo)
                drawLine(Color(0x55FFE58A), a, tip, strokeWidth = geo.inkWidth * 1.8f, cap = StrokeCap.Round)
                drawLine(Color(0xFFFFBF1F), a, tip, strokeWidth = geo.inkWidth, cap = StrokeCap.Round)
            }
            val ps = geo.starlineSize
            drawStarline(starlineArt, tip.x - ps * HORN.x, tip.y + ps * HORN.y, ps, tSec)
        } else {
            // ---- Future strokes faint, current stroke bright.
            for (k in cur + 1 until strokes.size) rainbowPath(strokes[k], geo, tSec, 0.28f)
            if (!state.finished) rainbowPath(strokes[cur], geo, tSec, 1f)
            // Child's ink
            state.done.forEach { d -> drawInk(d.points, geo, InkColors[0], glitterSec = tSec) }
            state.fading.forEach { (pts, t0) ->
                drawInk(pts, geo, Color(0xFFB9A6DD), 1f - ((now - t0).coerceAtLeast(0L).toFloat() / FADE_NS).coerceIn(0f, 1f))
            }
            if (state.live.isNotEmpty()) drawInk(state.live, geo, InkColors[0], glitterSec = tSec)
            // Start dots: the current dot stays put; later dots sharing its spot (E, F, M…)
            // step up-right, away from Starline. Drawn last-to-first so the current dot is on top.
            val used = mutableListOf<Offset>()
            val dots = mutableListOf<Pair<Int, Offset>>()
            for (k in cur until strokes.size) {
                val p = geo.toPx(strokes[k].start)
                val clash = used.count { (it - p).getDistance() < 10f }
                used += p
                dots += k to Offset(clash * geo.letterH * 0.13f, -clash * geo.letterH * 0.13f)
            }
            dots.asReversed().forEach { (k, off) -> startDot(strokes[k], k + 1, k == cur, off, geo, tSec, textMeasurer) }
            // "Straighten Me!" nudge: soft pulsing dotted line, no red, no buzzer.
            state.nudge?.let { (k, t0) ->
                val e = max(0L, now - t0) / 1e9f
                val s = strokes[k]
                val a = geo.toPx(s.start); val b = geo.toPx(s.end)
                val alpha = 0.5f + 0.5f * sin(e * 6.2f)
                drawLine(
                    Color(0xFFB48BE8).copy(alpha = alpha), a, b, strokeWidth = geo.inkWidth * 0.6f, cap = StrokeCap.Round,
                    pathEffect = PathEffect.dashPathEffect(floatArrayOf(1f, geo.inkWidth)),
                )
                val label = textMeasurer.measure(
                    "Straighten Me! ✨",
                    TextStyle(color = Color(0xFF7A52C7), fontSize = 20.sp, fontWeight = FontWeight.Black),
                )
                val w = label.size.width + 30f
                val h = label.size.height + 14f
                val c = Offset((a.x + b.x) / 2, min(a.y, b.y) - 28f * geo.dp)
                drawRoundRect(Color(0xEEF3EAFF), Offset(c.x - w / 2, c.y - h / 2), Size(w, h), CornerRadius(h / 2))
                drawText(label, topLeft = Offset(c.x - label.size.width / 2, c.y - label.size.height / 2))
            }
            // Starline: waits beside the next start dot, or hops for joy when the item is done.
            val ps = geo.starlineSize
            if (state.finished) {
                val e = now - state.cheerStart
                val hop = if (e in 0 until CHEER_NS) e / 1.8e8f else 0f
                drawStarline(starlineArt, min(size.width - ps * 0.9f, geo.x0 + geo.letterH * state.item.width + ps * 0.9f), geo.lineY(1f), ps, tSec, hop)
            } else {
                val a = geo.toPx(strokes[cur].start)
                drawStarline(starlineArt, a.x - ps * 0.95f, min(size.height - 8f, a.y + ps * 0.9f), ps, tSec)
            }
        }

        // Sparkles
        state.sparks.forEach { p ->
            drawSparkle(Offset(p.x, p.y), p.r, p.rot, Color.hsv(p.hue, 0.55f, 1f).copy(alpha = p.life))
        }
    }
}

// ---------------------------------------------------------------- Canvas helpers

private fun DrawScope.drawGuides(g: LaneGeometry) {
    // Top cap line
    drawLine(Color(0xFF9FD3FF), Offset(g.left, g.lineY(0f)), Offset(g.right, g.lineY(0f)), 4f * g.dp, StrokeCap.Round)
    // Middle dashed line
    drawLine(
        Color(0xFFFFB3D6), Offset(g.left, g.lineY(0.5f)), Offset(g.right, g.lineY(0.5f)), 3f * g.dp,
        pathEffect = PathEffect.dashPathEffect(floatArrayOf(16f * g.dp, 14f * g.dp)),
    )
    // Baseline: a little thicker and grassy, "the ground"
    drawLine(Color(0xFF7FD8A8), Offset(g.left, g.lineY(1f)), Offset(g.right, g.lineY(1f)), 6f * g.dp, StrokeCap.Round)
}

/** Glowing dotted rainbow path; dots march gently in the stroke direction. */
private fun DrawScope.rainbowPath(s: Stroke, g: LaneGeometry, tSec: Float, alpha: Float) {
    val a = g.toPx(s.start); val b = g.toPx(s.end)
    val len = (b - a).getDistance()
    val gap = max(14f * g.dp, g.letterH * 0.055f)
    val n = max(2, (len / gap).toInt())
    val shift = (tSec / 0.6f) % 1f
    val r = max(4f * g.dp, g.letterH * 0.018f)
    for (i in 0..n) {
        val t = min(1f, (i + shift) / n)
        val c = Offset(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t)
        if (alpha > 0.5f) drawCircle(Color(0xFFFFF2A8).copy(alpha = 0.35f), r * 2.2f, c)   // glow
        drawCircle(Color.hsv((i * 28f + tSec * 50f) % 360f, 0.5f, 1f).copy(alpha = alpha), r, c)
    }
}

/** Numbered start dot with an arrowhead pointing the way. */
private fun DrawScope.startDot(
    s: Stroke, num: Int, active: Boolean, labelOffset: Offset, g: LaneGeometry, tSec: Float,
    tm: androidx.compose.ui.text.TextMeasurer,
) {
    val a = g.toPx(s.start); val b = g.toPx(s.end)
    val r = max(16f * g.dp, g.letterH * 0.06f)
    val color = DotColors[(num - 1) % 4]
    val c = a + labelOffset
    val alpha = if (active) 1f else 0.45f
    if (active) drawCircle(color.copy(alpha = 0.25f + 0.1f * sin(tSec * 4f)), r * 1.6f, c)   // pulsing glow
    drawCircle(color.copy(alpha = alpha), r, c)
    val label = tm.measure(num.toString(), TextStyle(color = Color.White, fontSize = (r * 1.1f / g.dp / fontScale).sp, fontWeight = FontWeight.Black))
    drawText(label, topLeft = Offset(c.x - label.size.width / 2f, c.y - label.size.height / 2f), alpha = alpha)
    if (active) {
        val ang = atan2(b.y - a.y, b.x - a.x)
        val d = r * 2.4f
        val p = Offset(a.x + cos(ang) * d, a.y + sin(ang) * d)
        fun rot(x: Float, y: Float) = Offset(p.x + x * cos(ang) - y * sin(ang), p.y + x * sin(ang) + y * cos(ang))
        val arrow = Path().apply {
            val t1 = rot(r * 0.7f, 0f); val t2 = rot(-r * 0.4f, -r * 0.55f); val t3 = rot(-r * 0.4f, r * 0.55f)
            moveTo(t1.x, t1.y); lineTo(t2.x, t2.y); lineTo(t3.x, t3.y); close()
        }
        drawPath(arrow, color)
    }
}

/** Smooth ink: quadratic curves through the midpoints of the recorded points. */
private fun DrawScope.drawInk(pts: List<Offset>, g: LaneGeometry, color: Color, alpha: Float = 1f, glitterSec: Float? = null) {
    if (pts.size < 2) return
    val p = pts.map { g.toPx(it) }
    val path = Path().apply {
        moveTo(p[0].x, p[0].y)
        for (i in 1 until p.size - 1) {
            val m = (p[i] + p[i + 1]) / 2f
            quadraticBezierTo(p[i].x, p[i].y, m.x, m.y)
        }
        lineTo(p.last().x, p.last().y)
    }
    val style = InkStyle(width = g.inkWidth, cap = StrokeCap.Round, join = StrokeJoin.Round)
    if (glitterSec == null) { drawPath(path, color.copy(alpha = alpha), style = style); return }
    // Rainbow glitter ink: a soft golden glow, a rainbow from the first point to the last, twinkling specks.
    drawPath(path, Color(0x55FFF2A8), style = InkStyle(width = g.inkWidth * 1.7f, cap = StrokeCap.Round, join = StrokeJoin.Round))
    val end = if ((p.last() - p[0]).getDistance() < 1f) p[0] + Offset(1f, 1f) else p.last()
    drawPath(path, Brush.linearGradient(Rainbow, p[0], end), alpha = alpha, style = style)
    for (i in p.indices step 3) {
        val tw = 0.5f + 0.5f * sin(glitterSec * 5.5f + i * 1.7f)
        val o = ((i * 7919) % 11 - 5) / 5f * g.inkWidth * 0.28f
        drawCircle(
            (if (i % 2 == 1) Color.White else Color(0xFFFFF7C2)).copy(alpha = alpha * tw),
            g.inkWidth * 0.13f * (0.6f + tw * 0.6f), Offset(p[i].x + o, p[i].y - o),
        )
    }
}

private val Rainbow = listOf(
    Color(0xFFFF7EB6), Color(0xFFFFB36B), Color(0xFFFFD84D), Color(0xFF5FD6A0), Color(0xFF5CC2FF), Color(0xFFA98BF5),
)

/** Soft twinkles at fixed spots around the edges, kept out of the writing area so they never distract. */
private fun DrawScope.twinkles(g: LaneGeometry, tSec: Float) {
    for (i in 0 until 26) {
        val x = size.width * ((i * 0.618034f) % 1f)
        val y = size.height * ((i * 0.381966f + 0.13f) % 1f)
        if (y > g.lineY(0f) - 30f * g.dp && y < g.lineY(1f) + 30f * g.dp && x > g.left - 20f * g.dp && x < g.right + 20f * g.dp) continue
        val a = 0.25f + 0.35f * (0.5f + 0.5f * sin(tSec / 0.7f + i * 1.3f))
        val r = (3f + (i % 4) * 2f) * g.dp * (1f + 0.25f * sin(tSec / 0.5f + i * 1.3f))
        drawSparkle(Offset(x, y), r, i * 1.3f, Color.hsv((i * 47f) % 360f, 0.45f, 1f).copy(alpha = a))
    }
}

/** Four-point star sparkle. */
private fun DrawScope.drawSparkle(c: Offset, r: Float, rot: Float, color: Color) {
    val path = Path()
    for (i in 0 until 8) {
        val a = rot + i * PI.toFloat() / 4f
        val rr = if (i % 2 == 1) r * 0.4f else r
        val x = c.x + cos(a) * rr
        val y = c.y + sin(a) * rr
        if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
    }
    path.close()
    drawPath(path, color)
}

/** Starline's horn tip relative to her hooves, in units of her size s (aims the demo). */
private val HORN = Offset(55f / 120f, 200f / 120f)

/**
 * Starline, drawn from res/drawable/starline_unicorn.xml (the same artwork as the web SVG).
 * Viewport 200x220, facing right, hooves at (95,212), horn tip at (150,12).
 * (x, y) = where her hooves touch the ground, s = size, hop = hop phase (0 = standing).
 */
fun DrawScope.drawStarline(art: Painter, x: Float, y: Float, s: Float, tSec: Float, hop: Float = 0f) {
    val k = s / 120f
    val bob = sin(tSec * 3.3f) * s * 0.03f
    val jump = -abs(sin(hop)) * s * 0.5f
    translate(x, y + bob + jump) {
        rotate(sin(tSec * 2.2f) * 1.4f, pivot = Offset.Zero) {          // a gentle, breathing sway
            translate(-95f * k, -212f * k) {
                with(art) { draw(Size(200f * k, 220f * k)) }
            }
        }
    }
}

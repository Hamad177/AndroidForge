package com.castleofunicorns.app

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.media.MediaPlayer
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import java.util.concurrent.Executors
import kotlin.math.PI
import kotlin.math.exp
import kotlin.math.min
import kotlin.math.sin

/** Castle of Unicorns: one activity, two tabs (Practice + Story Book). */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { CastleApp() } }
    }
}

@Composable
fun CastleApp() {
    val context = LocalContext.current
    val game = remember { StraightLineGameState(context.getSharedPreferences("castle", Context.MODE_PRIVATE)) }
    val reader = remember { StoryReader(context) }
    val music = remember { Music(context) }
    var storiesTab by rememberSaveable { mutableStateOf(false) }

    // Release the speech engine and the music player with the screen; go quiet when the app leaves the foreground.
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    DisposableEffect(lifecycle) {
        val obs = LifecycleEventObserver { _, e ->
            if (e == Lifecycle.Event.ON_STOP) { reader.stop(); music.background(true) }
            if (e == Lifecycle.Event.ON_START) music.background(false)
        }
        lifecycle.addObserver(obs)
        onDispose { lifecycle.removeObserver(obs); reader.shutdown(); music.release() }
    }
    // Read-aloud has its own voice: hold the music while it speaks.
    LaunchedEffect(reader.readingIndex >= 0) { music.hold(reader.readingIndex >= 0) }

    Box(Modifier.fillMaxSize().background(Brush.linearGradient(listOf(Color(0xFFFDF4FF), Color(0xFFE9F3FF))))) {
    SparkleSky(Modifier.fillMaxSize())
    Column(
        Modifier
            .fillMaxSize()
            .safeDrawingPadding()
            .padding(14.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        // Header: title, two tabs, music + sound toggles. Wide screens: one row.
        // Phones: title + toggles on top, tabs below (one row would squeeze the title to nothing).
        val narrow = isNarrow()
        val stack = stackHeader()
        val on = Brush.linearGradient(listOf(Lilac, PinkSoft))
        val off = Brush.linearGradient(listOf(Color.White, Color.White))
        val tabs: @Composable RowScope.() -> Unit = {
            val m = if (stack) Modifier.weight(1f) else Modifier
            PillButton("✏️ Practice", m, brush = if (!storiesTab) on else off, textColor = if (!storiesTab) Color.White else InkPlum, compact = narrow) {
                storiesTab = false; reader.stop()
            }
            PillButton("📖 Story Book", m, brush = if (storiesTab) on else off, textColor = if (storiesTab) Color.White else InkPlum, compact = narrow) {
                storiesTab = true
            }
        }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(if (narrow) 8.dp else 12.dp)) {
            Column(Modifier.weight(1f)) {
                Text(
                    "🏰 Castle of Unicorns", fontSize = if (narrow) 22.sp else 26.sp, fontWeight = FontWeight.ExtraBold, color = InkPlum,
                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
                if (!narrow) Text(
                    "Straight lines & stories with Starline the Unicorn", fontSize = 15.sp, fontWeight = FontWeight.SemiBold, color = SoftPlum,
                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
            }
            if (!stack) tabs()
            PillButton(
                "🎵",
                compact = narrow,
                textColor = if (music.on) InkPlum else InkPlum.copy(alpha = 0.45f),
                modifier = Modifier.semantics { contentDescription = if (music.on) "Music on" else "Music off" },
            ) { music.toggle() }
            PillButton(
                if (game.soundOn) "🔊" else "🔇",
                compact = narrow,
                modifier = Modifier.semantics { contentDescription = if (game.soundOn) "Sound on" else "Sound off" },
            ) { game.toggleSound() }
        }
        if (stack) Row(horizontalArrangement = Arrangement.spacedBy(8.dp), content = tabs)

        if (storiesTab) {
            StoryBookScreen(reader, onVideoPlaying = { music.hold(it) }, onPractice = { letter ->
                game.load(PracticeCatalog.indexOf(letter))
                storiesTab = false
            })
        } else {
            StraightLineGameScreen(game)
        }
    }
    }
}

/** Stars, hearts and sparkles drifting slowly up behind everything (fixed seeds: the same sky every time). */
@Composable
private fun SparkleSky(modifier: Modifier) {
    val t by produceState(0L) { while (true) withFrameNanos { value = it } }
    val colors = remember { listOf(Color(0xFFFFD84D), Color(0xFFFF9ECF), Color(0xFFC7A8FF), Color(0xFF9FD3FF), Color(0xFFFFB3D6)) }
    Canvas(modifier) {
        val sec = t / 1e9f
        for (i in 0 until 16) {
            val period = 18f + (i * 7) % 16
            val phase = ((sec / period) + i * 0.37f) % 1f
            val x = size.width * ((i * 0.618034f) % 1f) + sin(sec * 0.6f + i) * 18f * density
            val y = size.height * (1.05f - phase * 1.15f)
            val r = (7f + (i * 13) % 12) * density
            val c = colors[i % colors.size].copy(alpha = 0.45f)
            if (i % 4 == 3) drawHeart(Offset(x, y), r, c) else drawStarShape(Offset(x, y), r, sec * 0.8f + i, c)
        }
    }
}

private fun androidx.compose.ui.graphics.drawscope.DrawScope.drawStarShape(c: Offset, r: Float, rot: Float, color: Color) {
    val path = androidx.compose.ui.graphics.Path()
    for (i in 0 until 8) {
        val a = rot + i * PI.toFloat() / 4f
        val rr = if (i % 2 == 1) r * 0.4f else r
        val x = c.x + kotlin.math.cos(a) * rr
        val y = c.y + sin(a) * rr
        if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
    }
    path.close()
    drawPath(path, color)
}

private fun androidx.compose.ui.graphics.drawscope.DrawScope.drawHeart(c: Offset, r: Float, color: Color) {
    val path = androidx.compose.ui.graphics.Path().apply {
        moveTo(c.x, c.y + r * 0.8f)
        cubicTo(c.x - r * 1.3f, c.y, c.x - r * 0.8f, c.y - r * 1.1f, c.x, c.y - r * 0.4f)
        cubicTo(c.x + r * 0.8f, c.y - r * 1.1f, c.x + r * 1.3f, c.y, c.x, c.y + r * 0.8f)
        close()
    }
    drawPath(path, color)
}

/**
 * The fluffy music-box lullaby (res/raw/lullaby.ogg, made by tools/make_music.py), looped.
 * Off until the child taps 🎵; the choice is remembered. It pauses while a story video or
 * the read-aloud voice plays, and whenever the app is in the background.
 */
class Music(context: Context) {
    private val app = context.applicationContext
    private val prefs = app.getSharedPreferences("castle", Context.MODE_PRIVATE)
    private var player: MediaPlayer? = null
    private var held = false
    private var away = false

    var on by mutableStateOf(prefs.getBoolean("music", false))
        private set

    fun toggle() { on = !on; prefs.edit().putBoolean("music", on).apply(); sync() }
    fun hold(h: Boolean) { held = h; sync() }
    fun background(b: Boolean) { away = b; sync() }
    fun release() { player?.release(); player = null }

    private fun sync() {
        val play = on && !held && !away
        if (play) {
            val p = player ?: MediaPlayer.create(app, R.raw.lullaby)?.apply { isLooping = true; setVolume(0.35f, 0.35f) }
            player = p
            if (p != null && !p.isPlaying) p.start()
        } else player?.takeIf { it.isPlaying }?.pause()
    }
}

/**
 * Gentle sound effects: short sine chimes synthesized on the fly, so the app ships no audio files.
 * Quiet by design; a wrong stroke gets a soft two-note "hmm-mm", never a buzzer.
 */
object Chime {
    private const val RATE = 22050
    private val pool = Executors.newCachedThreadPool()

    /** Plays [freqs] (Hz) as an arpeggio, one every [stepSec] seconds. */
    fun play(freqs: FloatArray, stepSec: Float = 0.09f, durSec: Float = 0.35f, vol: Float = 0.18f) {
        if (freqs.isEmpty()) return
        pool.execute {
            try {
                val total = ((stepSec * (freqs.size - 1) + durSec) * RATE).toInt()
                val buf = FloatArray(total)
                val n = (durSec * RATE).toInt()
                freqs.forEachIndexed { i, f ->
                    val off = (i * stepSec * RATE).toInt()
                    for (k in 0 until min(n, total - off)) {
                        val t = k.toFloat() / RATE
                        val env = min(1f, t / 0.02f) * exp(-4f * t / durSec)   // soft attack, gentle fade
                        buf[off + k] += vol * env * sin(2.0 * PI * f * t).toFloat()
                    }
                }
                val pcm = ShortArray(total) { (buf[it].coerceIn(-1f, 1f) * Short.MAX_VALUE).toInt().toShort() }
                val track = AudioTrack.Builder()
                    .setAudioAttributes(
                        AudioAttributes.Builder()
                            .setUsage(AudioAttributes.USAGE_GAME)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                            .build(),
                    )
                    .setAudioFormat(
                        AudioFormat.Builder()
                            .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                            .setSampleRate(RATE)
                            .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                            .build(),
                    )
                    .setTransferMode(AudioTrack.MODE_STATIC)
                    .setBufferSizeInBytes(pcm.size * 2)
                    .build()
                track.write(pcm, 0, pcm.size)
                track.play()
                Thread.sleep(total * 1000L / RATE + 50)
                track.release()
            } catch (_: Exception) {
                // Sound is optional: never let audio trouble interrupt the child.
            }
        }
    }
}

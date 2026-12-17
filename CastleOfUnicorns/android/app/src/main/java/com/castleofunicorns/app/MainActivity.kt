package com.castleofunicorns.app

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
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
    var storiesTab by rememberSaveable { mutableStateOf(false) }

    // Release the speech engine with the screen; go quiet when the app leaves the foreground.
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    DisposableEffect(lifecycle) {
        val obs = LifecycleEventObserver { _, e -> if (e == Lifecycle.Event.ON_STOP) reader.stop() }
        lifecycle.addObserver(obs)
        onDispose { lifecycle.removeObserver(obs); reader.shutdown() }
    }

    Column(
        Modifier
            .fillMaxSize()
            .background(Brush.linearGradient(listOf(Color(0xFFFDF4FF), Color(0xFFE9F3FF))))
            .safeDrawingPadding()
            .padding(14.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        // Header: title, two tabs, sound toggle
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Column(Modifier.weight(1f)) {
                Text("🏰 Castle of Unicorns", fontSize = 26.sp, fontWeight = FontWeight.ExtraBold, color = InkPlum)
                Text("Straight lines & stories with Starline the Unicorn", fontSize = 15.sp, fontWeight = FontWeight.SemiBold, color = SoftPlum)
            }
            val on = Brush.linearGradient(listOf(Lilac, PinkSoft))
            val off = Brush.linearGradient(listOf(Color.White, Color.White))
            PillButton("✏️ Practice", brush = if (!storiesTab) on else off, textColor = if (!storiesTab) Color.White else InkPlum) {
                storiesTab = false; reader.stop()
            }
            PillButton("📖 Story Book", brush = if (storiesTab) on else off, textColor = if (storiesTab) Color.White else InkPlum) {
                storiesTab = true
            }
            PillButton(
                if (game.soundOn) "🔊" else "🔇",
                modifier = Modifier.semantics { contentDescription = if (game.soundOn) "Sound on" else "Sound off" },
            ) { game.toggleSound() }
        }

        if (storiesTab) {
            StoryBookScreen(reader, onPractice = { letter ->
                game.load(PracticeCatalog.indexOf(letter))
                storiesTab = false
            })
        } else {
            StraightLineGameScreen(game)
        }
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

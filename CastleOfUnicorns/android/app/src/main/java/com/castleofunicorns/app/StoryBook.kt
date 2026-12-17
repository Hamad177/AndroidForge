package com.castleofunicorns.app

import android.content.Context
import android.net.Uri
import android.widget.MediaController
import android.widget.VideoView
import android.os.Handler
import android.os.Looper
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.foundation.layout.aspectRatio
import java.util.Locale

/* ============================================================================
 *  Story Book: the six Starline adventures, short and simple for 6-year-olds.
 *  Each book opens with its narrated video (res/raw/story_<id>.mp4, made by
 *  tools/make_story_videos.py), then the words with a read-aloud reader
 *  (Android Text-to-Speech), and a "Practice" button for the matching letter.
 *  The text is identical to content/stories.json and STORIES in web/index.html.
 * ========================================================================== */

val Stories: List<Story> = listOf(
    Story(
        id = "bridge", video = R.raw.story_bridge,
        title = "Starline and the Cloud Bridge",
        art = "🌈🐰☁️",
        letter = "H", word = "Hop",
        color = Color(0xFFFFE0F1),
        paragraphs = listOf(
            "This is Starline, the sparkly unicorn.",
            "Baby Bunny wants to see Grandma Bunny.",
            "But the clouds are bouncy. Boing! Boing!",
            "Starline makes a bridge with her horn. Down. Down. Then across!",
            "Look! The bridge is the letter H. H is for Hop!",
            "Hop, hop, hop! Baby Bunny hugs Grandma. Hurray!",
            "Now it is your turn. Can you draw an H?",
        ),
    ),
    Story(
        id = "lantern", video = R.raw.story_lantern,
        title = "Starline's Light in the Woods",
        art = "🦉🌲✨",
        letter = "I", word = "Light",
        color = Color(0xFFE6F0FF),
        paragraphs = listOf(
            "The woods are dark and quiet.",
            "Ollie the Owl is lost. Hoo! Hoo!",
            "Which way is home?",
            "Starline's horn glows. She makes a line of light, straight down. A line on top. A line at the bottom.",
            "It is the letter I. I is for Light!",
            "Ollie follows the light all the way home. Thank you, Starline!",
            "Now it is your turn. Can you draw an I?",
        ),
    ),
    Story(
        id = "cupcakes", video = R.raw.story_cupcakes,
        title = "Starline and the Cupcakes",
        art = "🦡🧁🫐",
        letter = "L", word = "Line",
        color = Color(0xFFFFF3CF),
        paragraphs = listOf(
            "It is picnic day in the garden.",
            "Barnaby Badger made twelve yummy cupcakes.",
            "Oh no! The cupcakes are all mixed up.",
            "Starline draws a line down. Then a line across.",
            "It is the letter L. L is for Line!",
            "Now the cupcakes sit in a neat line. Yum! Picnic time!",
            "Now it is your turn. Can you draw an L?",
        ),
    ),
    Story(
        id = "track", video = R.raw.story_track,
        title = "Tilly Turtle's Track",
        art = "🐢🌰💧",
        letter = "T", word = "Track",
        color = Color(0xFFDDF7EA),
        paragraphs = listOf(
            "Tilly Turtle has a round, brown acorn.",
            "She wants it to roll down to the pond.",
            "But the hill is bumpy. Bump! Bump! Oops!",
            "Starline makes a track. A line across the top. Then a line straight down.",
            "It is the letter T. T is for Track!",
            "The acorn rolls down, down, down. Splash! Yay!",
            "Now it is your turn. Can you draw a T?",
        ),
    ),
    Story(
        id = "mail", video = R.raw.story_mail,
        title = "Starline's Party Mail",
        art = "🐿️✉️🎂",
        letter = "E", word = "Envelope",
        color = Color(0xFFEFE4FF),
        paragraphs = listOf(
            "Sunny Squirrel is having a birthday party!",
            "She has party envelopes for all her friends.",
            "But the sun is going down. Hurry!",
            "Starline zooms to help. Down. Across the top. Across the middle. Across the bottom.",
            "Her path is the letter E. E is for Envelope!",
            "All the friends come to the party. Happy birthday, Sunny!",
            "Now it is your turn. Can you draw an E?",
        ),
    ),
    Story(
        id = "kite", video = R.raw.story_kite,
        title = "Fizzle Fox's Rainbow Kite",
        art = "🦊🪁🌬️",
        letter = "F", word = "Fly",
        color = Color(0xFFFFE6D6),
        paragraphs = listOf(
            "Fizzle Fox has a rainbow kite.",
            "He wants it to fly up high.",
            "But the kite wiggles and falls. Flop!",
            "Starline says, keep it straight! Down. Across the top. Across the middle.",
            "That is the letter F. F is for Fly!",
            "Up, up, up goes the kite! Fizzle is so happy.",
            "Now it is your turn. Can you draw an F?",
        ),
    ),
)

/**
 * Reads a story aloud one paragraph at a time, so the paragraph being read can be highlighted.
 * [readingIndex] is -1 when silent. Works with whatever TTS engine the tablet has installed.
 */
class StoryReader(context: Context) : TextToSpeech.OnInitListener {
    private val tts = TextToSpeech(context.applicationContext, this)
    private val main = Handler(Looper.getMainLooper())
    private var lastIndex = -1

    /** False until the engine is ready (or forever, if the tablet has no English voice). */
    var ready by mutableStateOf(false)
        private set
    var readingIndex by mutableIntStateOf(-1)
        private set

    override fun onInit(status: Int) {
        if (status != TextToSpeech.SUCCESS) return
        val lang = tts.setLanguage(Locale.US)
        tts.setSpeechRate(0.9f)   // a little slower for young listeners
        tts.setPitch(1.1f)
        tts.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(utteranceId: String?) {
                val i = utteranceId?.toIntOrNull() ?: return
                main.post { readingIndex = i }
            }
            override fun onDone(utteranceId: String?) {
                if (utteranceId?.toIntOrNull() == lastIndex) main.post { readingIndex = -1 }
            }
            @Deprecated("Deprecated in Java")
            override fun onError(utteranceId: String?) { main.post { readingIndex = -1 } }
        })
        ready = lang != TextToSpeech.LANG_MISSING_DATA && lang != TextToSpeech.LANG_NOT_SUPPORTED
    }

    fun read(paragraphs: List<String>) {
        if (!ready) return
        lastIndex = paragraphs.lastIndex
        paragraphs.forEachIndexed { i, p ->
            tts.speak(p, if (i == 0) TextToSpeech.QUEUE_FLUSH else TextToSpeech.QUEUE_ADD, null, i.toString())
        }
        readingIndex = 0
    }

    fun stop() {
        tts.stop()
        readingIndex = -1
    }

    fun shutdown() = tts.shutdown()
}

@Composable
fun StoryBookScreen(
    reader: StoryReader,
    onVideoPlaying: (Boolean) -> Unit,
    onPractice: (letter: String) -> Unit,
    modifier: Modifier = Modifier,
) {
    var open by remember { mutableStateOf<Story?>(null) }
    val story = open
    if (story == null) {
        LazyVerticalGrid(
            columns = GridCells.Adaptive(260.dp),
            modifier = modifier.fillMaxSize(),
            horizontalArrangement = Arrangement.spacedBy(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
            contentPadding = PaddingValues(4.dp),
        ) {
            items(Stories) { st ->
                Column(
                    Modifier
                        .heightIn(min = 170.dp)
                        .shadow(4.dp, RoundedCornerShape(28.dp))
                        .clip(RoundedCornerShape(28.dp))
                        .background(st.color)
                        .clickable { open = st }
                        .padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    Text(st.art, fontSize = 44.sp)
                    Text(st.title, fontSize = 21.sp, fontWeight = FontWeight.ExtraBold, color = InkPlum)
                    Text("Practice: ${st.letter} for ${st.word}", fontSize = 16.sp, fontWeight = FontWeight.Bold, color = SoftPlum)
                }
            }
        }
    } else {
        StoryReaderView(
            story, reader, onVideoPlaying,
            onBack = { reader.stop(); open = null },
            onPractice = { reader.stop(); onPractice(story.letter) },
            modifier = modifier,
        )
    }
}

@Composable
private fun StoryReaderView(
    story: Story,
    reader: StoryReader,
    onVideoPlaying: (Boolean) -> Unit,
    onBack: () -> Unit,
    onPractice: () -> Unit,
    modifier: Modifier,
) {
    val list = rememberLazyListState()
    val reading = reader.readingIndex
    var video by remember { mutableStateOf<StoryVideoView?>(null) }
    // Keep the paragraph being read on screen (+3 skips the video, art and title rows).
    LaunchedEffect(reading) { if (reading >= 0) { video?.pause(); list.animateScrollToItem(reading + 3) } }
    DisposableEffect(story) { onDispose { reader.stop(); video?.stopPlayback(); onVideoPlaying(false) } }

    Column(modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        val narrow = isNarrow()
        Row(horizontalArrangement = Arrangement.spacedBy(if (narrow) 8.dp else 10.dp), verticalAlignment = Alignment.CenterVertically) {
            PillButton(if (narrow) "◀" else "◀ Books", compact = narrow, onClick = onBack)
            if (reader.ready) {
                PillButton(
                    if (reading >= 0) (if (narrow) "⏹ Stop" else "⏹ Stop Reading") else (if (narrow) "🔊 Read" else "🔊 Read to Me"),
                    brush = Brush.linearGradient(listOf(Color(0xFFFFF3C4), Color(0xFFFFD9EC))),
                    compact = narrow,
                ) { if (reading >= 0) reader.stop() else { video?.pause(); reader.read(story.paragraphs) } }
            }
            PillButton(
                if (narrow) "✏️ Practice ${story.letter}" else "✏️ Practice ${story.letter} for ${story.word}",
                brush = Brush.linearGradient(listOf(Color(0xFF9BE7C9), Color(0xFF9FD3FF))),
                compact = narrow,
                onClick = onPractice,
            )
        }
        LazyColumn(
            state = list,
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .shadow(4.dp, RoundedCornerShape(28.dp))
                .clip(RoundedCornerShape(28.dp))
                .background(Color(0xFFFFFDFA))
                .padding(horizontal = if (narrow) 14.dp else 32.dp),
            contentPadding = PaddingValues(vertical = 24.dp),
            verticalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            item {
                // The narrated story video, with standard play / pause / seek controls.
                AndroidView(
                    factory = { ctx ->
                        StoryVideoView(ctx, onVideoPlaying).apply {
                            setVideoURI(Uri.parse("android.resource://${ctx.packageName}/${story.video}"))
                            setMediaController(MediaController(ctx).also { it.setAnchorView(this) })
                            setOnPreparedListener { seekTo(1500) }          // show a picture, not black
                            setOnCompletionListener { onVideoPlaying(false) }
                            contentDescription = "Watch the story: ${story.title}"
                            video = this
                        }
                    },
                    modifier = Modifier
                        .fillMaxWidth()
                        .aspectRatio(16f / 9f)
                        .clip(RoundedCornerShape(22.dp))
                        .background(Color(0xFF2A2140)),
                )
            }
            item { Text(story.art, fontSize = 64.sp, modifier = Modifier.fillMaxWidth().wrapContentWidth()) }
            item { Text(story.title, fontSize = 32.sp, fontWeight = FontWeight.ExtraBold, color = InkPlum) }
            itemsIndexed(story.paragraphs) { i, p ->
                Text(
                    p,
                    fontSize = 26.sp, lineHeight = 40.sp, color = InkPlum,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(14.dp))
                        .background(if (i == reading) Color(0xFFFFF1B8) else Color.Transparent)
                        .padding(horizontal = 10.dp, vertical = 4.dp),
                )
            }
        }
    }
}

/** A VideoView that reports play / pause, so the background music can step aside while a story plays. */
class StoryVideoView(context: Context, private val onPlaying: (Boolean) -> Unit) : VideoView(context) {
    override fun start() { super.start(); onPlaying(true) }
    override fun pause() { super.pause(); onPlaying(false) }
}

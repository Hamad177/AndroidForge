package com.castleofunicorns.app

import android.content.Context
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
import java.util.Locale

/* ============================================================================
 *  Story Book: the six Starline adventures, a read-aloud reader (Android Text-to-Speech)
 *  and a "Practice" button that jumps straight to the matching letter.
 *  The story text is identical to STORIES in web/index.html.
 * ========================================================================== */

val Stories: List<Story> = listOf(
    Story(
        title = "Starline and the Straight Cloud Bridge",
        art = "🌈🐰☁️",
        letter = "H", word = "Hop",
        color = Color(0xFFFFE0F1),
        paragraphs = listOf(
            "High above the meadow, the clouds were puffy and bouncy, like giant marshmallow pillows.",
            "Baby Bunny wanted to visit Grandma Bunny on the other side of the sky. But every time she hopped, the clouds went boing, boing, boing, and she wobbled all over the place.",
            "\"Oh dear,\" sniffed Baby Bunny. \"I keep bouncing the wrong way!\"",
            "Starline the Unicorn trotted over, her lavender mane sparkling. \"Don't worry, Baby Bunny. Let's build a straight bridge together.\"",
            "Starline pointed her glowing horn at the first cloud. She started at the top and drew a long, steady line straight down. Then she drew another straight line down, right beside it.",
            "\"Now for the middle,\" said Starline. She drew a careful line straight across, from one side to the other, right across the middle. The two tall posts and the strong crossing line made a shape like the letter H.",
            "\"H is for Hop!\" giggled Baby Bunny. She took a big breath and hopped, hop, hop, hop, straight across the rainbow bridge without a single wobble.",
            "Grandma Bunny gave her the biggest, fluffiest hug. And the straight bridge shimmered in the sky all afternoon.",
            "Now it is your turn. Can you draw a straight H for Hop, just like Starline?",
        ),
    ),
    Story(
        title = "The Whispering Woods Lantern",
        art = "🦉🌲🏮",
        letter = "I", word = "Light",
        color = Color(0xFFE6F0FF),
        paragraphs = listOf(
            "When the sun went to sleep, the Whispering Woods grew dark and quiet. The leaves whispered, shh, shh, shh.",
            "Ollie the Owl had been out exploring, and now he could not find the path back to his cozy tree home.",
            "\"Hoo, hoo,\" Ollie called softly. \"Which way is home?\"",
            "Starline the Unicorn heard him. \"I can help, Ollie. My horn can make a lantern light.\"",
            "Starline closed her eyes and let her horn glow. Then she shone one clean, straight beam of light, from the top of the trees all the way down to the path. It did not wiggle. It did not wobble. It was tall and straight, like the letter I.",
            "To make the light extra bright, Starline added a little flat line across the top and another flat line across the bottom, like a lantern's lid and base.",
            "\"I is for Light!\" said Starline. \"An I-shaped light shows the way.\"",
            "Ollie followed the straight, shining beam, step by step, until he saw his round door in the old oak tree. \"Thank you, Starline! Hoo-ray!\"",
            "Can you shine a straight I just like Starline's lantern? Start at the top and go straight down.",
        ),
    ),
    Story(
        title = "Starlight Cupcake Helpers",
        art = "🦡🧁🫐",
        letter = "L", word = "Line",
        color = Color(0xFFFFF3CF),
        paragraphs = listOf(
            "It was picnic day in the garden, and Badger Barnaby had baked twelve berry cupcakes with purple frosting and a blueberry on top.",
            "But when he set them on the table, they were all jumbled up. Some were too close, some were too far, and one was nearly falling off the edge!",
            "\"Oh my,\" said Barnaby, scratching his stripy head. \"I want them in a neat, straight row.\"",
            "Starline the Unicorn smiled. \"Let's use a helper line, Barnaby.\"",
            "With her horn, Starline drew a tall line straight down the side of the table. Then, from the bottom, she drew a long line straight across. Together they made the letter L.",
            "\"L is for Line!\" said Starline. Barnaby placed the cupcakes one by one along the bottom of the L. One, two, three, four, five, six, seven, eight, nine, ten, eleven, twelve!",
            "Every cupcake sat in a perfect, straight row. The bees buzzed and the butterflies fluttered over to admire them.",
            "Everyone shared the cupcakes, and the picnic was the yummiest one ever.",
            "Now you try! Draw a straight L. Go down, then go across.",
        ),
    ),
    Story(
        title = "Tilly Turtle's Tidy Track",
        art = "🐢🌰🪨",
        letter = "T", word = "Track",
        color = Color(0xFFDDF7EA),
        paragraphs = listOf(
            "Tilly Turtle loved to roll acorns down the hill to Turtle Pond, where her friends were waiting.",
            "But the hill was bumpy. The acorns went bump, bonk, and boing, and rolled off into the grass.",
            "\"My acorns keep getting lost,\" sighed Tilly. \"I need a tidy track.\"",
            "Starline the Unicorn knelt beside her. \"We can build one with pebbles. First, let's make a straight line across the top of the hill to be the starting place.\"",
            "Tilly lined up pebbles in a straight line across the top. Then Starline helped her put pebbles in one more straight line, from the middle of the top line, all the way down to the pond.",
            "\"Look!\" said Tilly. \"Our track looks like the letter T!\"",
            "\"T is for Track,\" said Starline. Tilly set an acorn at the top, gave it a gentle nudge, and it rolled down, down, down the tidy track and plopped right into the pond. Splash!",
            "All the turtle friends cheered. They rolled acorns until the moon came up.",
            "Can you build a straight T? Go across the top, then go straight down the middle.",
        ),
    ),
    Story(
        title = "The Moonbeam Mail Express",
        art = "🌙✉️🎂",
        letter = "E", word = "Envelope",
        color = Color(0xFFEFE4FF),
        paragraphs = listOf(
            "Squirrel Sunny was having a birthday party, and she had made beautiful invitations, each tucked inside a pink envelope.",
            "\"Oh no,\" she said, looking at the sky. \"The sun will set soon, and my friends live all over the woods!\"",
            "Starline the Unicorn swished her tail. \"Hop on, envelopes! The Moonbeam Mail Express is ready.\"",
            "Starline spread a long silver ribbon path through the sky. First she flew straight down from the treetops to the mossy ground.",
            "Then she zipped straight across the top to Robin's nest. She zoomed straight across the middle to Mouse's tiny door. And she glided straight across the bottom to Hedgehog's cozy log.",
            "When Starline looked back, her silver ribbon path had made the letter E!",
            "\"E is for Envelope!\" laughed Starline. Every friend got an invitation before sunset.",
            "That evening everyone came to the party, and Squirrel Sunny had the happiest birthday under the moonbeams.",
            "Now you can deliver the mail too. Draw a straight E, one line at a time.",
        ),
    ),
    Story(
        title = "Fizzle Fox's Rainbow Kite",
        art = "🦊🪁🌬️",
        letter = "F", word = "Fly",
        color = Color(0xFFFFE6D6),
        paragraphs = listOf(
            "Fizzle Fox had a brand-new rainbow kite with a long, wavy tail.",
            "He ran across the hill and tossed it up high. But he jiggled the string so much that the kite went zig, zag, and flop, right into a bush.",
            "\"My kite won't fly,\" said Fizzle, his ears drooping.",
            "Starline the Unicorn trotted up. \"Kites like a steady, straight string, Fizzle. Let me show you.\"",
            "Starline held her head still and stood up tall and straight, like a line going down. \"Hold the string still, like this.\"",
            "Then she showed Fizzle how to let the breeze carry the kite straight out across the top, and a little straight line across the middle, too. \"See? Down, across the top, and across the middle. That makes the letter F!\"",
            "\"F is for Fly!\" shouted Fizzle. He held the string steady and straight, and the rainbow kite soared up, up, up, smooth and high above the hill.",
            "Fizzle and Starline watched it dance in the gentle breeze until the clouds turned pink.",
            "Your turn! Draw a straight F and help the kite fly.",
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
fun StoryBookScreen(reader: StoryReader, onPractice: (letter: String) -> Unit, modifier: Modifier = Modifier) {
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
        StoryReaderView(story, reader, onBack = { reader.stop(); open = null }, onPractice = { reader.stop(); onPractice(story.letter) }, modifier)
    }
}

@Composable
private fun StoryReaderView(story: Story, reader: StoryReader, onBack: () -> Unit, onPractice: () -> Unit, modifier: Modifier) {
    val list = rememberLazyListState()
    val reading = reader.readingIndex
    // Keep the paragraph being read on screen (+2 skips the art and the title rows).
    LaunchedEffect(reading) { if (reading >= 0) list.animateScrollToItem(reading + 2) }
    DisposableEffect(story) { onDispose { reader.stop() } }

    Column(modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            PillButton("◀ Books", onClick = onBack)
            if (reader.ready) {
                PillButton(
                    if (reading >= 0) "⏹ Stop Reading" else "🔊 Read to Me",
                    brush = Brush.linearGradient(listOf(Color(0xFFFFF3C4), Color(0xFFFFD9EC))),
                ) { if (reading >= 0) reader.stop() else reader.read(story.paragraphs) }
            }
            PillButton(
                "✏️ Practice ${story.letter} for ${story.word}",
                brush = Brush.linearGradient(listOf(Color(0xFF9BE7C9), Color(0xFF9FD3FF))),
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
                .padding(horizontal = 32.dp),
            contentPadding = PaddingValues(vertical = 24.dp),
            verticalArrangement = Arrangement.spacedBy(6.dp),
        ) {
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

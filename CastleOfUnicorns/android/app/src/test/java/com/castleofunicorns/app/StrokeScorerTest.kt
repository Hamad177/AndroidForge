package com.castleofunicorns.app

import androidx.compose.ui.geometry.Offset
import org.junit.Assert.assertEquals
import org.junit.Test

/** Same cases as the self-check at the bottom of web/index.html. */
class StrokeScorerTest {
    private val down = Stroke(0f, 0f, 0f, 1f)
    private fun line(n: Int) = List(n) { Offset(0f, it / (n - 1f)) }

    @Test fun straightLineGetsThreeStars() = assertEquals(3, StrokeScorer.score(line(20), down).stars)
    @Test fun backwardsLineStillCounts() = assertEquals(3, StrokeScorer.score(line(20).reversed(), down).stars)
    @Test fun zigZagGetsNudge() =
        assertEquals(0, StrokeScorer.score(line(20).mapIndexed { i, p -> Offset(if (i % 2 == 0) 0.25f else -0.25f, p.y) }, down).stars)
    @Test fun aThirdOfTheLineIsTooShort() = assertEquals(true, StrokeScorer.score(line(20).take(8), down).tooShort)
    @Test fun everyStoryLetterExists() =
        Stories.forEach { s -> assertEquals(s.letter, PracticeCatalog.items[PracticeCatalog.indexOf(s.letter)].id) }
}

// SPDX-License-Identifier: GPL-3.0-or-later
// Muzelyx — always-on AMOLED visual system
package com.simplemusic.app

import android.os.Build
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.ui.platform.LocalContext
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage

private val MuzelyxGreen = Color(0xFF1ED760)
val BG = Color(0xFF000000)
val DIM = Color(0xFF9B9B9B)
val ACCENTS = listOf(MuzelyxGreen, Color(0xFF4C8DFF), Color(0xFFB388FF), Color(0xFFFF9F43), Color(0xFFFF5470))
val ACCENT_NAMES = listOf("Muzelyx Green", "Biru", "Ungu", "Oranye", "Merah muda")

@Composable
fun AppTheme(content: @Composable () -> Unit) {
    val ctx = LocalContext.current
    val primary = if (Prefs.materialYou && Build.VERSION.SDK_INT >= 31) dynamicDarkColorScheme(ctx).primary
    else ACCENTS[Prefs.accent.coerceIn(0, ACCENTS.size - 1)]
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = primary,
            onPrimary = Color.Black,
            background = BG,
            surface = BG,
            onSurface = Color.White,
            surfaceVariant = Color(0xFF090909),
            onSurfaceVariant = DIM,
            secondaryContainer = Color(0xFF111111),
            onSecondaryContainer = Color.White,
            outline = Color(0xFF242424)
        ),
        content = content
    )
}

fun Modifier.glass(shape: Shape, alpha: Float = 0.96f): Modifier = this
    .clip(shape)
    .background(Color(0xFF080808).copy(alpha = alpha))
    .border(1.dp, Color.White.copy(alpha = 0.075f), shape)

fun tintFor(key: String): Color {
    val h = (key.hashCode() and 0x7fffffff) % 360
    return Color.hsv(h.toFloat(), 0.42f, 0.36f)
}

fun fmt(ms: Long): String {
    val s = ms / 1000
    return "%d:%02d".format(s / 60, s % 60)
}

@Composable
fun Cover(url: String?, modifier: Modifier = Modifier, shape: Shape = RoundedCornerShape(12.dp)) {
    AsyncImage(
        model = url,
        contentDescription = null,
        contentScale = ContentScale.Crop,
        modifier = modifier.clip(shape).background(Color(0xFF090909))
    )
}

@Composable
fun SectionHeader(text: String) {
    Text(
        text,
        fontSize = 19.sp,
        fontWeight = FontWeight.Bold,
        color = Color.White,
        modifier = Modifier.padding(start = 18.dp, end = 18.dp, top = 24.dp, bottom = 10.dp)
    )
}

@Composable
fun bottomSpace(vm: MusicViewModel): Dp =
    WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding() + (if (vm.current != null) 176.dp else 100.dp)

@Composable
fun listPadding(vm: MusicViewModel, top: Dp): PaddingValues =
    PaddingValues(top = top, bottom = bottomSpace(vm))

@Composable
fun shimmerBrush(): Brush =
    Brush.linearGradient(listOf(Color(0xFF080808), Color(0xFF171717), Color(0xFF080808)))

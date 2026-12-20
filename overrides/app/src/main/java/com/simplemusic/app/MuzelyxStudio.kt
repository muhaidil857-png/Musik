// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Muzelyx contributors
package com.simplemusic.app

import android.content.Context
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val StudioGreen = Color(0xFF1ED760)
private val StudioPanel = Color(0xFF080808)

@Composable
fun MuzelyxStudioScreen(vm: MusicViewModel) {
    var page by remember { mutableStateOf("home") }
    Column(Modifier.fillMaxSize().background(Color.Black)) {
        Column(Modifier.padding(start = 20.dp, top = 54.dp, end = 20.dp, bottom = 18.dp)) {
            Text("MUZELYX STUDIO 5.0", color = StudioGreen, fontSize = 11.sp, fontWeight = FontWeight.Bold)
            Text("Music workspace", color = Color.White, fontSize = 27.sp, fontWeight = FontWeight.ExtraBold)
        }
        when (page) {
            "chord" -> ChordStudio { page = "home" }
            "playlist" -> PlaylistStudio { page = "home" }
            "notes" -> NotesStudio { page = "home" }
            "lyrics-cache" -> LyricsCacheStudio { page = "home" }
            "stats" -> ListeningStatsStudio(vm) { page = "home" }
            else -> Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Column(Modifier.fillMaxWidth().background(Color(0xFF050505), RoundedCornerShape(16.dp)).padding(18.dp)) {
                    Text("YOUR MUSIC WORKSPACE", color = StudioGreen, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                    Spacer(Modifier.height(8.dp))
                    Text("Alat bantu musik dalam satu tempat.", color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    Text("Bekerja secara lokal tanpa akun tambahan.", color = Color(0xFFD0D0D0), fontSize = 12.sp)
                }
                StudioCard("Chord Studio", "Transpose progresi chord gitar", "♬") { page = "chord" }
                StudioCard("Playlist Studio", "Editor daftar putar M3U", "≡") { page = "playlist" }
                StudioCard("Lyrics Notebook", "Simpan catatan musik di perangkat", "♫") { page = "notes" }
                StudioCard("Lyrics Cache", "Kelola lirik offline yang tersimpan", "▤") { page = "lyrics-cache" }
                StudioCard("Listening Stats", "Lihat lagu teratas dan jumlah pemutaran lokal", "◷") { page = "stats" }
                Text("Studio menyimpan alat musik dan cache secara lokal di perangkat.", color = Color.Gray, fontSize = 12.sp)
            }
        }
    }
}

@Composable private fun StudioCard(title: String, sub: String, icon: String, click: () -> Unit) {
    Row(Modifier.fillMaxWidth().background(StudioPanel, RoundedCornerShape(14.dp)).clickable { click() }.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(icon, color = StudioGreen, fontSize = 24.sp)
        Column(Modifier.weight(1f).padding(start = 14.dp)) {
            Text(title, color = Color.White, fontWeight = FontWeight.Bold)
            Text(sub, color = Color.LightGray, fontSize = 12.sp)
        }
        Text("›", color = StudioGreen, fontSize = 24.sp)
    }
}

@Composable private fun StudioBack(title: String, back: () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(bottom = 14.dp), verticalAlignment = Alignment.CenterVertically) {
        Text("‹", color = StudioGreen, fontSize = 30.sp, modifier = Modifier.clickable { back() }.padding(end = 12.dp))
        Text(title, color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable private fun StudioEditor(value: String, change: (String) -> Unit, hint: String, lines: Int = 4) {
    Column(Modifier.fillMaxWidth().background(StudioPanel, RoundedCornerShape(12.dp)).padding(12.dp)) {
        if (value.isEmpty()) Text(hint, color = Color.Gray, fontSize = 13.sp)
        BasicTextField(value, change, modifier = Modifier.fillMaxWidth().heightIn(min = (lines * 22).dp),
            textStyle = androidx.compose.ui.text.TextStyle(color = Color.White, fontSize = 14.sp), minLines = lines)
    }
}

@Composable private fun ChordStudio(back: () -> Unit) {
    val chromatic = listOf("C","C#","D","D#","E","F","F#","G","G#","A","A#","B")
    var input by remember { mutableStateOf("C G Am F") }
    var shift by remember { mutableIntStateOf(0) }
    val result = input.split(Regex("\\s+")).filter { it.isNotBlank() }.joinToString(" ") { chord ->
        val m = Regex("^([A-G])(#|b)?(.*)$").matchEntire(chord)
        if (m == null) chord else {
            val raw = m.groupValues[1] + m.groupValues[2]
            val root = mapOf("Db" to "C#", "Eb" to "D#", "Gb" to "F#", "Ab" to "G#", "Bb" to "A#")[raw] ?: raw
            val i = chromatic.indexOf(root)
            if (i < 0) chord else chromatic[Math.floorMod(i + shift, 12)] + m.groupValues[3]
        }
    }
    Column(Modifier.fillMaxWidth().padding(horizontal = 18.dp)) {
        StudioBack("Chord Studio", back)
        Text("Progresi chord", color = Color.White, fontWeight = FontWeight.SemiBold)
        StudioEditor(input, { input = it }, "C G Am F")
        Spacer(Modifier.height(12.dp))
        Text("Transpose: $shift semitone", color = StudioGreen, fontWeight = FontWeight.Bold)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(onClick = { shift = (shift - 1).coerceAtLeast(-11) }) { Text("−", color = Color.White) }
            OutlinedButton(onClick = { shift = (shift + 1).coerceAtMost(11) }) { Text("+", color = Color.White) }
            TextButton(onClick = { shift = 0 }) { Text("Reset") }
        }
        Text("Hasil", color = Color.Gray)
        Text(result, color = StudioGreen, fontSize = 25.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable private fun PlaylistStudio(back: () -> Unit) {
    val context = LocalContext.current
    var content by remember { mutableStateOf("#EXTM3U\n") }
    val entries = remember(content) {
        content.lineSequence().map { it.trim() }.filter { it.isNotBlank() && !it.startsWith("#") }.toList()
    }
    val validEntries = remember(entries) {
        entries.filter { it.startsWith("https://") || it.startsWith("http://") || it.startsWith("content://") || it.startsWith("file://") }
    }
    val importFile = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) runCatching {
            context.contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                ?: error("File tidak dapat dibaca")
        }.onSuccess { loaded ->
            content = if (loaded.trimStart().startsWith("#EXTM3U")) loaded else "#EXTM3U\n" + loaded
            Toast.makeText(context, "Playlist dimuat ke editor", Toast.LENGTH_SHORT).show()
        }.onFailure { error ->
            Toast.makeText(context, "Gagal membaca file: " + error.message, Toast.LENGTH_LONG).show()
        }
    }
    val exportFile = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("audio/x-mpegurl")) { uri: Uri? ->
        if (uri != null) runCatching {
            context.contentResolver.openOutputStream(uri)?.bufferedWriter()?.use { it.write(content) }
                ?: error("File tujuan tidak dapat ditulis")
        }.onSuccess {
            Toast.makeText(context, "Playlist berhasil diekspor", Toast.LENGTH_SHORT).show()
        }.onFailure { error ->
            Toast.makeText(context, "Gagal mengekspor: " + error.message, Toast.LENGTH_LONG).show()
        }
    }
    Column(Modifier.fillMaxWidth().padding(horizontal = 18.dp)) {
        StudioBack("Playlist Studio", back)
        Text("Editor M3U", color = Color.White, fontWeight = FontWeight.SemiBold)
        Text("Buka file M3U, edit daftar, lalu ekspor kembali. Baris #EXTINF menyimpan metadata judul.", color = Color.Gray, fontSize = 12.sp)
        Spacer(Modifier.height(10.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(onClick = { importFile.launch(arrayOf("audio/x-mpegurl", "application/vnd.apple.mpegurl", "text/plain", "*/*")) }) { Text("Impor file") }
            Button(onClick = { exportFile.launch("Muzelyx-Playlist.m3u") }, colors = ButtonDefaults.buttonColors(containerColor = StudioGreen)) {
                Text("Ekspor M3U", color = Color.Black, fontWeight = FontWeight.Bold)
            }
        }
        Spacer(Modifier.height(8.dp))
        StudioEditor(content, { content = it }, "#EXTM3U", 12)
        Spacer(Modifier.height(10.dp))
        Text(entries.size.toString() + " entri • " + validEntries.size.toString() + " URL dikenali", color = StudioGreen, fontWeight = FontWeight.Bold)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            TextButton(onClick = { content = "#EXTM3U\n" }) { Text("Kosongkan", color = Color.White) }
            TextButton(onClick = {
                content = content.lineSequence().map { it.trim() }
                    .filter { it.startsWith("#") || it.startsWith("https://") || it.startsWith("http://") || it.startsWith("content://") || it.startsWith("file://") }
                    .joinToString("\n")
            }) { Text("Bersihkan entri", color = StudioGreen) }
        }
        Text("Catatan: impor di sini memuat file ke editor. Menambahkan entri langsung ke antrean/pustaka pemutar memerlukan integrasi playlist tersendiri.", color = Color.Gray, fontSize = 11.sp)
    }
}

@Composable private fun NotesStudio(back: () -> Unit) {
    val context = LocalContext.current
    val store = remember { context.getSharedPreferences("muzelyx_studio_notes", Context.MODE_PRIVATE) }
    var note by remember { mutableStateOf(store.getString("note", "") ?: "") }
    var saved by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxWidth().padding(horizontal = 18.dp)) {
        StudioBack("Lyrics Notebook", back)
        Text("Catatan pribadi tersimpan di perangkat", color = Color.Gray, fontSize = 12.sp)
        Spacer(Modifier.height(10.dp))
        StudioEditor(note, { note = it; saved = false }, "Tulis ide atau catatan musik...", 14)
        Spacer(Modifier.height(12.dp))
        Button(onClick = { store.edit().putString("note", note).apply(); saved = true },
            colors = ButtonDefaults.buttonColors(containerColor = StudioGreen)) {
            Text("Simpan catatan", color = Color.Black, fontWeight = FontWeight.Bold)
        }
        if (saved) Text("Tersimpan secara lokal.", color = StudioGreen, fontSize = 12.sp)
    }
}


@Composable private fun LyricsCacheStudio(back: () -> Unit) {
    var count by remember { mutableIntStateOf(LyricsRepo.cachedCount()) }
    var bytes by remember { mutableStateOf(LyricsRepo.cachedSizeBytes()) }
    var confirmClear by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxWidth().padding(horizontal = 18.dp)) {
        StudioBack("Lyrics Cache", back)
        Text("Lirik yang pernah berhasil dimuat disimpan di perangkat agar dapat dibuka kembali tanpa internet.", color = Color.LightGray, fontSize = 13.sp)
        Spacer(Modifier.height(18.dp))
        Column(Modifier.fillMaxWidth().background(StudioPanel, RoundedCornerShape(14.dp)).padding(16.dp)) {
            Text("TERSIMPAN DI PERANGKAT", color = StudioGreen, fontSize = 10.sp, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(8.dp))
            Text("$count lirik", color = Color.White, fontSize = 24.sp, fontWeight = FontWeight.Bold)
            Text(if (bytes < 1024L) "$bytes byte" else String.format(java.util.Locale.US, "%.1f KB", bytes / 1024.0), color = Color.Gray, fontSize = 13.sp)
            Spacer(Modifier.height(8.dp))
            Text("Masa simpan maksimal 180 hari. Cache dibatasi hingga 500 entri.", color = Color.Gray, fontSize = 11.sp)
        }
        Spacer(Modifier.height(16.dp))
        Button(
            onClick = { confirmClear = true },
            enabled = count > 0,
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2A1111), contentColor = Color.White)
        ) { Text("Hapus semua cache lirik") }
        if (confirmClear) {
            AlertDialog(
                onDismissRequest = { confirmClear = false },
                title = { Text("Hapus cache lirik?") },
                text = { Text("Semua lirik offline yang tersimpan akan dihapus. Lirik dapat dimuat kembali saat internet tersedia.") },
                confirmButton = {
                    TextButton(onClick = {
                        LyricsRepo.clearCache()
                        count = 0
                        bytes = 0L
                        confirmClear = false
                    }) { Text("Hapus", color = Color(0xFFFF7777)) }
                },
                dismissButton = { TextButton(onClick = { confirmClear = false }) { Text("Batal") } },
                containerColor = Color(0xFF101010),
                titleContentColor = Color.White,
                textContentColor = Color.LightGray
            )
        }
    }
}


@Composable private fun ListeningStatsStudio(vm: MusicViewModel, back: () -> Unit) {
    val ranked = vm.topPlayCounts.take(20)
    val recent = vm.history.take(8)
    Column(
        Modifier.fillMaxWidth().padding(horizontal = 18.dp)
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        StudioBack("Listening Stats", back)
        Text(
            "Statistik dihitung di perangkat ini. Satu hitungan bertambah setiap kali lagu mulai diputar; ini bukan pengukuran durasi mendengarkan.",
            color = Color.LightGray, fontSize = 12.sp
        )
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            StatsMetric("PLAY STARTS", vm.totalPlayCount.toString(), Modifier.weight(1f))
            StatsMetric("TRACKS TRACKED", vm.trackedTrackCount.toString(), Modifier.weight(1f))
        }
        Column(
            Modifier.fillMaxWidth().background(StudioPanel, RoundedCornerShape(14.dp)).padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text("TOP TRACKS", color = StudioGreen, fontSize = 10.sp, fontWeight = FontWeight.Bold)
            if (ranked.isEmpty()) {
                Text("Belum ada statistik. Putar beberapa lagu untuk mulai mengumpulkan data.", color = Color.Gray, fontSize = 13.sp)
            } else {
                ranked.forEachIndexed { index, entry ->
                    val (song, plays) = entry
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(String.format(java.util.Locale.US, "%02d", index + 1), color = StudioGreen, fontSize = 12.sp, modifier = Modifier.width(28.dp))
                        Column(Modifier.weight(1f)) {
                            Text(song.title, color = Color.White, fontSize = 13.sp, maxLines = 1)
                            Text(song.artist, color = Color.Gray, fontSize = 11.sp, maxLines = 1)
                        }
                        Text("$plays plays", color = Color.LightGray, fontSize = 11.sp)
                    }
                }
            }
            Text("Peringkat menyimpan hingga 100 lagu teratas.", color = Color.Gray, fontSize = 10.sp)
        }
        Column(
            Modifier.fillMaxWidth().background(StudioPanel, RoundedCornerShape(14.dp)).padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text("RECENTLY PLAYED", color = StudioGreen, fontSize = 10.sp, fontWeight = FontWeight.Bold)
            if (recent.isEmpty()) {
                Text("Riwayat pemutaran masih kosong.", color = Color.Gray, fontSize = 13.sp)
            } else {
                recent.forEachIndexed { index, song ->
                    Column {
                        Text(song.title, color = Color.White, fontSize = 13.sp, maxLines = 1)
                        Text(song.artist, color = Color.Gray, fontSize = 11.sp, maxLines = 1)
                    }
                    if (index != recent.lastIndex) Divider(color = Color(0xFF242424))
                }
            }
        }
        Text("Privasi: statistik disimpan secara lokal dan tidak dikirim ke server.", color = Color.Gray, fontSize = 11.sp)
    }
}

@Composable private fun StatsMetric(label: String, value: String, modifier: Modifier = Modifier) {
    Column(
        modifier.background(StudioPanel, RoundedCornerShape(14.dp)).padding(14.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp)
    ) {
        Text(label, color = Color.Gray, fontSize = 9.sp, fontWeight = FontWeight.Bold)
        Text(value, color = Color.White, fontSize = 22.sp, fontWeight = FontWeight.Bold)
    }
}

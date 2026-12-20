// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Muzelyx contributors
package com.simplemusic.app

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun LyricsEditorStudio(vm: MusicViewModel, back: () -> Unit) {
    val context = LocalContext.current
    val song = vm.current
    var text by remember(song?.id) { mutableStateOf("") }
    var dirty by remember(song?.id) { mutableStateOf(false) }
    var translationText by remember(song?.id) { mutableStateOf("") }
    var romanizationText by remember(song?.id) { mutableStateOf("") }
    var companionsDirty by remember(song?.id) { mutableStateOf(false) }
    var status by remember(song?.id) { mutableStateOf("") }

    LaunchedEffect(song?.id) {
        if (song != null) vm.loadLyrics()
    }
    LaunchedEffect(vm.lyrics, song?.id) {
        val loaded = vm.lyrics
        if (loaded != null) {
            if (!dirty) text = LyricsRepo.toLrc(loaded)
            if (!companionsDirty) {
                translationText = loaded.translations.joinToString("\n")
                romanizationText = loaded.romanizations.joinToString("\n")
            }
        }
    }

    val openLrc = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) runCatching {
            context.contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                ?: error("File tidak dapat dibaca")
        }.onSuccess {
            text = it
            dirty = true
            status = "File LRC dimuat. Periksa timestamp sebelum menyimpan."
        }.onFailure {
            status = "Gagal membuka file: " + (it.message ?: "kesalahan tidak diketahui")
        }
    }
    val saveLrc = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/plain")) { uri: Uri? ->
        if (uri != null) runCatching {
            context.contentResolver.openOutputStream(uri)?.bufferedWriter()?.use { it.write(text) }
                ?: error("File tujuan tidak dapat ditulis")
        }.onSuccess {
            status = "File LRC berhasil diekspor."
        }.onFailure {
            status = "Gagal mengekspor: " + (it.message ?: "kesalahan tidak diketahui")
        }
    }

    val openTranslation = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) runCatching {
            context.contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                ?: error("File tidak dapat dibaca")
        }.onSuccess {
            translationText = it.trimEnd('\n', '\r')
            companionsDirty = true
            status = "Terjemahan dimuat. Baris kosong tetap dipertahankan."
        }.onFailure {
            status = "Gagal membuka terjemahan: " + (it.message ?: "kesalahan tidak diketahui")
        }
    }
    val saveTranslation = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/plain")) { uri: Uri? ->
        if (uri != null) runCatching {
            context.contentResolver.openOutputStream(uri)?.bufferedWriter()?.use { it.write(translationText) }
                ?: error("File tujuan tidak dapat ditulis")
        }.onSuccess {
            status = "Terjemahan berhasil diekspor."
        }.onFailure {
            status = "Gagal mengekspor terjemahan: " + (it.message ?: "kesalahan tidak diketahui")
        }
    }
    val openRomanization = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) runCatching {
            context.contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                ?: error("File tidak dapat dibaca")
        }.onSuccess {
            romanizationText = it.trimEnd('\n', '\r')
            companionsDirty = true
            status = "Romanisasi dimuat. Baris kosong tetap dipertahankan."
        }.onFailure {
            status = "Gagal membuka romanisasi: " + (it.message ?: "kesalahan tidak diketahui")
        }
    }
    val saveRomanization = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/plain")) { uri: Uri? ->
        if (uri != null) runCatching {
            context.contentResolver.openOutputStream(uri)?.bufferedWriter()?.use { it.write(romanizationText) }
                ?: error("File tujuan tidak dapat ditulis")
        }.onSuccess {
            status = "Romanisasi berhasil diekspor."
        }.onFailure {
            status = "Gagal mengekspor romanisasi: " + (it.message ?: "kesalahan tidak diketahui")
        }
    }

    Column(
        Modifier.fillMaxWidth().padding(horizontal = 18.dp).verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        LyricsEditorBack("LRC Editor", back)
        Text("Editor lirik tersinkron", color = Color.White, fontWeight = FontWeight.SemiBold)
        if (song == null) {
            Text("Putar lagu terlebih dahulu untuk mengedit atau menyimpan lirik.", color = Color.Gray, fontSize = 13.sp)
        } else {
            Column(
                Modifier.fillMaxWidth().background(Color(0xFF080808), RoundedCornerShape(14.dp)).padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Text(song.title, color = Color.White, fontWeight = FontWeight.Bold, maxLines = 2)
                Text(song.artist, color = Color.Gray, fontSize = 12.sp)
                Text("Lirik yang disimpan akan menjadi sumber utama untuk lagu ini dan tersedia offline.", color = Color.Gray, fontSize = 11.sp)
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { openLrc.launch(arrayOf("text/plain", "application/octet-stream", "*/*")) }) {
                    Text("Impor .lrc")
                }
                OutlinedButton(onClick = { saveLrc.launch(song.title + ".lrc") }) {
                    Text("Ekspor .lrc")
                }
            }
            OutlinedTextField(
                value = text,
                onValueChange = { text = it; dirty = true },
                modifier = Modifier.fillMaxWidth().height(300.dp),
                label = { Text("Isi file LRC") },
                placeholder = { Text("[00:12.30]Contoh baris lirik") },
                minLines = 12,
                colors = OutlinedTextFieldDefaults.colors(
                    focusedTextColor = Color.White,
                    unfocusedTextColor = Color.White,
                    focusedBorderColor = Color(0xFF1ED760),
                    unfocusedBorderColor = Color.DarkGray,
                    focusedLabelColor = Color(0xFF1ED760),
                    unfocusedLabelColor = Color.Gray,
                    cursorColor = Color(0xFF1ED760)
                )
            )
            Text("Terjemahan dan romanisasi", color = Color.White, fontWeight = FontWeight.SemiBold)
            Text(
                "Isi satu baris untuk setiap baris lirik asli. Biarkan baris kosong jika tidak ada padanannya. Muzelyx tidak menerjemahkan atau meromanisasi secara otomatis.",
                color = Color.Gray, fontSize = 11.sp
            )
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { openTranslation.launch(arrayOf("text/plain", "*/*")) }) {
                    Text("Impor terjemahan")
                }
                OutlinedButton(onClick = { saveTranslation.launch(song.title + ".translation.txt") }) {
                    Text("Ekspor terjemahan")
                }
            }
            OutlinedTextField(
                value = translationText,
                onValueChange = { translationText = it; companionsDirty = true },
                modifier = Modifier.fillMaxWidth().height(180.dp),
                label = { Text("Terjemahan per baris") },
                placeholder = { Text("Satu baris terjemahan untuk setiap baris lirik") },
                minLines = 6,
                colors = OutlinedTextFieldDefaults.colors(
                    focusedTextColor = Color.White, unfocusedTextColor = Color.White,
                    focusedBorderColor = Color(0xFF1ED760), unfocusedBorderColor = Color.DarkGray,
                    focusedLabelColor = Color(0xFF1ED760), unfocusedLabelColor = Color.Gray,
                    cursorColor = Color(0xFF1ED760)
                )
            )
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { openRomanization.launch(arrayOf("text/plain", "*/*")) }) {
                    Text("Impor romanisasi")
                }
                OutlinedButton(onClick = { saveRomanization.launch(song.title + ".romanization.txt") }) {
                    Text("Ekspor romanisasi")
                }
            }
            OutlinedTextField(
                value = romanizationText,
                onValueChange = { romanizationText = it; companionsDirty = true },
                modifier = Modifier.fillMaxWidth().height(180.dp),
                label = { Text("Romanisasi per baris") },
                placeholder = { Text("Contoh: romaji, pinyin, atau transliterasi lain") },
                minLines = 6,
                colors = OutlinedTextFieldDefaults.colors(
                    focusedTextColor = Color.White, unfocusedTextColor = Color.White,
                    focusedBorderColor = Color(0xFF1ED760), unfocusedBorderColor = Color.DarkGray,
                    focusedLabelColor = Color(0xFF1ED760), unfocusedLabelColor = Color.Gray,
                    cursorColor = Color(0xFF1ED760)
                )
            )
            Button(
                onClick = {
                    val duration = if (vm.durationMs > 0L) vm.durationMs / 1000L else song.duration
                    val saved = LyricsRepo.saveCompanions(
                        song.title, song.artist, duration,
                        translationText.lines(), romanizationText.lines()
                    )
                    if (saved) {
                        companionsDirty = false
                        vm.reloadLyrics()
                        status = "Terjemahan dan romanisasi disimpan offline."
                    } else {
                        status = "Simpan lirik asli terlebih dahulu, lalu isi setidaknya satu terjemahan atau romanisasi."
                    }
                },
                enabled = vm.lyrics != null && (translationText.isNotBlank() || romanizationText.isNotBlank()),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF1ED760))
            ) {
                Text("Simpan terjemahan & romanisasi", color = Color.Black, fontWeight = FontWeight.Bold)
            }
            Text("Format timestamp: [menit:detik.senti]. Baris tanpa timestamp tidak akan tersinkron.", color = Color.Gray, fontSize = 11.sp)
            Button(
                onClick = {
                    val duration = if (vm.durationMs > 0L) vm.durationMs / 1000L else song.duration
                    val saved = LyricsRepo.saveManual(song.title, song.artist, duration, text)
                    if (saved) {
                        dirty = false
                        vm.reloadLyrics()
                        status = "Lirik manual disimpan offline untuk lagu ini."
                    } else {
                        status = "Tidak ada timestamp LRC valid. Gunakan format [00:12.30]teks."
                    }
                },
                enabled = text.isNotBlank(),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF1ED760))
            ) {
                Text("Simpan lirik untuk lagu ini", color = Color.Black, fontWeight = FontWeight.Bold)
            }
            TextButton(onClick = {
                text = vm.lyrics?.let { LyricsRepo.toLrc(it) }.orEmpty()
                dirty = false
                status = "Editor disegarkan dari lirik yang sedang dimuat."
            }) {
                Text("Muat ulang lirik pemutar", color = Color(0xFF1ED760))
            }
        }
        if (status.isNotBlank()) Text(status, color = Color.LightGray, fontSize = 12.sp)
        Spacer(Modifier.height(18.dp))
    }
}

@Composable
private fun LyricsEditorBack(title: String, back: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().padding(bottom = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        TextButton(onClick = back) { Text("‹ Kembali", color = Color(0xFF1ED760)) }
        Text(title, color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
    }
}

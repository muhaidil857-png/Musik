// SPDX-License-Identifier: GPL-3.0-or-later
// Auralis lyrics resolver: LRCLIB first, lyrics.ovh plain-text fallback.

package com.simplemusic.app

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.TimeUnit

data class LyricLine(val timeMs: Long, val text: String)
data class Lyrics(
    val lines: List<LyricLine>,
    val synced: Boolean,
    val source: String = "LRCLIB"
)

object LyricsRepo {
    private val http = OkHttpClient.Builder()
        .connectTimeout(8, TimeUnit.SECONDS)
        .readTimeout(12, TimeUnit.SECONDS)
        .callTimeout(18, TimeUnit.SECONDS)
        .build()

    private val lrcTag = Regex("\\[(\\d{1,2}):(\\d{2})(?:[.:](\\d{1,3}))?]")
    private val noise = Regex(
        "\\s*[\\(\\[][^\\)\\]]*(official|video|lyric|audio|mv|hd|4k|remaster|visualizer|live)[^\\)\\]]*[\\)\\]]",
        RegexOption.IGNORE_CASE
    )
    private val cache = ConcurrentHashMap<String, Lyrics>()

    private fun cleanTitle(value: String): String = value
        .replace(noise, "")
        .replace(Regex("\\s*\\((feat\\.?|ft\\.?).*?\\)", RegexOption.IGNORE_CASE), "")
        .trim()

    private fun cleanArtist(value: String): String = value
        .replace(Regex("\\s*-\\s*Topic$", RegexOption.IGNORE_CASE), "")
        .trim()

    private fun request(url: String): String? {
        val req = Request.Builder()
            .url(url)
            .header("User-Agent", "Auralis/1.0 (Android personal music player)")
            .header("Accept", "application/json")
            .build()
        return http.newCall(req).execute().use { response ->
            if (response.isSuccessful) response.body?.string() else null
        }
    }

    suspend fun fetch(title: String, artist: String, durationSec: Long): Lyrics? {
        val t = cleanTitle(title)
        val a = cleanArtist(artist)
        if (t.isBlank()) return null

        val key = "${t.lowercase()}|${a.lowercase()}|${durationSec}"
        cache[key]?.let { return it }

        val result = fetchRemote(t, a, durationSec)
        if (result != null) {
            if (cache.size > 120) cache.clear()
            cache[key] = result
        }
        return result
    }

    private suspend fun fetchRemote(title: String, artist: String, durationSec: Long): Lyrics? =
        withContext(Dispatchers.IO) {
            // 1) Exact LRCLIB match. Duration improves accuracy when it is known.
            try {
                val builder = "https://lrclib.net/api/get".toHttpUrl().newBuilder()
                    .addQueryParameter("track_name", title)
                    .addQueryParameter("artist_name", artist)
                if (durationSec > 0) builder.addQueryParameter("duration", durationSec.toString())
                val body = request(builder.build().toString())
                if (!body.isNullOrBlank()) {
                    parseRecord(JSONObject(body), "LRCLIB")?.let { return@withContext it }
                }
            } catch (_: Exception) { }

            // 2) LRCLIB search with title + artist, then title-only for poorly tagged releases.
            val queries = listOf(
                Pair(title, artist),
                Pair(title, ""),
                Pair("$title $artist".trim(), "")
            ).distinct()
            var bestSynced: Lyrics? = null
            var bestPlain: Lyrics? = null
            for ((track, performer) in queries) {
                try {
                    val builder = "https://lrclib.net/api/search".toHttpUrl().newBuilder()
                        .addQueryParameter("track_name", track)
                    if (performer.isNotBlank()) builder.addQueryParameter("artist_name", performer)
                    val body = request(builder.build().toString()) ?: continue
                    val array = JSONArray(body)
                    for (i in 0 until array.length()) {
                        val record = array.optJSONObject(i) ?: continue
                        if (!matches(record, title, artist, durationSec)) continue
                        val lyrics = parseRecord(record, "LRCLIB") ?: continue
                        if (lyrics.synced) {
                            bestSynced = lyrics
                            break
                        }
                        if (bestPlain == null) bestPlain = lyrics
                    }
                    if (bestSynced != null) break
                } catch (_: Exception) { }
            }
            if (bestSynced != null) return@withContext bestSynced
            if (bestPlain != null) return@withContext bestPlain

            // 3) Secondary plain-text provider. It cannot provide line timestamps.
            // Keep this last so synchronized LRCLIB results always win.
            if (artist.isNotBlank()) {
                try {
                    val url = "https://api.lyrics.ovh/v1/".toHttpUrl().newBuilder()
                        .addPathSegment(artist)
                        .addPathSegment(title)
                        .build()
                    val body = request(url.toString())
                    if (!body.isNullOrBlank()) {
                        val text = JSONObject(body).optString("lyrics")
                        val lines = text.lines().map { it.trim() }
                            .filter { it.isNotEmpty() }
                            .map { LyricLine(-1L, it) }
                        if (lines.isNotEmpty()) return@withContext Lyrics(lines, false, "Lyrics.ovh")
                    }
                } catch (_: Exception) { }
            }
            null
        }

    private fun matches(
        record: JSONObject,
        title: String,
        artist: String,
        durationSec: Long
    ): Boolean {
        val wantedTitle = normalize(title)
        val foundTitle = normalize(record.optString("trackName"))
        if (wantedTitle.isNotBlank() && foundTitle.isNotBlank() &&
            wantedTitle != foundTitle &&
            !wantedTitle.contains(foundTitle) &&
            !foundTitle.contains(wantedTitle)
        ) return false

        val wantedArtist = normalize(artist)
        val foundArtist = normalize(record.optString("artistName"))
        if (wantedArtist.isNotBlank() && foundArtist.isNotBlank() &&
            !wantedArtist.contains(foundArtist) &&
            !foundArtist.contains(wantedArtist)
        ) return false

        val foundDuration = record.optLong("duration", 0L)
        return durationSec <= 0 || foundDuration <= 0 ||
            kotlin.math.abs(durationSec - foundDuration) <= 8L
    }

    private fun normalize(value: String): String = value
        .lowercase()
        .replace(Regex("[^\\p{L}\\p{N}]+"), " ")
        .trim()
        .replace(Regex("\\s+"), " ")

    private fun parseRecord(record: JSONObject, source: String): Lyrics? {
        val synced = record.optString("syncedLyrics")
        if (synced.isNotBlank() && synced != "null") {
            parseLrc(synced, source)?.let { return it }
        }
        val plain = record.optString("plainLyrics")
        if (plain.isNotBlank() && plain != "null") {
            val lines = plain.lines().map { it.trim() }
                .filter { it.isNotEmpty() }
                .map { LyricLine(-1L, it) }
            if (lines.isNotEmpty()) return Lyrics(lines, false, source)
        }
        return null
    }

    private fun parseLrc(text: String, source: String): Lyrics? {
        val output = ArrayList<LyricLine>()
        for (raw in text.lines()) {
            val tags = lrcTag.findAll(raw).toList()
            if (tags.isEmpty()) continue
            val line = raw.substring(tags.last().range.last + 1).trim()
            if (line.isBlank()) continue
            for (tag in tags) {
                val minutes = tag.groupValues[1].toLong()
                val seconds = tag.groupValues[2].toLong()
                val fraction = tag.groupValues[3]
                val millis = if (fraction.isEmpty()) 0L
                    else fraction.padEnd(3, '0').take(3).toLong()
                output += LyricLine((minutes * 60 + seconds) * 1000 + millis, line)
            }
        }
        if (output.isEmpty()) return null
        return Lyrics(output.sortedBy { it.timeMs }, true, source)
    }
}

/** Shared lyric state for the player and floating mini-player. */
object LyricsTracker {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private var job: Job? = null
    private var forId: String? = null

    var lyrics by mutableStateOf<Lyrics?>(null)
        private set

    fun ensure(id: String, title: String, artist: String, durationSec: Long) {
        if (forId == id) return
        forId = id
        lyrics = null
        job?.cancel()
        job = scope.launch {
            val result = try {
                LyricsRepo.fetch(title, artist, durationSec)
            } catch (_: Exception) {
                null
            }
            if (forId == id) lyrics = result
        }
    }

    fun lineAt(positionMs: Long): String? {
        val current = lyrics ?: return null
        if (!current.synced) return null
        val index = current.lines.indexOfLast { it.timeMs <= positionMs + 200 }
        if (index < 0) return null
        return current.lines[index].text.ifBlank { "♪" }
    }
}

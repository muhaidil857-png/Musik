// SPDX-License-Identifier: GPL-3.0-or-later
package com.simplemusic.app

import java.util.Calendar
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.LibraryMusic
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val HomePanel = Color(0xFF080808)
private val HomeLine = Color(0xFF1D1D1D)
private val HomeAccent = Color(0xFF1ED760)

@Composable
fun SpotifyHomeScreen(vm: MusicViewModel) {
    val hour = remember { Calendar.getInstance().get(Calendar.HOUR_OF_DAY) }
    val greeting = when {
        hour < 4 -> "Selamat malam"
        hour < 11 -> "Selamat pagi"
        hour < 15 -> "Selamat siang"
        hour < 19 -> "Selamat sore"
        else -> "Selamat malam"
    }
    val topInset = WindowInsets.statusBars.asPaddingValues().calculateTopPadding()

    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(top = topInset + 44.dp, bottom = bottomSpace(vm))
    ) {
        item {
            Row(
                Modifier.fillMaxWidth().padding(start = 20.dp, end = 18.dp, top = 12.dp, bottom = 18.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(Modifier.weight(1f)) {
                    Text("MUZELYX", color = HomeAccent, fontSize = 11.sp, fontWeight = FontWeight.ExtraBold, letterSpacing = 2.sp)
                    Text(greeting, color = DIM, fontSize = 13.sp, modifier = Modifier.padding(top = 8.dp))
                    Text(
                        if (Auth.loggedIn && Auth.accountName.isNotBlank()) Auth.accountName else "Musik untuk harimu",
                        color = Color.White,
                        fontSize = 26.sp,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }
                if (Auth.loggedIn && Auth.accountPhoto != null) {
                    Cover(Auth.accountPhoto, Modifier.size(42.dp), RoundedCornerShape(50))
                }
            }
        }
        item {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 16.dp).height(52.dp)
                    .clickable { vm.tab = 1 }
                    .background(HomePanel, RoundedCornerShape(15.dp))
                    .padding(horizontal = 16.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Icon(Icons.Filled.Search, contentDescription = null, tint = DIM, modifier = Modifier.size(20.dp))
                Text("Cari lagu, artis, atau album", color = DIM, fontSize = 14.sp, modifier = Modifier.padding(start = 12.dp))
            }
        }
        item {
            Text(
                "AKSES CEPAT",
                color = DIM,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.4.sp,
                modifier = Modifier.padding(start = 19.dp, top = 25.dp, bottom = 10.dp)
            )
            Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp), horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                QuickTile("Favorit", "${vm.favorites.size} lagu", Icons.Filled.Favorite, Modifier.weight(1f)) { vm.openFavorites() }
                QuickTile("Riwayat", "${vm.history.size} lagu", Icons.Filled.History, Modifier.weight(1f)) {
                    if (vm.history.isNotEmpty()) vm.play(vm.history, 0) else vm.message = "Riwayat masih kosong"
                }
            }
            Spacer(Modifier.height(9.dp))
            Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp), horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                QuickTile("Koleksi", "Playlist & unduhan", Icons.Filled.LibraryMusic, Modifier.weight(1f)) { vm.tab = 2 }
                QuickTile("Jelajahi", "Temukan musik", Icons.Filled.Search, Modifier.weight(1f)) { vm.tab = 1 }
            }
        }
        if (vm.history.isNotEmpty()) {
            item { SectionHeader("Lanjutkan mendengarkan") }
            item {
                LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(13.dp)) {
                    items(vm.history.take(12)) { song ->
                        Column(Modifier.width(136.dp).clickable {
                            val index = vm.history.indexOfFirst { it.id == song.id }.coerceAtLeast(0)
                            vm.play(vm.history, index)
                        }) {
                            Cover(song.thumb, Modifier.fillMaxWidth().aspectRatio(1f), RoundedCornerShape(12.dp))
                            Text(song.title, color = Color.White, fontWeight = FontWeight.SemiBold, fontSize = 13.sp,
                                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(top = 8.dp))
                            Text(song.artist, color = DIM, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
        if (vm.favorites.isNotEmpty()) {
            item { SectionHeader("Favorit kamu") }
            item {
                LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(13.dp)) {
                    items(vm.favorites.take(12)) { song ->
                        Column(Modifier.width(136.dp).clickable {
                            val index = vm.favorites.indexOfFirst { it.id == song.id }.coerceAtLeast(0)
                            vm.play(vm.favorites, index)
                        }) {
                            Cover(song.thumb, Modifier.fillMaxWidth().aspectRatio(1f), RoundedCornerShape(12.dp))
                            Text(song.title, color = Color.White, fontSize = 13.sp, fontWeight = FontWeight.SemiBold,
                                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(top = 8.dp))
                            Text(song.artist, color = DIM, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
        items(vm.home) { section ->
            Column {
                SectionHeader(sectionTitle(section.title))
                LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(13.dp)) {
                    items(section.entries) { entry -> HomeCard(vm, section, entry) }
                }
            }
        }
        if (vm.home.isEmpty()) {
            item {
                Box(Modifier.fillMaxWidth().padding(28.dp), contentAlignment = Alignment.Center) {
                    if (vm.homeLoading) HomeSkeleton()
                    else Text("Rekomendasi belum tersedia. Coba lagi nanti.", color = DIM)
                }
            }
        }
        item {
            Text(
                "Dibuat untuk mendengarkan dengan nyaman.",
                color = Color(0xFF555555),
                fontSize = 11.sp,
                modifier = Modifier.fillMaxWidth().padding(top = 28.dp, bottom = 18.dp),
                textAlign = androidx.compose.ui.text.style.TextAlign.Center
            )
        }
    }
}

@Composable
private fun QuickTile(
    title: String,
    subtitle: String,
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    modifier: Modifier = Modifier,
    onClick: () -> Unit
) {
    Card(
        modifier = modifier.height(72.dp).clickable(onClick = onClick),
        shape = RoundedCornerShape(13.dp),
        border = BorderStroke(1.dp, HomeLine),
        colors = CardDefaults.cardColors(containerColor = HomePanel)
    ) {
        Row(Modifier.fillMaxSize().padding(horizontal = 11.dp), verticalAlignment = Alignment.CenterVertically) {
            Icon(icon, contentDescription = null, tint = HomeAccent, modifier = Modifier.size(21.dp))
            Column(Modifier.weight(1f).padding(start = 9.dp)) {
                Text(title, color = Color.White, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
                Text(subtitle, color = DIM, fontSize = 10.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
        }
    }
}

"""Modul tugas proyek SO. Fungsi di file ini di-import oleh process worker."""

import hashlib
import random
import urllib.request


# ================= W1: unduh satu file =================

def unduh(i, port):
    """Unduh file ke-i dan kembalikan hash SHA-256 isinya."""
    url = f"http://127.0.0.1:{port}/file/{i}"

    with urllib.request.urlopen(url, timeout=60) as resp:
        data = resp.read()

    return hashlib.sha256(data).hexdigest()


# ================= W2: olah satu gambar =================

def buat_gambar(i, seed, sisi):
    """Membuat gambar RGB sintetis yang deterministik."""
    rng = random.Random(seed * 100_003 + i)
    cx, cy = rng.randrange(sisi), rng.randrange(sisi)
    skala = 255 / sisi

    gambar = []

    for y in range(sisi):
        baris = []

        for x in range(sisi):
            v = max(
                0,
                255 - int((abs(x - cx) + abs(y - cy)) * skala)
            )

            baris.append((
                (v + rng.randrange(48)) % 256,
                (v // 2 + rng.randrange(48)) % 256,
                (255 - v + rng.randrange(48)) % 256
            ))

        gambar.append(baris)

    return gambar


def grayscale(gambar):
    """Mengubah gambar RGB menjadi grayscale dengan rata-rata tiga kanal."""
    hasil = []

    for baris in gambar:
        baris_hasil = []

        for r, g, b in baris:
            nilai = (r + g + b) // 3
            baris_hasil.append(nilai)

        hasil.append(baris_hasil)

    return hasil


def operasi_tambahan(gray):
    """Blur rata-rata 3x3 dengan penanganan tepi metode clamp."""
    tinggi = len(gray)

    if tinggi == 0:
        return []

    lebar = len(gray[0])

    if lebar == 0:
        return [[] for _ in range(tinggi)]

    hasil = [
        [0 for _ in range(lebar)]
        for _ in range(tinggi)
    ]

    for y in range(tinggi):
        for x in range(lebar):
            total = 0

            for dy in (-1, 0, 1):
                yy = min(max(y + dy, 0), tinggi - 1)

                for dx in (-1, 0, 1):
                    xx = min(max(x + dx, 0), lebar - 1)
                    total += gray[yy][xx]

            hasil[y][x] = total // 9

    return hasil


def threshold(gray, ambang):
    """Mengubah nilai piksel menjadi 0 atau 255 berdasarkan ambang."""
    return [
        [255 if nilai >= ambang else 0 for nilai in baris]
        for baris in gray
    ]


def olah_gambar(i, seed, sisi, ambang):
    """Pipeline W2: grayscale, blur, threshold, lalu hash SHA-256."""
    gambar = buat_gambar(i, seed, sisi)
    gray = grayscale(gambar)
    blur = operasi_tambahan(gray)
    biner = threshold(blur, ambang)

    data = bytes(
        nilai
        for baris in biner
        for nilai in baris
    )

    return hashlib.sha256(data).hexdigest()

# Progress — Shortest Path Blitz: Fastest Solver Wins

Kompetisi: `u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`
Rute: BUNDLE (program/v1, main.py, repo_url + commit_sha + bundle).
Hadiah: $2 total (1st $1,30 / 2nd $0,40 / 3rd $0,30). Deadline 2026-12-12T23:00Z.
Gratis (entryFeeUsd null). Tanpa blind rounds. Field 0 saat dibuka.

## Analisis (dibaca SEBELUM authoring)

Seluruh `kit/RULES.txt` + `competition.yaml` + contoh publik dibaca.
Ringkasan tugas: satu case per run — `N M Q`, lalu M edge berarah `u v w`
(bobot integer non-negatif, boleh 0, self-loop dan parallel edge boleh),
lalu Q query `s t`. Jawab jarak minimum s→t per baris, atau -1.

### KOREKSI PENTING vs brief listing

Brief listing bilang "case arrives on standard input", TAPI RULES.txt
menegaskan (3x, huruf tebal):

> **Entries read a file and write a file. Standard input and output are
> not used.** ... reads one case from `/input/<id>.in` and writes its
> answers to `/output/<id>.out`. ... standard input is closed and
> standard output is not read, so a program that only prints its answers
> writes none.

Jadi `main.py` HARUS file-based: cari satu-satunya file `.in` di `/input`
(didukung env `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` untuk pengetesan
lokal), tulis `/output/<id>.out`. Sebagai pengaman, bila `/input` tidak
ada / tidak berisi `.in`, program jatuh ke stdin→stdout (tidak merugikan
grading, karena di sana `/input` selalu ada).

### Penilaian

- Gate: lolos SEMUA 10 hidden case (f01–f10). Satu gagal = tanpa hadiah.
- Lalu 9 tercepat (qualifying trial = mean wall-clock 2 graded run)
  masuk heat; ranking akhir CPU time trimmed mean, net null-entry control;
  entri belakangan hanya menyalip bila lebih cepat pada 95% confidence.
  KECEPATAN adalah segalanya setelah kebenaran.
- Time cap per case: 1,65 dtk (8 case berat), 1,2 dtk (edge graphs),
  0,6 dtk (tanpa edge) — wall time termasuk start Python.
  Referensi (Python 3.13, heapq Dijkstra per source, early-stop):
  0,28–0,40 dtk di grader pada hidden berat; 0,38 dtk pada practice.
  Grader ~5–8x lebih lambat dari laptop cepat.
- Jawaban integer eksak, bisa > 2^53 (maks ~1,09×10^16); JANGAN float.
  INF harus > 2,5×10^16 (dipakai 10^18).
- Repo total ≤ 1 MiB; source text saja (tanpa compiled/binary/minified/
  generated/WASM/native); deterministik (2 run byte-identik); tanpa network.

### Hidden tests (f01–f10, urutan tak diketahui)

- Edge graphs: 24 handmade + 220 random kecil (2–60 node), 6.949 node,
  12.138 edge, 1.545 query dari 458 source; 715 jawaban -1.
- Tanpa edge (M=0): 1.000 node, 603 query.
- Random sparse: 15.000 node / 30.000 edge, 15.000 query dari 2 source.
- Chain panjang 20.000 node, bobot 10^11–10^12, 10.001 query dari 3 source.
- Fan-out lebar: hub 15.000 edge keluar, 21.003 node / 52.120 edge.
- Query berulang: 50.000 query atas 25 pasangan saja (6 source).
- Banyak ties: bobot 0/1/2, 11.815 edge bobot 0.
- Road grid ~12.000 node, 40.434 edge, reach 157.125.
- Banyak source: 150 graf kecil, 1.054 query dari 291 source.
- Mixed: random + chain + fan-out, 13.003 node / 27.162 edge, 3 source.
- Reach total per test ≤ 160.000 (node+edge yang terjangkau per source).

### Bug yang pernah menggagalkan entri lain (wajib dihindari)

Membaca stdin; menulis jawaban contoh; edge dianggap dua arah / dibalik;
menghitung edge bukan bobot; hanya menyimpan parallel edge pertama/
terakhir; membuang bobot 0; menjawab 0 untuk unreachable; mulai dari
tetangga source sehingga s==t salah; float; INF 10^9 / 2^31-1; fix jarak
saat pertama ditemukan; berhenti di target pertama; jawaban dikunci per
target saja (bukan per pasangan); baca baris pertama sebagai N,Q,M;
jawaban dikelompokkan per source / baris terakhir hilang / menulis Q dulu.

## Checklist constraint (verifikasi sebelum bundle)

- [ ] main.py di root repo, Python 3.13, stdlib only (heapq, os, sys).
- [ ] Baca `/input/<id>.in` (satu-satunya file di /input), tulis
      `/output/<id>.out` dengan nama id yang sama; buat /output bila perlu.
- [ ] Parsing cepat: `read().split()` + `map(int, ...)` sekaligus.
- [ ] Adjacency list berarah; SEMUA parallel edge disimpan.
- [ ] Satu Dijkstra (heapq) per source BERBEDA; query dikelompokkan
      per (source, target) → daftar indeks (cache pasangan berulang).
- [ ] Early-stop: berhenti saat semua target source itu settled.
- [ ] s==t → 0 tanpa Dijkstra bila itu satu-satunya target source itu.
- [ ] Dist array dipakai ulang antar source; node yang tersentuh di-reset
      ke INF sesudahnya (tanpa alokasi O(N) per source).
- [ ] Integer eksak (Python int); INF = 10^18; bobot 0 didukung.
- [ ] Output Q baris sesuai urutan input, `-1` untuk unreachable,
      LF di akhir; deterministik (tanpa dict/set yang urutannya acak —
      dict Python insertion-ordered, deterministik untuk input sama).
- [ ] Repo ≤ 1 MiB; hanya source text; README 3 badge di atas;
      LICENSE SPDX MIT baris pertama; prompt.txt verbatim Rio.
- [ ] Verifikasi lokal: 4 contoh publik cocok byte-per-byte dengan
      reference; fuzz vs referensi naif pada graf acak kecil + edge case;
      determinisme 2 run; benchmark practice + graf besar.

## Desain main.py

1. Temukan file input: env `MAKEFUN_INPUT_DIR` else `/input`; semua
   `*.in` terurut; fallback stdin bila tidak ada.
2. `data = open(path,'rb').read().split()`; `nums = list(map(int, data))`.
3. `adj = [[] for _ in range(N)]`; isi dari triple (u, v, w).
4. Kelompokkan query: `by_src[s][t] = [indeks...]`.
5. Per source: Dijkstra dengan heap; `touched` mencatat node yang
   dist-nya pernah ditulis; setelah selesai, reset `touched` ke INF.
   Target yang ter-settle dicatat saat di-pop dari heap (jarak final);
   berhenti bila semua target source itu sudah settled.
6. Tulis jawaban: `'\n'.join(map(str, ans)) + '\n'` ke `<id>.out`.

## File yang dibuat

- `main.py` — entrypoint (ditulis dalam 2 pesan + 2 revisi sungguhan:
  optimasi loop Dijkstra dengan local binding, lalu ganti dict-lookup
  per pop dengan target-mark array). Stdlib only (os, sys, heapq).
- `README.md` — 3 baris badge make.fun di atas.
- `LICENSE` — format makefun-init, baris pertama
  `SPDX-License-Identifier: MIT`.
- `prompt.txt` — verbatim `Selesaikan 1persatu`.
- `progress.md` — file ini.
- `verify/check.py` — skrip verifikasi lokal (fuzz + benchmark).
- `kit/` + `kit.tar.gz` — kit kompetisi, untracked, tidak disentuh.
- PENTING untuk parent saat repo init: repo HANYA berisi main.py,
  README.md, LICENSE, prompt.txt, progress.md. JANGAN commit `kit/`,
  `kit.tar.gz`, atau `verify/` (total repo file ~16,5 KB, jauh di
  bawah batas 1 MiB).

## Verifikasi lokal (2026-12-09 ~14:40 WIB, Python 3.12.3 lokal)

Skrip: `verify/check.py` — OVERALL: PASS.

(a) Contoh publik, dijalankan persis seperti grader (file `.in` di
    input dir → file `.out`): ex1-brief, ex2-edges, ex3-single,
    p1-practice — keempatnya byte-identik dengan reference kit
    (rc=0). Practice: wall 0,140 dtk / CPU 0,139 dtk; 3x ulangan CPU
    0,118 / 0,117 / 0,126 dtk. Referensi di grader 0,38 dtk wall.
(b) Fuzz vs Dijkstra naif per-query: 300/300 graf acak kecil cocok,
    termasuk N=1, M=0, s==t, self-loop, parallel edge, bobot 0,
    unreachable, bobot 10^9 / 2^31 / 10^12 (jawaban > 2^53).
(c) Determinisme: practice 2 run ke output dir berbeda → byte-identik
    (115.301 byte).
(d) Benchmark (CPU lokal; grader ~5–8x lebih lambat dari laptop cepat,
    cap hidden 1,65 dtk / 1,2 dtk / 0,6 dtk):
    - sparse di batas (N=25.000, M=60.000, Q=50.000, 3 source): 0,265 dtk
      (baseline naif per-query ekstrapolasi ~487 dtk).
    - repeated pairs (50.000 query, 25 pasangan): 0,173 dtk (~134 dtk naif).
    - long chain 20.000 node bobot 10^11–10^12: 0,107 dtk (~44 dtk naif).
    - fan-out (hub 15.000 edge): 0,203 dtk (~249 dtk naif).
    - many ties bobot 0/1/2: 0,114 dtk (~68 dtk naif).
    - many-sources SETIA hidden test (150 komponen terputus 40–200 node,
      291 source): 0,060 dtk. (Varian sintetis yang SALAH — satu graf
      terhubung 18.000 node — butuh 2,57 dtk, tapi itu melanggar batas
      reach ≤160.000 di RULES.txt sehingga tidak mungkin muncul di grading.)
    - no-edges (N=1.000, M=0, Q=603): 0,036 dtk.
(e) Fallback stdin→stdout teruji: contoh brief menghasilkan `15` / `-1`.
(f) Catatan harness: pengukuran CPU pertama sempat salah (process_time
    induk tidak menghitung subprocess) — diperbaiki dengan
    RUSAGE_CHILDREN; angka di atas adalah CPU anak yang sebenarnya.

## Status

Build selesai, verifikasi lokal lolos. Belum di-commit, belum ada repo
GitHub, belum di-bundle, belum di-submit — itu tugas parent.

PERINGATAN UNTUK PARENT (koreksi terhadap brief tugas): brief bilang
program membaca stdin / menulis stdout, TAPI RULES.txt menegaskan
program HARUS membaca `/input/<id>.in` dan menulis `/output/<id>.out`
(stdin ditutup, stdout tidak dibaca — program yang hanya print jawaban
menulis NOTHING dan gagal semua case). main.py sudah mengimplementasikan
file I/O sebagai jalur utama, dengan fallback stdin→stdout hanya bila
/input tidak ada. JANGAN ubah ini menjadi stdin-only.

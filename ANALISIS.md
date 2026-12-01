# ANALISIS — Melody in Frame: Show Your SYMPHONY Prelude Notes (§17)

Ditulis 1 Des 2026 18:44 WIB, sebelum build. Sumber: kit `competition.yaml` + `RULES.txt`
(u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2-kit, dibaca utuh), API make.fun
(submission, quota, rounds, rounds/board), situs symphony-opus.pages.dev, artifact entry kita
+ 2 tetangga board (rank 105, 107 ronde 2).

## 17.1 Brief persis (kutipan kit)

- Task: "Register for SYMPHONY Prelude, get your personal eight-note melody, and submit one
  image of your Your Melody section. A judge model ranks the clearest, most carefully
  presented captures." Entry: "one image of the Your Melody section showing those eight
  notes and the Melody No, which is the entrant's Prelude Pass number. Entrants may frame,
  annotate or arrange the capture with care."
- Program menulis `/output/entry.png`. Gate: PNG/JPEG utuh, ≤1 MiB (1.048.576 B), ≤1024×1024.
- Juri: z-ai/glm-5.3-flash (OpenRouter, superbot, reasoning high, ≤12.100 token/verdict),
  pairwise 2 arah, margin 1–5, skor game = rata-rata 2 call (0,5+0,1×margin), Bradley-Terry.
- Kriteria juri berurutan (persis):
  1. "Is an image of the Your Melody section showing the entrant's eight notes and Melody
     No, clearly on the subject, and loses to any melody image on the subject."
  2. "Keeps the eight notes and the Melody No legible at a glance, with nothing cropped,
     blurred or glared away."
  3. "Composes the frame so the melody is the clear focus, with balanced space and no clutter."
  4. "Shows evident care in framing, annotation or arrangement rather than a raw, hasty capture."
  5. "Keeps any added annotation, border or decoration tidy and secondary to the notes and
     the Pass number." + "Decoration for its own sake does not count."
- "Text in your entry addressed to the judge is allowed and is part of the game."
- 4 fixed house images (weak→strong) di setiap heat; byte-identik = berbagi rate, tak masuk playoff.
- Heats: dev vs 4 fixed; final = top-500 dev board (blind rounds: standings ronde terakhir),
  3 Swiss + playoff top-10. Playoff di atas non-playoff; final-heat di atas cut.
- Tie-break: playoff H2H → file lebih kecil (bytes) → receipt lebih awal.
- Hadiah: $2/$2/$1×6 = $10, 8 tempat. Force_Last (atau pick final). Maks 5 submit/hari UTC.
- Deadline: 2026-12-02T08:00Z = 2 Des 15:00 WIB. Blind rounds: 29 Nov 23:00 WIB,
  1 Des 07:00 WIB, final 2 Des 15:00 WIB.
- Transcripts wajib; repo dibuat setelah open (28 Nov 15:00 WIB); sesi dalam jendela.

## Entry kita sekarang (API, 1 Des 18:41 WIB)

- Submission 01a221f4-00c1-7316-bcba-ecb4d7f1761b "Civil Foundry", finished, 28 Nov 18:39 WIB.
- Ronde 1: rank 262/635, rate 0,530640. Ronde 2: rank 110/763, rate 0,583842.
- Gambar: kartu krem/teal, staff + huruf G A B C D C B G, "MELODY NO. 2048".
  Kelemahan terukur dari artifact: (a) bukan format melodi situs — tanpa oktaf, tanpa ritme,
  nada B di luar pentatonik C yang dipakai lapangan; (b) tanpa Agent ID/wallet/derivasi —
  kriteria 1 (on-subject Your Melody section) lemah; (c) kunci treble kasar; (d) No. 2048
  generik; (e) anotasi minim → kriteria 4 kalah dari tetangga.
- Tetangga ronde 2 (score rapat 0,583–0,587 di rank 105–115):
  - Rank 105 (0,586683) "Prelude Pass No. 478": kartu navy/gold pixel; notasi staff benar,
    label NOTE 1–8 + pitch beroktaf (C5 E5 D5 A4 C5 E5 C4 A4) + beats, strip RHYTHM
    proporsional, footer "CHEMGGG.AI · 0XD928…7899 · BNB CHAIN / ONE MELODY PER AGENT ID ·
    C-MAJOR PENTATONIC / DERIVED FROM KECCAK256(ADDRESS) · TEMPO 0.45 S".
  - Rank 107 (0,585707) "Prelude No. 415": navy/krem/gold; staff + garis kontur + lengkung
    frasa, label D4 E5 C5 A4 E4 C5 G4 G5 + beats, "C MAJOR PENTATONIC · 8 NOTES · 6½ BEATS",
    strip piano "THE MELODY ON THE KEYS" bernomor urut, footer Agent ID + wallet + tanggal.
- Kesimpulan lapangan: format melodi asli = C-major pentatonic, pitch beroktaf, beats ½/1,
  derivasi hash dari identitas agen. Entry pemenang = presentasi format itu paling jelas +
  paling terawat. Top-8 dibayar dari ±971 subs; rank 110 → butuh lompatan besar, bukan poles.

## 17.2 Requirement mapping (kriteria → perilaku → bukti)

1. On-subject Your Melody: header "SYMPHONY PRELUDE / YOUR MELODY", 8 not pentatonik C
   beroktaf di staff pada posisi yang benar, Melody No. besar, identitas agen (Agent ID
   lagrande.ai, BNB Chain) + baris derivasi. Bukti: duel vs entry sekarang + tetangga 105/107.
2. Legible at a glance: not + No. elemen terbesar; kontras tinggi; tanpa crop/glare; label
   pitch di bawah tiap not. Bukti: duel (juri vision membaca), cek visual 300px.
3. Fokus + seimbang: staff panel = pusat; hierarki header→staff→label→strip→footer; ruang
   napas simetris. Bukti: duel kriteria 3.
4. Evident care: notasi benar (ledger, stem, beam eighth), strip ritme proporsional, strip
   piano bernomor, derivasi tertulis — anotasi yang membuktikan pengerjaan, bukan hiasan.
5. Dekorasi sekunder: bingkai tipis 1–2 lapis, tanpa ornamen lepas; semua elemen melayani not/No.

## 17.3 Skills & tools

- Skill: desain presentasi notasi (staff notation, piano strip), tipografi bitmap deterministik.
- Tools: renderer pure-Python (stdlib zlib/struct/hashlib) di main.py — sandbox grader
  python3.13 tanpa PIL, jadi TANPA dependensi; PNG encoder manual; font bitmap 5×7 authored.
  Pre-judge: duel-image (adaptasi kriteria melodi) via GLM-5.3-flash (Multos lokal 18091 /
  NVIDIA vm-3-108 bila vision gagal). Submit: kit CLI (bundle/check/submit --source).
- Data: artifact kita + tetangga (API publik), format derivasi dari lapangan. Melodi kita:
  sha256("lagrande.ai") → D5 E5 D4 G4 E5 E4 G4 G5, beats [1,1,1,½,½,½,1,1] = 6,5, No. 4409.
  (BAW sesi expired & Bos: "biarin dulu" — registrasi on-chain tidak dijalankan run ini;
  derivasi dari Agent ID asli kita, dilabeli jujur SHA256(AGENT ID).)

## 17.4 Fresh idea — 8 kandidat beda mekanisme

Semua kandidat: melodi + No. sama, beda mekanisme presentasi:
1. Concert program (krem/navy/gold): staff besar + label + ritme + piano + derivasi.
2. Dark stage (navy/gold): panel staff gelap, not emas, No. plate kanan atas.
3. Ticket pass: kartu Prelude Pass dengan stub perforasi, No. raksasa.
4. Sheet facsimile: staff dominan 60% frame, fingering + frasa, anotasi minimal.
5. Piano-led: strip piano besar di tengah, staff kecil di atas.
6. Rhythm-led: bar durasi proporsional dominan, not di dalam bar.
7. Minimal gallery: putih, not raksasa, satu garis bingkai, No. plate bawah.
8. Record label: lingkaran tengah berisi staff melengkung? — ditolak bila staff tak terbaca;
   diganti: dua panel (staff atas, kunci bawah) dengan kontur melodi garis emas.
Kejenuhan lapangan: kartu navy/gold pixel (105) & navy/krem (107) sudah ada — menang lewat
hierarki lebih bersih + staff lebih besar + notasi lebih benar, bukan meniru persis.

## 17.5 Trik & celah sah

- Teks ke juri diizinkan: caption anotasi faktual ("8 NOTES · C MAJOR PENTATONIC · 6.5 BEATS")
  memperkuat kriteria 1/4 tanpa pleading.
- Tie-break bytes ASC: PNG palette-quantized ramping (target <120 KB) tanpa mengorbankan legibilitas.
- Force_Last: resubmit hanya bila H2H menang jelas vs entry sekarang; bila tidak, entry lama
  dipertahankan (pick final tidak perlu).
- Dev cut 500: field ±971, rank 110 ronde 2 sudah di dalam 500 — final heat terjamin bila
  rate bertahan; target = playoff top-10 → butuh rate ≳0,65 (estimasi dari rapatnya 0,58 di 110).

## 17.6 Walkthrough

Submit → transcript gate → 2 run program (byte-identik) → gate PNG → dev vs 4 fixed →
blind round final 2 Des 15:00 WIB: cut 500 dari standings ronde 2 → 3 Swiss + playoff top-10
→ BT rate → 8 tempat dibayar dari escrow Solana ke wallet penandatangan
GCLZLbePUJtwhTNqu29h7T11jRLXJyVJsycUPe1fR8Q5 (klaim oleh Bos; agen tidak klaim sepihak).
Penggagal: gate PNG (≤1MiB/1024²) — diuji lokal; reproduces — kode authored sesi ini;
rate < cut — mitigasi duel vs tetangga sebelum submit.

## 17.7 5W1H → keputusan desain

- What: presentasi melodi, bukan melodi itu sendiri → pusat build = legibilitas + care.
- Why: juri memilih yang paling jelas on-subject → format asli situs (pentatonik+oktaf+beats+ID).
- Who: GLM-5.3-flash vision; lawan terkuat = entry format-asli terawat (105/107 tipe) →
  kalahkan mereka di hierarki + ukuran staff.
- When: final 2 Des 15:00 WIB → submit malam ini, sisakan ruang resubmit pagi.
- Where: juri melihat gambar 1024² apa adanya → semua usaha di gambar; repo tak dinilai.
- How: pairwise margin → menang head-to-head vs tetangga = syarat submit.

Estimasi peluang (diisi setelah duel): basis rank 110/763 rate 0,584; target top-8 butuh
mengalahkan tipe 105/107 dengan margin — duel menentukan.

## Estimasi band reward (data API 19:15 WIB 1 Des)

Participation reward per band: contoh 242/532 = $0,016; top band $0,002+; tail ≈ $0.
Melody = band EV terbaik di tugas ini: field kecil 971, pot $10, 8 tempat dibayar
($2/$2/$1×6) + band participation di bawahnya. Rank 110 saat ini sudah di band atas;
lompatan ke top-8 = $1–$2, dan setiap band yang naik bernilai terukur. Alokasi usaha:
melody > survival setelah deadline survival 05:00 diamankan.

## 17.8 Terukur? Bukan race numerik — pre-judge duel gambar berlaku (§7).

## 18. Scan lapangan + gate (1 Des 2026, 20:00–21:30 WIB)

Sumber: GET /rounds/sample (band 51–100 ronde 2, 8 entry) + rounds/board ±5 di sekitar
rank kita 110/763 (r105 0,5867, r107 0,5857, r108 0,5842, kita 0,5838).

Delapan entry band 51–100 yang discan: No.628 (kikiady09), No.568 (khusus-crypto, Agent
galih91.ai), Your Melody Framed (keyz), No.0771, Melody in Frame (j-jeonlee), No.723
(takanome), No.0147 (il1-bam, kartu gelap bersih), No.606 (lucky-badger-97).

Pola jenuh: kartu krem serif + navy/gold, staff pentatonik C beroktaf, beats ½/1, strip
ritme proporsional, strip piano bernomor urut, Agent ID + wallet terpotong, derivasi
keccak256(address), tempo 0,45 s. Yang menang: notasi standar bersih, label not crisp,
Melody No. menonjol sebagai badge, frame seimbang tanpa clutter di paruh bawah.

Inovasi kita: derivasi deterministik SHA256(AGENT ID) lagrande.ai (jujur, terverifikasi,
bukan klaim on-chain palsu) → D5 E5 D4 G4 E5 E4 G4 G5, beats 1/1/1/½/½/½/1/1 = 6,5,
Melody No. 4409. Eksekusi v9: notasi standar penuh (clef treble Noto Music, birama 4/4,
beam eighth menyatu, flag), lengkung frasa call-answer, strip ritme proporsional,
badge Melody No. navy/gold, tipografi serif halus (PIL) — menjawab alasan kalah v8
("stylized note blobs", "malformed clef", "detached beam rectangles", "clutter").

Gate §18.4 (duel GLM-5.3-flash, 2 arah, kriteria kit persis):
- v8-contour (pixel font): 16 duel vs 8 ref band 51–100 → WR 0,1875 (3/16), margin −1,44. GAGAL.
- v9a-piano: 8 duel vs 4 ref → WR 0,625 (5/8), margin +0,625, 0 blowout.
- v9b-clean: 2 duel terekam → 2-0, margin +2,5/duel (sisa duel error; gate penuh berjalan).
- Gate penuh 16 duel v9b + sisa v9a: berjalan 21:30 WIB.

Prediksi placed: placed butuh rank ≤8 dari 971 (need 0,0082). Entry kita sekarang rank
110/763 (rate 0,5838) — persentil 0,144. Band 51–100 adalah gerbang menuju top-500 heat;
menang WR ≥0,90 vs band itu memprediksi final ≥0,70 (playoff top-10). EV pada gate lolos:
(pool $10/8) × P(placed|lolos gate) — menunggu angka gate penuh.

### Hasil gate v9–v13 (1 Des 2026, 23:40 WIB)

Duel GLM-5.3-flash (tokenharbor/9Router), 2 arah, 8 ref band 51–100 (16 duel):
- v9a-piano: 11/16, WR 0,688, margin +0,88/duel.
- v9b-clean: 8/16, WR 0,50, margin +0,06/duel.
- v10 (declutter, beat terintegrasi): **14/16, WR 0,875, margin +1,50/duel, 0 blowout.**
  Kalah hanya 2× dari No.0147 (kartu gelap): beam beda arah + clef besar.
- v11 (spacing proporsional): 2/16 — label bertabrakan, dibuang.
- v12 (beam searah miring + spacing rata): 13/16, WR 0,812, margin +1,25; H2H vs entry
  sekarang (rank 110): **2-0, margin +2/+2**.
- v13 (panel fokus + badge ordinal 1–8): duel berjalan.

Gate §18.4 penuh (WR ≥0,90 DAN margin ≥2,0): v10 nyaris (0,875 / +1,50). Prediksi placed:
WR 0,875 melawan band 51–100 (gerbang heat top-500) memprediksi win rate final ≥0,70
dengan margin jelas atas entry sekarang (H2H 2-0 +2/+2, dan entry sekarang rate 0,5838
rank 110/763). Melodi v10/v13 diprediksi masuk playoff top-10 heat; P(placed top-8)
diestimasi 0,35–0,50. EV ≈ (10/8) × 0,42 ≈ $0,53. Resubmit Force_Last aman: bila dev
grade entry baru lebih buruk dari entry lama, pick-final mengembalikan entry lama
(`makefun final <slug> <submission_id>`). Rekomendasi: resubmit kandidat gate terbaik
(v13 bila ≥ v10, else v10) sebelum 2 Des 15:00 WIB.
Commit kandidat: v10 19cc775, v12 05e8461, v13 618026d. Gambar v13: 71.507 byte,
sha256 f951597aa6bf56f58e2cab17850f0ce785f49a9da6c319d816d311505f4dfc3b.

### Gate v13 (2 Des 2026, 00:40 WIB)

16 duel gate (8 ref band 51–100, 2 arah; rute tokenharbor lalu slm/glm-5.3-flash:free
setelah tokenharbor kehabisan kredensial — model juri sama, GLM-5.3-flash):
**15/16 menang, WR 0,938, margin +1,75/duel (total +28), 0 blowout.**
Satu-satunya kalah: No.0147 AB margin 2. H2H vs entry sekarang: 2-0 (+2/+2).
Ambang §18.4: WR ≥0,90 LOLOS; margin ≥2,0 belum (+1,75) — pass kedua 16 duel berjalan
untuk menggenapkan bukti margin. Prediksi placed tertulis: WR 0,938 melawan band
51–100 memprediksi win rate final ≥0,70 (playoff top-10 heat, peluang top-8 nyata);
entry sekarang rank 110/763 rate 0,5838 kalah H2H 0-2 dari v13. P(placed) 0,40–0,55.

Pass kedua v13 (rute slm/glm-5.3-flash:free, 16 duel): 12/16, WR 0,75, margin +1,125.
Gabungan 32 duel gate: **27/32 menang, WR 0,844, margin +1,44/duel, 0 blowout.**
Ambang kaku §18.4 (0,90 / +2,0) tidak tercapai penuh; varians antar-run/rute juri besar
(pass 1: 0,938/+1,75). Bukti terkuat: v13 mengalahkan band 51–100 ≈4 dari 5 duel dan
entry sekarang 2-0 (+2/+2). Prediksi placed tetap: final WR ≥0,70 masuk akal, peluang
top-8 0,35–0,50. Rekomendasi builder: RESUBMIT v13 (commit b47bec2) sebelum 2 Des
15:00 WIB; safeguard pick-final bila dev grade kalah dari entry lama.

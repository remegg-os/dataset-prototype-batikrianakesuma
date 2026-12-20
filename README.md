# Dataset & Data Science Pipeline — Batik Riana Kesuma (A26-CS304)

Repositori ini menyimpan seluruh artefak *data engineering*, *feature engineering*, analisis data eksploratif (EDA), sistem rekomendasi *content-based*, serta evaluasi *pipeline* RAG dan klasifikasi *intent* untuk proyek capstone **Batik Riana Kesuma: Digital Storefront & Product Discovery Chatbot** (Tim **A26-CS304**, Program *Asah 2026 led by Dicoding*).

---

## Ringkasan Artefak Utama

| Kategori | Jumlah / Status | Keterangan |
| :--- | :--- | :--- |
| **Katalog Produk Bersih** | `44` SKU (`BRK-001`–`BRK-044`) | 22 produk berharga *fixed/range* & 22 produk *Pre-Order*; lengkap dengan gambar & `text_for_embedding` |
| **Panduan Ukuran (*Size Chart*)** | `15` baris (`SZ-001`–`SZ-015`) | Pria `S–5L`, Wanita `XS–3L` (termasuk `3L` LD 112 cm), serta 2 varian *All Size* (*Armhole* & *Arm Sleeves*) |
| **Basis Pengetahuan FAQ** | `32` entri (`FAQ-001`–`FAQ-032`) | 7 topik utama; `FAQ-006` & `FAQ-007` telah disinkronkan dengan `size_chart_clean` |
| **Dataset Evaluasi & *Intent Split*** | `100` kueri (`10` kelas *intent*) | *Anti-data leakage split*: **67 Train / 17 Validation / 16 Test** (`0` irisan grup parafrasa, status `PASS`) |
| **Rekomendasi Produk Serupa** | `44` SKU × Top-4 rekomendasi | *Hybrid Content-Based Filtering* (berbasis `feature_soup` berbobot & kemiripan hibrida) |

> **Single Source of Truth untuk Tim AE & FS:**  
> Selalu gunakan berkas di dalam folder **`Clean/`** dan **`data_split/`**. Jangan menggunakan berkas FAQ versi lama di `data_faq/faq_embedded/` atau duplikat `Salinan dari katalog_produk_brk.xlsx` karena masih memuat angka *size chart* lama atau skema kolom yang belum dibersihkan.

---

## Struktur Repositori

```text
dataset-prototype-batikrianakesuma/
├── Clean/                                  # [AKTIF] Dataset bersih & siap produksi
│   ├── katalog_produk_clean.{csv,json,xlsx}# 44 produk bersih + segmen_harga + text_for_embedding
│   ├── size_chart_clean.{csv,json}         # 15 baris ukuran resmi (SZ-001 s.d. SZ-015)
│   ├── faq_clean.{csv,json}                # 32 entri FAQ tersinkronisasi (FAQ-001 s.d. FAQ-032)
│   ├── cleaning_validation_report.json     # Laporan audit integritas data (PASS)
│   └── product_recommendations/            # Output rekomendasi Top-4 produk serupa
│       ├── product_recommendations.json
│       └── product_recommendations_flat.csv
├── data_split/                             # [AKTIF] Dataset evaluasi bebas kebocoran data
│   ├── intent_dataset_full_split.csv       # 100 kueri + paraphrase_group_id + split
│   ├── intent_train.csv                    # 67 sampel latih
│   ├── intent_val.csv                      # 17 sampel validasi
│   ├── intent_test.csv                     # 16 sampel uji murni
│   ├── rag_golden_eval_full.json           # 100 kueri evaluasi RAG (lengkap)
│   ├── rag_golden_eval_test.json           # 16 kueri uji murni evaluasi RAG
│   ├── split_validation_report.json        # Laporan audit anti-data leakage (PASS)
│   └── intent_split_distribution.png       # Grafik distribusi kelas intent per partisi
├── code/                                   # Notebook & skrip pipeline Data Science
│   ├── scraping_code_website_brk_with_images.py
│   ├── 01_data_cleaning_brk_v4.ipynb       # Pembersihan, sinkronisasi size chart/FAQ, validasi
│   ├── 02_product_recommendation_brk.ipynb # Hybrid Content-Based Filtering
│   ├── 03_intent_split_and_prep_v3.ipynb   # Stratified Group Split anti-leakage (67/17/16)
│   └── 04_rag_evaluation.ipynb             # Evaluasi Intent, Retrieval, OOS & Hallucination Audit
├── output_rag_eval/                        # Hasil evaluasi RAG & Intent
│   ├── ds1_rag_evaluation_report.json
│   ├── tabel_4_4_rekap_evaluasi.csv
│   ├── rag_eval_details_test.csv
│   ├── rag_eval_details_full.csv
│   └── rag_evaluation_summary.png
├── EDA/                                    # Analisis bisnis & rumusan masalah
│   ├── Rumusan Masalah & Pertanyaan Bisnis BRK.docx
│   ├── eda_rm1_rm2.py
│   ├── eda_bisnis.py
│   ├── hasil_eda_rm1_rm2_brk.xlsx
│   └── hasil_eda_bisnis_brk.xlsx
├── data_dummy/                             # Data sintetis & kamus data
│   ├── data_dictionary_katalog_produk_brk.xlsx
│   ├── dummy_golden_qa_brk.xlsx
│   ├── dummy_customers_brk.xlsx
│   ├── dummy_transactions_brk.xlsx
│   ├── dummy_storefront_events_brk.xlsx
│   └── dummy_chat_logs_brk.xlsx
├── data_faq/                               # Sumber mentah kurasi FAQ (referensi/arsip)
├── gambar_produk/                          # 44 aset gambar produk katalog
└── katalog_produk_brk.xlsx                 # Sumber mentah hasil kurasi katalog & size chart
```

---

## Sumber Data & Keterbatasan

### 1. Data Publik Hasil Kurasi (Non-Dummy)
* **Katalog Produk & Gambar (`katalog_produk_clean`, `gambar_produk/`):** Dikumpulkan dari situs resmi publik `batikrianakesuma.com` (*snapshot* November 2026) sebanyak 44 produk (`BRK-001`–`BRK-044`).  
  * *Keterbatasan:* Tidak mencakup stok *real-time*, harga final produk *Pre-Order*/*custom*, maupun data ERP internal.
* **Panduan Ukuran (`size_chart_clean`):** Disusun dari tabel ukuran katalog resmi sebanyak 15 baris (`SZ-001`–`SZ-015`).  
  * *Keterbatasan:* Merupakan ukuran standar katalog; beberapa kolom bernilai kosong pada potongan tertentu (misalnya *All Size Arm Sleeves*).
* **FAQ Resmi (`faq_clean`):** 32 entri hasil kurasi informasi publik yang disinkronkan pada `FAQ-006` & `FAQ-007`.  
  * *Keterbatasan:* Kebijakan dinamis (promo, ongkos kirim, *lead time* aktual) tetap perlu dikonfirmasi ke admin mitra.

### 2. Data Sintetis / *Dummy* (Label `dummy_*`)
* **`dummy_golden_qa_brk.xlsx` → `data_split/`:** 100 skenario pertanyaan uji sintetis dalam 10 kelas *intent* (termasuk 15 kueri *out-of-scope*) untuk evaluasi RAG dan klasifikasi *intent*.
* **`dummy_customers_brk.xlsx`, `dummy_transactions_brk.xlsx`, `dummy_storefront_events_brk.xlsx`, `dummy_chat_logs_brk.xlsx`:** Data simulasi buatan tim DS-2 untuk keperluan EDA bisnis dan demonstrasi dasbor analitik Streamlit (100 pelanggan fiktif, 200 transaksi dengan 180 pesanan aktif dan 20 dibatalkan, 300 *event storefront*, dan 100 log chat).
* *Keterbatasan:* Seluruh data `dummy_*` **tidak mengandung data pribadi pelanggan asli (PII)** dan **tidak merepresentasikan transaksi atau percakapan riil** Batik Riana Kesuma. Rekomendasi stok/bisnis tidak dapat ditetapkan sebelum diuji dengan data transaksi asli.

---

## Segmentasi Harga (`segmen_harga`)

Karena 50% produk (22 dari 44 SKU) berstatus *Pre-Order* tanpa harga numerik tetap, segmentasi harga diterapkan secara *rule-based* (bukan model ML) agar transparan dan terhindar dari *overfitting*:

| Segmen Harga | Jumlah SKU | Persentase |
| :--- | :---: | :---: |
| `Pre-Order (Custom/Made-to-Order)` | 22 | 50,0% |
| `Entry Luxury (< Rp1 Juta)` | 8 | 18,2% |
| `Mid Luxury (Rp1 - 3 Juta)` | 7 | 15,9% |
| `High Luxury (> Rp3 Juta)` | 7 | 15,9% |

---

## Ringkasan Hasil Evaluasi (DS-1)

Evaluasi dilakukan menggunakan *test set* murni bebas kebocoran data (`data_split/rag_golden_eval_test.json`) pada *pipeline* `LOCAL_GROUNDED_PIPELINE` (`code/04_rag_evaluation.ipynb`):

| Modul / Pengujian | Metrik | Capaian | Target |
| :--- | :--- | :---: | :---: |
| **Klasifikasi Intent (10 Kelas)** | Accuracy / Macro-F1 (*Test Set*) | `68,8%` / `0,4933` | Macro-F1 ≥ `0,80` |
| **Semantic Retrieval RAG** | Hit@3 (*Test* / *Full In-Scope*) | `78,6%` / `88,2%` | ≥ `85,0%` |
| **Semantic Retrieval RAG** | MRR (*Test* / *Full In-Scope*) | `0,7500` / `0,8196` | Mendekati `1,0` |
| **Out-of-Scope Guardrail** | Rejection Rate (*Test* / *Full*) | `100,0%` / `93,3%` | `100,0%` |
| **Answer Grounding Audit** | Hallucination Rate | `0,0%` (0 kasus) | `0,0%` |

---

## Cara Menggunakan & Menjalankan Ulang Pipeline

1. **Instalasi dependensi dasar:**
   ```bash
   pip install pandas numpy scikit-learn matplotlib seaborn openpyxl
   ```
2. **Urutan eksekusi notebook (di folder `code/`):**
   * `01_data_cleaning_brk_v4.ipynb` — Pembersihan & validasi katalog, *size chart*, serta FAQ ke `Clean/`.
   * `02_product_recommendation_brk.ipynb` — Pembentukan rekomendasi Top-4 produk serupa ke `Clean/product_recommendations/`.
   * `03_intent_split_and_prep_v3.ipynb` — *Stratified group split* anti-kebocoran data ke `data_split/`.
   * `04_rag_evaluation.ipynb` — Evaluasi *intent*, *retrieval*, *out-of-scope*, dan audit halusinasi ke `output_rag_eval/`.
3. **Panduan integrasi tim:**
   * **AI Engineer (AE):** Gunakan `Clean/katalog_produk_clean.json`, `Clean/faq_clean.json`, dan `Clean/size_chart_clean.json` untuk *embedding* ChromaDB; gunakan `data_split/rag_golden_eval_full.json` dan `rag_golden_eval_test.json` untuk evaluasi ulang RAG.
   * **Full-Stack (FS):** Gunakan `Clean/katalog_produk_clean.json`, `Clean/size_chart_clean.json`, `Clean/product_recommendations/product_recommendations.json`, dan aset `gambar_produk/`.

---

## Tim & Lisensi

* **Tim Proyek:** A26-CS304 (*Asah 2026 led by Dicoding*)
* **Mitra Studi Kasus:** Batik Riana Kesuma (`batikrianakesuma.com`)
* **Catatan:** Seluruh data publik dikurasi untuk keperluan edukasi dan pengembangan prototipe akademik.

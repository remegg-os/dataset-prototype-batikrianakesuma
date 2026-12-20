import os
import re
import time
from urllib.parse import urljoin, urlparse
import requests
import pandas as pd
from bs4 import BeautifulSoup
from openpyxl.styles import Font, PatternFill, Alignment

BASE_URL = "https://batikrianakesuma.com/"
FOLDER_GAMBAR = "gambar_produk"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/128.0.0.0 Safari/537.36"
    )
}

TARGET_KATEGORI = {
    "women's",
    "men's",
    "casual wear",
    "traditional kebaya & fabric set",
    "muslim wear",
    "shawls",
    "indonesia fashion week 2026",
}


def ambil_url_kategori():
    """Mengambil URL asli (slug) dari 7 kategori menu di halaman utama."""
    resp = requests.get(BASE_URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    kategori_ditemukan = {}
    for a in soup.select('a[href*="/product-category/"]'):
        teks_menu = a.get_text(strip=True).replace("’", "'")
        if teks_menu.lower() in TARGET_KATEGORI:
            url_bersih = urljoin(BASE_URL, a["href"]).split("?")[0].rstrip("/") + "/"
            kategori_ditemukan[url_bersih] = teks_menu

    return kategori_ditemukan


def ekstrak_url_gambar(item):
    """Mengambil URL gambar dari kartu produk (mendukung lazy-load)."""
    img_el = item.select_one("img")
    if not img_el:
        return None

    raw_url = (
        img_el.get("data-src")
        or img_el.get("data-lazy-src")
        or img_el.get("src")
    )
    if not raw_url or raw_url.startswith("data:image"):
        return None

    return urljoin(BASE_URL, raw_url.split("?")[0])


def scrape_semua_halaman(base_list_url, label_kategori):
    """Melakukan scraping seluruh halaman dalam satu kategori/URL."""
    hasil = []
    page = 1

    while True:
        target_url = base_list_url if page == 1 else f"{base_list_url}page/{page}/"
        print(f"Scraping [{label_kategori}] -> {target_url}")

        resp = requests.get(target_url, headers=HEADERS, timeout=15)
        if resp.status_code == 404:
            break
        resp.raise_for_status()

        if page > 1 and resp.url.rstrip("/") == base_list_url.rstrip("/"):
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        products = soup.select("li.product")
        if not products:
            break

        for item in products:
            title_el = item.select_one("h2.woocommerce-loop-product__title")
            price_el = item.select_one("span.price")
            link_el = item.select_one("a.woocommerce-LoopProduct-link")

            nama = title_el.get_text(strip=True) if title_el else "-"
            harga_teks = price_el.get_text(strip=True) if price_el else ""
            link = link_el["href"] if link_el and link_el.has_attr("href") else "-"
            link_gambar = ekstrak_url_gambar(item)

            angka_harga = re.sub(r"[^\d]", "", harga_teks)
            harga_bersih = int(angka_harga) if angka_harga else None

            hasil.append({
                "Kategori": label_kategori,
                "Nama Produk": nama,
                "Harga (Rp)": harga_bersih,
                "Link Gambar": link_gambar,
                "Link Produk": link,
            })

        page += 1
        time.sleep(1.5)

    return hasil


def download_gambar(img_url, product_url, folder=FOLDER_GAMBAR):
    """Mengunduh gambar versi resolusi penuh ke folder lokal."""
    if not img_url:
        return "-"

    os.makedirs(folder, exist_ok=True)

    # Hapus akhiran dimensi WordPress (misal -300x400) untuk mendapat gambar asli (HD)
    hd_url = re.sub(r"-\d+x\d+(?=\.[a-zA-Z0-9]+$)", "", img_url)

    # Buat nama file unik dari slug URL produk
    slug = urlparse(product_url).path.strip("/").split("/")[-1]
    slug_bersih = re.sub(r"[^a-zA-Z0-9_-]", "_", slug) or "produk"
    ext = os.path.splitext(urlparse(hd_url).path)[1] or ".jpg"
    nama_file = f"{slug_bersih}{ext}"
    path_simpan = os.path.join(folder, nama_file)

    try:
        resp = requests.get(hd_url, headers=HEADERS, timeout=15)
        # Jika URL versi HD tidak ada (404), gunakan URL asli dari tag img
        if resp.status_code != 200 and hd_url != img_url:
            resp = requests.get(img_url, headers=HEADERS, timeout=15)

        resp.raise_for_status()
        with open(path_simpan, "wb") as f:
            f.write(resp.content)

        return nama_file
    except Exception as e:
        print(f"   [Gagal unduh] {nama_file}: {e}")
        return "Gagal unduh"


# --- 1. SCRAPING DATA PRODUK ---
daftar_url = ambil_url_kategori()
daftar_url["https://batikrianakesuma.com/shop-2/"] = "All Shop"

semua_data = []
for url_target, nama_kat in daftar_url.items():
    semua_data.extend(scrape_semua_halaman(url_target, nama_kat))

df = pd.DataFrame(semua_data)

# --- 2. GABUNGKAN DUPLIKAT & DOWNLOAD GAMBAR ---
if not df.empty:
    def gabung_kategori(series):
        unik = list(dict.fromkeys(series))
        spesifik = [k for k in unik if k != "All Shop"]
        return ", ".join(spesifik) if spesifik else "Lainnya (Shop)"

    df = (
        df.groupby(["Nama Produk", "Link Produk"], as_index=False, dropna=False)
        .agg({
            "Kategori": gabung_kategori,
            "Harga (Rp)": "first",
            "Link Gambar": "first",
        })
    )

    print(f"\nMulai mengunduh {len(df)} gambar produk ke folder '{FOLDER_GAMBAR}/'...")
    daftar_file_gambar = []
    for idx, row in df.iterrows():
        print(f"[{idx + 1}/{len(df)}] Mengunduh: {row['Nama Produk']}")
        file_tersimpan = download_gambar(row["Link Gambar"], row["Link Produk"])
        daftar_file_gambar.append(file_tersimpan)
        time.sleep(0.5)

    df["File Gambar"] = daftar_file_gambar
    df = df[["Kategori", "Nama Produk", "Harga (Rp)", "File Gambar", "Link Gambar", "Link Produk"]]

# --- 3. SIMPAN KE EXCEL RAPI ---
nama_excel = "katalog_batik_riana_kesuma_dengan_gambar.xlsx"
with pd.ExcelWriter(nama_excel, engine="openpyxl") as writer:
    df.to_excel(writer, index=False, sheet_name="Katalog Produk")
    ws = writer.sheets["Katalog Produk"]

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for row in range(2, len(df) + 2):
        cell_harga = ws.cell(row=row, column=3)
        if pd.notna(cell_harga.value):
            cell_harga.number_format = '"Rp"#,##0'
        else:
            cell_harga.value = "Harga belum tercantum"

    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 55)

print(f"\nSelesai! Data tersimpan di '{nama_excel}' dan gambar tersimpan di folder '{FOLDER_GAMBAR}/'.")

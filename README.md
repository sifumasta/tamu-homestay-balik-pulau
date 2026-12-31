# Homestay Ibu Ayah

Sistem booking ringkas untuk Homestay Ibu Ayah di Pulau Pinang.

Sistem ini dibina menggunakan Streamlit. Penyewa dan admin menggunakan link yang sama, admin hanya perlu login melalui tab Admin.

## Unit Homestay

| Unit | Jenis | Maksimum Tetamu | Harga Semalam |
| --- | --- | ---: | ---: |
| Tamu Homestay Balik Pulau 1 | 1 Bilik | 8 orang | RM180 |
| Tamu Homestay Balik Pulau 2 | 3 Bilik | 15 orang | RM280 |

- Harga sama untuk 7 hari seminggu
- Check-in: 2:00 PM
- Check-out: 12:00 PM
- Deposit tempahan: 50% daripada jumlah sewa
- Tiada deposit keselamatan

## Fungsi Versi Pertama

### Penyewa

- Pilih Homestay Ibu Ayah 1 atau Homestay Ibu Ayah 2
- Pilih tarikh check-in dan check-out
- Sistem kira jumlah malam, jumlah sewa, deposit dan baki secara automatik
- Sistem semak pertindihan tarikh untuk unit yang sama
- Isi nama, nombor WhatsApp dan bilangan tetamu
- Pilih bayaran deposit 50% atau bayaran penuh
- Upload bukti bayaran dalam format JPG, JPEG, PNG atau PDF
- Terima kod booking, contoh `HS-2027-0001`
- Semak status tempahan menggunakan kod booking dan nombor WhatsApp

### Admin

- Login menggunakan password admin
- Lihat senarai tempahan
- Lihat bukti bayaran yang diupload oleh penyewa
- Sahkan deposit
- Sahkan bayaran penuh
- Tolak tempahan
- Hantar kod lock kepada penyewa melalui WhatsApp selepas bayaran penuh disahkan

Kod lock tidak dipaparkan kepada penyewa dalam sistem. Butang WhatsApp untuk menghantar kod lock hanya muncul selepas status tempahan menjadi `Bayaran Penuh Disahkan`.

## Status Tempahan

```text
Menunggu Semakan
    -> Deposit Disahkan
    -> Bayaran Penuh Disahkan
    -> Kod Lock Dihantar melalui WhatsApp
```

Tempahan juga boleh ditolak oleh admin dan status akan menjadi `Ditolak`.

## Struktur Projek

```text
homestay-ibu-ayah/
|-- app.py
|-- requirements.txt
|-- README.md
`-- .streamlit/
    `-- secrets.toml.example
```

## Keperluan

Fail `requirements.txt`:

```text
streamlit
pandas
```

## Cara Jalankan Di Komputer Sendiri

1. Clone repo ini:

```bash
git clone https://github.com/USERNAME/homestay-ibu-ayah.git
cd homestay-ibu-ayah
```

2. Install keperluan:

```bash
pip install -r requirements.txt
```

3. Buat fail `.streamlit/secrets.toml`:

```toml
admin_password = "tukar-password-ini"
lock_ibu_ayah_1 = "XXXX"
lock_ibu_ayah_2 = "XXXX"
```

4. Jalankan aplikasi:

```bash
streamlit run app.py
```

5. Buka alamat yang dipaparkan dalam terminal, biasanya:

```text
http://localhost:8501
```

## Cara Deploy Ke Streamlit Community Cloud

1. Upload projek ini ke GitHub.
2. Pergi ke [share.streamlit.io](https://share.streamlit.io).
3. Login menggunakan akaun GitHub.
4. Klik **Create app**.
5. Pilih repo `homestay-ibu-ayah`.
6. Pilih fail utama `app.py`.
7. Buka **Advanced settings**.
8. Masukkan secrets berikut:

```toml
admin_password = "password-admin-sebenar"
lock_ibu_ayah_1 = "kod-lock-sebenar"
lock_ibu_ayah_2 = "kod-lock-sebenar"
```

9. Klik **Deploy**.
10. Streamlit akan memberikan link aplikasi untuk dikongsi kepada penyewa dan admin.

## Keselamatan

- Jangan commit fail `.streamlit/secrets.toml` ke GitHub.
- Jangan tulis password admin atau kod lock sebenar dalam `app.py`.
- Jangan tulis kod lock sebenar dalam README ini.
- Gunakan password admin yang kuat.
- Tukar kod lock dari semasa ke semasa kerana kod lock adalah kod tetap.

Tambahkan baris ini dalam fail `.gitignore`:

```gitignore
.streamlit/secrets.toml
__pycache__/
*.pyc
```

## Nota Penting Versi Pertama

Versi pertama ini adalah prototype untuk menguji aliran tempahan.

Data tempahan dan bukti bayaran disimpan dalam session Streamlit. Data boleh hilang apabila aplikasi restart, redeploy atau session tamat. Oleh itu, versi ini belum sesuai digunakan sebagai sistem rasmi untuk penyewa sebenar.

## Rancangan Versi Seterusnya

- Sambung database kekal seperti Supabase atau PostgreSQL
- Simpan bukti bayaran dalam cloud storage
- Akaun admin berasingan untuk 3 orang admin
- Rekod admin yang menyemak dan mengesahkan bayaran
- Kalendar visual untuk kedua-dua unit
- Block tarikh untuk penyelenggaraan dan kegunaan keluarga
- Notifikasi tempahan baharu kepada admin melalui Telegram atau WhatsApp
- Reminder bayaran baki kepada penyewa
- Laporan pendapatan bulanan mengikut unit
- Gambar homestay, alamat dan pautan Google Maps
- Maklumat bank dan QR DuitNow pada halaman bayaran

## Lesen

Projek persendirian untuk kegunaan Homestay Ibu Ayah.# tamu-homestay-balik-pulau
Homestay Balik Pulau

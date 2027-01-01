import streamlit as st
from datetime import date, timedelta, datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
import urllib.parse
import requests
import uuid
import csv
import io
import calendar as cal_module
import secrets as py_secrets

st.set_page_config(page_title="Tamu Homestay Balik Pulau", layout="centered")

st.markdown("""
<style>
.stApp { background-color: #FAF6EE; }
.block-container { padding-top: 1.2rem; max-width: 760px; }
h1, h2, h3 { color: #14532D !important; }
img { border-radius: 16px; box-shadow: 0 4px 18px rgba(0,0,0,0.15); }
.hero {
    background: linear-gradient(135deg, #14532D, #1E7A46);
    color: white; padding: 28px 22px; border-radius: 20px;
    text-align: center; margin-bottom: 18px;
    box-shadow: 0 6px 20px rgba(20,83,45,0.30);
}
.hero h1 { color: white !important; margin: 0; font-size: 2rem; }
.hero p { margin: 6px 0 0 0; color: #FDE68A; font-size: 1rem; }
a.wa-btn, .wa-btn {
    display: block; text-align: center; background: #25D366; color: white !important;
    padding: 12px; border-radius: 12px; font-weight: 700; text-decoration: none !important;
}
a.wa-btn:hover, .wa-btn:hover { background: #1EBE5B; text-decoration: none !important; }
div[data-testid="stMetric"] {
    background: white; border: 1px solid #E7DFC9; border-radius: 14px;
    padding: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
div[data-testid="stMetricValue"] { color: #14532D; }
.stButton button, .stFormSubmitButton button, .stDownloadButton button {
    background: #14532D; color: white; border-radius: 12px; border: none; font-weight: 700;
}
.stButton button:hover, .stFormSubmitButton button:hover, .stDownloadButton button:hover { background: #1E7A46; color: white; }
.stButton button:disabled {
    background: #D1D5DB !important; color: #374151 !important;
    opacity: 1 !important; cursor: not-allowed;
}
.pay-card {
    background: #FFF7D6; border: 3px solid #F59E0B; border-radius: 18px;
    padding: 22px 16px; text-align: center; margin: 12px 0;
    box-shadow: 0 6px 18px rgba(245,158,11,0.25);
}
.pay-bank { font-size: 1.3rem; font-weight: 800; color: #92400E; letter-spacing: 2px; }
.pay-akaun { font-size: 2rem; font-weight: 900; color: #14532D; letter-spacing: 1px; margin: 8px 0; word-break: break-all; }
.pay-nama { font-size: 1.15rem; font-weight: 700; color: #1F2937; }
.pay-note { font-size: 0.9rem; color: #6B7280; margin-top: 8px; }
.receipt-card {
    background: white; border: 2px dashed #14532D; border-radius: 18px;
    padding: 20px; margin: 14px 0; box-shadow: 0 4px 14px rgba(0,0,0,0.08);
}
.receipt-card h3 { margin-top: 0; text-align: center; }
.cal-wrap { background: white; border: 1px solid #E7DFC9; border-radius: 18px; padding: 16px; margin: 12px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
.cal-title { text-align: center; font-weight: 800; color: #14532D; font-size: 1.1rem; margin-bottom: 10px; }
table.cal { width: 100%; border-collapse: separate; border-spacing: 4px; text-align: center; }
table.cal th { color: #6B7280; font-size: 0.8rem; padding: 4px 0; }
table.cal td { padding: 9px 0; border-radius: 10px; font-weight: 700; font-size: 0.95rem; }
td.kosong { background: #DCFCE7; color: #14532D; }
td.booked { background: #FECACA; color: #991B1B; text-decoration: line-through; }
td.lepas { background: #F3F4F6; color: #9CA3AF; }
td.hari-ini { outline: 3px solid #F59E0B; }
.cal-legend { text-align: center; font-size: 0.85rem; color: #374151; margin-top: 8px; }
</style>
""", unsafe_allow_html=True)

UNITS = {
    "Tamu Homestay Balik Pulau 1": {
        "bilik": "1 Bilik", "maks": 8, "harga": 180,
        "folder_gambar": "assets/balik-pulau-1",
        "lock_key": "lock_balik_pulau_1",
        "location_key": "location_balik_pulau_1",
        "alamat_key": "alamat_balik_pulau_1",
        "landmark_key": "landmark_balik_pulau_1",
    },
    "Tamu Homestay Balik Pulau 2": {
        "bilik": "3 Bilik", "maks": 15, "harga": 280,
        "folder_gambar": "assets/balik-pulau-2",
        "lock_key": "lock_balik_pulau_2",
        "location_key": "location_balik_pulau_2",
        "alamat_key": "alamat_balik_pulau_2",
        "landmark_key": "landmark_balik_pulau_2",
    },
}

BANK_NAMA = st.secrets.get("bank_nama", "")
BANK_AKAUN = st.secrets.get("bank_akaun", "")
BANK_PEMILIK = st.secrets.get("bank_pemilik", "")
ADMIN_1_NAMA = st.secrets.get("admin_1_nama", "Farah")
ADMIN_1_PHONE = st.secrets.get("admin_1_phone", "")
ADMIN_2_NAMA = st.secrets.get("admin_2_nama", "Nisa")
ADMIN_2_PHONE = st.secrets.get("admin_2_phone", "")
CONTACT_1_NAMA = st.secrets.get("contact_1_nama", "")
CONTACT_1_PHONE = st.secrets.get("contact_1_phone", "")
CONTACT_2_NAMA = st.secrets.get("contact_2_nama", "")
CONTACT_2_PHONE = st.secrets.get("contact_2_phone", "")
HOMESTAY_PHONE = st.secrets.get("homestay_phone", "")
SYARIKAT_NAMA = "HARRAZ DREAM ENTERPRISE"
SYARIKAT_NO_PENDAFTARAN = "201303120976 (002224934-H)"
SYARIKAT_ALAMAT = [
    "SD Apartment II, 408, Blk N, No. 3,",
    "Persiaran Meranti PJU 9,",
    "52200 Bdr Sri Damansara, Wilayah Persekutuan",
]
BULAN_NAMA = ["Januari", "Februari", "Mac", "April", "Mei", "Jun",
              "Julai", "Ogos", "September", "Oktober", "November", "Disember"]
STATUS_BATAL = ("Ditolak", "Dibatalkan")
STATUS_PERLU_TINDAKAN = ("Menunggu Semakan", "Menunggu Semakan Bayaran Penuh")
ZON_MY = ZoneInfo("Asia/Kuala_Lumpur")

def hari_ini():
    return datetime.now(ZON_MY).date()

def masa_tempahan(b):
    raw = b.get("created_at")
    if not raw:
        return "-"
    try:
        dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(ZON_MY).strftime("%d/%m/%Y jam %I:%M %p")
    except Exception:
        return "-"

SUPABASE_URL = st.secrets.get("supabase_url", "").rstrip("/")
SUPABASE_KEY = st.secrets.get("supabase_service_key", "")

if "admin" not in st.session_state:
    st.session_state.admin = False
if "last_booking" not in st.session_state:
    st.session_state.last_booking = None
if "status_booking" not in st.session_state:
    st.session_state.status_booking = None
if "kupon_disahkan" not in st.session_state:
    st.session_state.kupon_disahkan = None
if "kupon_baru" not in st.session_state:
    st.session_state.kupon_baru = None

def sb_headers(extra=None):
    h = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
    }
    if extra:
        h.update(extra)
    return h

def normalise(b):
    b = dict(b)
    for k in ["checkin", "checkout"]:
        if isinstance(b.get(k), str):
            b[k] = date.fromisoformat(b[k])
    for k in ["jumlah", "deposit", "baki", "diskaun"]:
        b[k] = float(b.get(k) or 0)
    b["harga_asal"] = float(b["harga_asal"]) if b.get("harga_asal") is not None else b["jumlah"]
    return b

def normalise_kupon(k):
    k = dict(k)
    k["nilai_per_malam"] = float(k.get("nilai_per_malam") or 0)
    if isinstance(k.get("tarikh_luput"), str):
        k["tarikh_luput"] = date.fromisoformat(k["tarikh_luput"])
    return k

def tarikh_bertindih(unit, mula, tamat):
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/bookings",
        headers=sb_headers(),
        params={
            "select": "id",
            "unit": f"eq.{unit}",
            "status": "not.in.(Ditolak,Dibatalkan)",
            "checkin": f"lt.{tamat.isoformat()}",
            "checkout": f"gt.{mula.isoformat()}",
        },
        timeout=20,
    )
    r.raise_for_status()
    return len(r.json()) > 0

def semua_booking():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/bookings",
        headers=sb_headers(),
        params={"select": "*", "order": "checkin.desc"},
        timeout=20,
    )
    r.raise_for_status()
    return [normalise(b) for b in r.json()]

def booking_unit(unit):
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/bookings",
        headers=sb_headers(),
        params={
            "select": "checkin,checkout,status",
            "unit": f"eq.{unit}",
            "status": "not.in.(Ditolak,Dibatalkan)",
        },
        timeout=20,
    )
    r.raise_for_status()
    return [normalise(b) for b in r.json()]

def cari_booking(kod, telefon):
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/bookings",
        headers=sb_headers(),
        params={"select": "*", "kod": f"eq.{kod}", "telefon": f"eq.{telefon}"},
        timeout=20,
    )
    r.raise_for_status()
    data = r.json()
    return normalise(data[0]) if data else None

def cari_kupon(kod):
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/coupons",
        headers=sb_headers(),
        params={"select": "*", "kod": f"eq.{kod}"},
        timeout=20,
    )
    r.raise_for_status()
    data = r.json()
    return normalise_kupon(data[0]) if data else None

def semak_kupon(kod, unit):
    kupon = cari_kupon(kod)
    if not kupon:
        return None, "Kod kupon tidak dijumpai. Sila semak ejaan kod."
    if kupon["digunakan"]:
        return None, "Kod kupon ini telah digunakan."
    if kupon.get("tarikh_luput") and kupon["tarikh_luput"] < hari_ini():
        return None, f'Kod kupon ini telah luput pada {kupon["tarikh_luput"].strftime("%d/%m/%Y")}.'
    if kupon["unit"] not in ("Semua Unit", unit):
        return None, f'Kod kupon ini hanya untuk {kupon["unit"]}.'
    return kupon, None

def semua_kupon():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/coupons",
        headers=sb_headers(),
        params={"select": "*", "order": "created_at.desc"},
        timeout=20,
    )
    r.raise_for_status()
    return [normalise_kupon(k) for k in r.json()]

def jana_kupon(nilai, unit, tarikh_luput):
    aksara = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    for _ in range(10):
        kod = "TAMU-" + "".join(py_secrets.choice(aksara) for _ in range(6))
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/coupons",
            headers=sb_headers({"Prefer": "return=representation"}),
            json={
                "kod": kod,
                "nilai_per_malam": nilai,
                "unit": unit,
                "tarikh_luput": tarikh_luput.isoformat() if tarikh_luput else None,
            },
            timeout=20,
        )
        if r.status_code == 201:
            return normalise_kupon(r.json()[0])
        if r.status_code != 409:
            r.raise_for_status()
    raise RuntimeError("Tidak dapat jana kod kupon unik.")

def tuntut_kupon(kod, unit):
    r = requests.patch(
        f"{SUPABASE_URL}/rest/v1/coupons",
        headers=sb_headers({"Prefer": "return=representation"}),
        params={
            "kod": f"eq.{kod}",
            "digunakan": "eq.false",
            "unit": f'in.("Semua Unit","{unit}")',
            "or": f"(tarikh_luput.is.null,tarikh_luput.gte.{hari_ini().isoformat()})",
        },
        json={
            "digunakan": True,
            "digunakan_pada": datetime.now(timezone.utc).isoformat(),
        },
        timeout=20,
    )
    r.raise_for_status()
    data = r.json()
    return normalise_kupon(data[0]) if data else None

def lepaskan_kupon(kod):
    requests.patch(
        f"{SUPABASE_URL}/rest/v1/coupons",
        headers=sb_headers(),
        params={"kod": f"eq.{kod}"},
        json={"digunakan": False, "booking_id": None, "digunakan_pada": None},
        timeout=20,
    )

def tanda_kupon_booking(kod, booking_id):
    requests.patch(
        f"{SUPABASE_URL}/rest/v1/coupons",
        headers=sb_headers(),
        params={"kod": f"eq.{kod}"},
        json={"booking_id": booking_id},
        timeout=20,
    )

def padam_kupon(kupon_id):
    r = requests.delete(
        f"{SUPABASE_URL}/rest/v1/coupons",
        headers=sb_headers(),
        params={"id": f"eq.{kupon_id}", "digunakan": "eq.false"},
        timeout=20,
    )
    r.raise_for_status()

def upload_resit(path, data, content_type):
    r = requests.post(
        f"{SUPABASE_URL}/storage/v1/object/resit/{path}",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": content_type or "application/octet-stream",
            "x-upsert": "true",
        },
        data=data,
        timeout=30,
    )
    r.raise_for_status()

def download_resit(path):
    r = requests.get(
        f"{SUPABASE_URL}/storage/v1/object/resit/{path}",
        headers={"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"},
        timeout=30,
    )
    r.raise_for_status()
    return r.content

def simpan_booking(data, bukti):
    kod_sementara = f"TMP-{uuid.uuid4().hex[:12]}"
    nama_fail = "".join(c if c.isalnum() or c in "._-" else "_" for c in bukti.name)
    bukti_path = f"{kod_sementara}/{nama_fail}"
    upload_resit(bukti_path, bukti.getvalue(), bukti.type)

    payload = dict(data)
    payload.update({
        "kod": kod_sementara,
        "checkin": data["checkin"].isoformat(),
        "checkout": data["checkout"].isoformat(),
        "bukti_path": bukti_path,
        "bukti_nama": bukti.name,
        "bukti_type": bukti.type,
        "status": "Menunggu Semakan",
    })
    r = requests.post(
        f"{SUPABASE_URL}/rest/v1/bookings",
        headers=sb_headers({"Prefer": "return=representation"}),
        json=payload,
        timeout=20,
    )
    r.raise_for_status()
    booking = normalise(r.json()[0])
    kod = f"THBP-{booking['checkin'].year}-{booking['id']:04d}"
    r2 = requests.patch(
        f"{SUPABASE_URL}/rest/v1/bookings",
        headers=sb_headers({"Prefer": "return=representation"}),
        params={"id": f"eq.{booking['id']}"},
        json={"kod": kod},
        timeout=20,
    )
    r2.raise_for_status()
    return normalise(r2.json()[0])

def update_status(booking_id, status):
    r = requests.patch(
        f"{SUPABASE_URL}/rest/v1/bookings",
        headers=sb_headers(),
        params={"id": f"eq.{booking_id}"},
        json={"status": status},
        timeout=20,
    )
    r.raise_for_status()

def simpan_bukti2(booking, bukti):
    nama_fail = "".join(c if c.isalnum() or c in "._-" else "_" for c in bukti.name)
    bukti2_path = f'{booking["kod"]}/bayaran-penuh-{nama_fail}'
    upload_resit(bukti2_path, bukti.getvalue(), bukti.type)
    r = requests.patch(
        f"{SUPABASE_URL}/rest/v1/bookings",
        headers=sb_headers({"Prefer": "return=representation"}),
        params={"id": f'eq.{booking["id"]}'},
        json={
            "bukti2_path": bukti2_path,
            "bukti2_nama": bukti.name,
            "bukti2_type": bukti.type,
            "status": "Menunggu Semakan Bayaran Penuh",
        },
        timeout=20,
    )
    r.raise_for_status()
    return normalise(r.json()[0])

def bersih_telefon(telefon):
    nombor = "".join(filter(str.isdigit, telefon))
    if nombor.startswith("0"):
        nombor = "6" + nombor
    return nombor

def papar_gambar(unit, info):
    folder = Path(info["folder_gambar"])
    gambar = []
    if folder.exists():
        for pattern in ["*.jpg", "*.jpeg", "*.png"]:
            gambar.extend(sorted(folder.glob(pattern)))
    if gambar:
        st.image(str(gambar[0]), caption=unit, use_container_width=True)
        if len(gambar) > 1:
            with st.expander("Lihat gambar lain"):
                for g in gambar[1:]:
                    st.image(str(g), use_container_width=True)

def papar_kalendar(unit, senarai_booking, key_prefix):
    hari_semasa = hari_ini()
    pilihan_bulan = []
    tahun, bulan = hari_semasa.year, hari_semasa.month
    for _ in range(12):
        pilihan_bulan.append((tahun, bulan))
        bulan += 1
        if bulan > 12:
            bulan = 1
            tahun += 1

    tahun_pilih, bulan_pilih = st.selectbox(
        f"Bulan kalender: {unit}",
        pilihan_bulan,
        format_func=lambda x: f"{BULAN_NAMA[x[1] - 1]} {x[0]}",
        key=f"{key_prefix}_bulan",
    )

    tarikh_booked = set()
    for b in senarai_booking:
        if b.get("unit", unit) != unit or b.get("status") in STATUS_BATAL:
            continue
        d = b["checkin"]
        while d < b["checkout"]:
            tarikh_booked.add(d)
            d += timedelta(days=1)

    minggu = cal_module.Calendar(firstweekday=0).monthdatescalendar(tahun_pilih, bulan_pilih)
    html = [f'<div class="cal-wrap"><div class="cal-title">📅 {unit}<br>{BULAN_NAMA[bulan_pilih - 1]} {tahun_pilih}</div>']
    html.append('<table class="cal"><tr><th>Isn</th><th>Sel</th><th>Rab</th><th>Kha</th><th>Jum</th><th>Sab</th><th>Aha</th></tr>')
    for baris in minggu:
        html.append("<tr>")
        for d in baris:
            if d.month != bulan_pilih:
                html.append("<td></td>")
            else:
                if d < hari_semasa:
                    kelas = "lepas"
                elif d in tarikh_booked:
                    kelas = "booked"
                else:
                    kelas = "kosong"
                if d == hari_semasa:
                    kelas += " hari-ini"
                html.append(f'<td class="{kelas}">{d.day}</td>')
        html.append("</tr>")
    html.append("</table>")
    html.append('<div class="cal-legend">🟩 Kosong &nbsp;•&nbsp; 🟥 Dah booking &nbsp;•&nbsp; ⬜ Tarikh lepas</div></div>')
    st.markdown("".join(html), unsafe_allow_html=True)

def teks_salinan(b):
    baris_diskaun = ""
    if b.get("diskaun"):
        baris_diskaun = (
            f'Harga asal: RM{b["harga_asal"]:,.0f}\n'
            f'Kupon: {b.get("kupon_kod") or "-"}\n'
            f'Diskaun: -RM{b["diskaun"]:,.0f}\n'
        )
    return (
        "SALINAN TEMPAHAN TAMU HOMESTAY BALIK PULAU\n"
        "----------------------------------------\n"
        f'Kod booking: {b["kod"]}\n'
        f'Tempahan dibuat: {masa_tempahan(b)}\n'
        f'Nama: {b["nama"]}\n'
        f'No WhatsApp: {b["telefon"]}\n'
        f'Unit: {b["unit"]}\n'
        f'Bilangan tetamu: {b["tetamu"]} orang\n'
        f'Check-in: {b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM\n'
        f'Check-out: {b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM\n'
        f'Tempoh: {b["malam"]} malam\n'
        + baris_diskaun +
        f'Total: RM{b["jumlah"]:,.0f}\n'
        f'Deposit 50%: RM{b["deposit"]:,.0f}\n'
        f'Baki: RM{b["baki"]:,.0f}\n'
        f'Jenis pembayaran: {b["jenis"]}\n'
        f'Status: {b["status"]}\n'
        "----------------------------------------\n"
        "Alamat, location & no box peti kunci akan diberikan selepas pembayaran penuh dibuat.\n"
        "Sebarang pembatalan setelah pembayaran, TIADA PEMULANGAN. Harap maklum.\n"
        "Terima kasih."
    )

def dah_bayar(b):
    if b["status"] == "Bayaran Penuh Disahkan":
        return b["jumlah"]
    if b["status"] in ("Deposit Disahkan", "Menunggu Semakan Bayaran Penuh"):
        return b["deposit"]
    return 0

def baca_cop():
    fail = Path("assets/cop.jpg")
    if not fail.exists():
        return None
    try:
        data = fail.read_bytes()
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            penanda = data[i + 1]
            if penanda in (0xC0, 0xC1, 0xC2):
                tinggi = int.from_bytes(data[i + 5:i + 7], "big")
                lebar = int.from_bytes(data[i + 7:i + 9], "big")
                komponen = data[i + 9]
                return data, lebar, tinggi, komponen
            panjang = int.from_bytes(data[i + 2:i + 4], "big")
            i += 2 + panjang
    except Exception:
        return None
    return None

def bina_pdf(halaman_aliran, lebar=842, tinggi=595, gambar=None):
    objek = []

    def tambah_objek(kandungan):
        objek.append(kandungan if isinstance(kandungan, bytes) else kandungan.encode("latin-1"))

    mula_muka = 6 if gambar else 5
    jumlah_objek = (mula_muka - 1) + len(halaman_aliran) * 2
    senarai_muka = " ".join(f"{mula_muka + i * 2} 0 R" for i in range(len(halaman_aliran)))
    tambah_objek("<< /Type /Catalog /Pages 2 0 R >>")
    tambah_objek(f"<< /Type /Pages /Kids [{senarai_muka}] /Count {len(halaman_aliran)} >>")
    tambah_objek("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    tambah_objek("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    if gambar:
        data_gambar, lebar_gambar, tinggi_gambar, komponen = gambar
        ruang_warna = "/DeviceGray" if komponen == 1 else "/DeviceRGB"
        tambah_objek(
            f"<< /Type /XObject /Subtype /Image /Width {lebar_gambar} /Height {tinggi_gambar} "
            f"/ColorSpace {ruang_warna} /BitsPerComponent 8 /Filter /DCTDecode "
            f"/Length {len(data_gambar)} >>\nstream\n".encode("latin-1")
            + data_gambar + b"\nendstream"
        )
    for i, aliran in enumerate(halaman_aliran):
        sumber_gambar = " /XObject << /Im1 5 0 R >>" if gambar else ""
        tambah_objek(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {lebar} {tinggi}] "
            f"/Contents {mula_muka + 1 + i * 2} 0 R "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >>{sumber_gambar} >> >>"
        )
        tambah_objek(b"<< /Length " + str(len(aliran)).encode() + b" >>\nstream\n" + aliran + b"\nendstream")

    pdf = bytearray(b"%PDF-1.4\n")
    kedudukan = [0]
    for i, kandungan in enumerate(objek, start=1):
        kedudukan.append(len(pdf))
        pdf += f"{i} 0 obj\n".encode() + kandungan + b"\nendobj\n"
    mula_xref = len(pdf)
    pdf += f"xref\n0 {jumlah_objek + 1}\n".encode()
    pdf += b"0000000000 65535 f \n"
    for pos in kedudukan[1:]:
        pdf += f"{pos:010d} 00000 n \n".encode()
    pdf += (f"trailer\n<< /Size {jumlah_objek + 1} /Root 1 0 R >>\n"
            f"startxref\n{mula_xref}\n%%EOF").encode()
    return bytes(pdf)

def jana_pdf_resit(b):
    def esc(teks):
        teks = str(teks).encode("latin-1", "replace").decode("latin-1")
        return teks.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    HIJAU = "0.078 0.325 0.176"
    HIJAU_GELAP = "0.043 0.227 0.122"
    EMAS = "0.788 0.588 0.118"
    KELABU = "0.42 0.45 0.50"
    GARIS = "0.82 0.82 0.82"

    def teks(aliran, nilai, x, y, saiz=10, tebal=False, warna="0 0 0", kanan=False):
        nilai = str(nilai)
        if kanan:
            x = x - len(nilai) * saiz * 0.52
        font = "F2" if tebal else "F1"
        aliran.append(f"BT /{font} {saiz} Tf {warna} rg {x:.1f} {y} Td ({esc(nilai)}) Tj ET")

    def tarikh_melayu(d):
        return f"{d.day} {BULAN_NAMA[d.month - 1]} {d.year}"

    bayar = dah_bayar(b)
    baki_resit = b["jumlah"] - bayar
    info_unit = UNITS.get(b["unit"], {})
    telefon_syarikat = ADMIN_1_PHONE
    if telefon_syarikat.startswith("60"):
        telefon_syarikat = "+" + telefon_syarikat
    cop = baca_cop()

    aliran = []
    # Letterhead: atas kotak HD sama paras dengan atas nama syarikat (y=796)
    aliran.append(f"{HIJAU_GELAP} rg 50 742 54 54 re f")
    aliran.append(f"{EMAS} rg 50 742 54 3 re f")
    teks(aliran, "HD", 63, 760, saiz=23, tebal=True, warna="1 1 1")
    teks(aliran, "TAMU HOMESTAY", 51, 728, saiz=7.5, tebal=True, warna=HIJAU)
    teks(aliran, "BALIK PULAU", 57, 717, saiz=7.5, warna=EMAS)

    # Blok syarikat di kanan, semua rata kiri pada x yang sama
    blok_x = 340
    teks(aliran, "HARRAZ DREAM", blok_x, 780, saiz=20, tebal=True, warna=HIJAU_GELAP)
    teks(aliran, "E N T E R P R I S E", blok_x, 762, saiz=10.5, tebal=True, warna=EMAS)
    aliran.append(f"{EMAS} rg {blok_x} 754 205 1.5 re f")
    y = 740
    teks(aliran, f"No. Pendaftaran: {SYARIKAT_NO_PENDAFTARAN}", blok_x, y, saiz=8.5, warna=KELABU)
    y -= 12
    for baris_alamat in SYARIKAT_ALAMAT:
        teks(aliran, baris_alamat, blok_x, y, saiz=8.5, warna=KELABU)
        y -= 12
    teks(aliran, f"Telefon: {telefon_syarikat}", blok_x, y, saiz=8.5, warna=KELABU)
    y -= 14
    aliran.append(f"{HIJAU} rg 50 {y} 495 2 re f")
    aliran.append(f"{EMAS} rg 50 {y - 3} 495 1 re f")
    y -= 34

    teks(aliran, "RESIT / BUKTI TEMPAHAN", 50, y, saiz=17, tebal=True, warna=HIJAU)
    y -= 28
    teks(aliran, f'No. Tempahan: {b["kod"]}', 50, y, saiz=10, tebal=True)
    teks(aliran, f"Tarikh Resit: {tarikh_melayu(hari_ini())}", 545, y, saiz=10, kanan=True)
    y -= 32

    teks(aliran, "Nama & Maklumat Pelanggan", 50, y, saiz=11, tebal=True, warna=HIJAU)
    y -= 18
    teks(aliran, f'Nama: {b["nama"]}', 50, y, saiz=10)
    y -= 15
    teks(aliran, f'No. Telefon / WhatsApp: {b["telefon"]}', 50, y, saiz=10)
    y -= 30

    aliran.append(f"{HIJAU} rg 50 {y - 5} 495 22 re f")
    teks(aliran, "Keterangan", 58, y + 2, saiz=10, tebal=True, warna="1 1 1")
    teks(aliran, "Amaun", 537, y + 2, saiz=10, tebal=True, warna="1 1 1", kanan=True)
    y -= 32

    keterangan = [
        (f'Nama Homestay: {b["unit"]}', ""),
        (f'Check-in: {tarikh_melayu(b["checkin"])}, jam 2:00 PM', ""),
        (f'Check-out: {tarikh_melayu(b["checkout"])}, jam 12:00 PM', ""),
        (f'Tempoh Penginapan: {b["malam"]} malam', ""),
        (f'Jenis Unit: {info_unit.get("bilik", "-")}', ""),
        (f'Bilangan Tetamu: {b["tetamu"]} orang', ""),
        ("Jumlah Caj Penginapan", f'RM{b["harga_asal"]:,.2f}'),
    ]
    if b.get("diskaun"):
        keterangan.append((f'Diskaun Kupon {b.get("kupon_kod") or ""}', f'-RM{b["diskaun"]:,.2f}'))

    for label, amaun in keterangan:
        teks(aliran, label, 58, y, saiz=10)
        if amaun:
            teks(aliran, amaun, 537, y, saiz=10, kanan=True)
        aliran.append(f"{GARIS} RG 50 {y - 7} 495 0.5 re S")
        y -= 21

    y -= 6
    aliran.append(f"{HIJAU} rg 50 {y - 6} 495 24 re f")
    teks(aliran, "JUMLAH KESELURUHAN", 58, y + 1, saiz=11, tebal=True, warna="1 1 1")
    teks(aliran, f'RM{b["jumlah"]:,.2f}', 537, y + 1, saiz=11, tebal=True, warna="1 1 1", kanan=True)
    y -= 36

    teks(aliran, "Jumlah Telah Dibayar", 58, y, saiz=10)
    teks(aliran, f"RM{bayar:,.2f}", 537, y, saiz=10, kanan=True)
    y -= 18
    teks(aliran, "Baki Perlu Dibayar", 58, y, saiz=10, tebal=True)
    teks(aliran, f"RM{baki_resit:,.2f}", 537, y, saiz=10, tebal=True, kanan=True)
    y -= 18
    teks(aliran, "Cara Bayaran: Pindahan Bank", 58, y, saiz=10)
    y -= 18
    teks(aliran, f'Status Bayaran: {b["status"]}', 58, y, saiz=10)
    if baki_resit > 0:
        y -= 18
        tarikh_akhir = b["checkin"] - timedelta(days=1)
        teks(aliran, f'Baki perlu dibayar selewat-lewatnya {tarikh_melayu(tarikh_akhir)} '
                     f'(sehari sebelum check-in).', 58, y, saiz=10, tebal=True, warna=HIJAU)
    y -= 34

    teks(aliran, "Syarat & Nota", 50, y, saiz=10, tebal=True, warna=HIJAU)
    y -= 15
    teks(aliran, "1. Sebarang pembatalan setelah pembayaran, tiada pemulangan.", 50, y, saiz=9, warna=KELABU)
    y -= 13
    teks(aliran, "2. Alamat, location dan no. box peti kunci akan diberikan selepas", 50, y, saiz=9, warna=KELABU)
    y -= 13
    teks(aliran, "    pembayaran penuh dibuat.", 50, y, saiz=9, warna=KELABU)
    y -= 13
    teks(aliran, "3. Resit ini dijana secara automatik oleh sistem tempahan.", 50, y, saiz=9, warna=KELABU)
    y -= 22
    teks(aliran, "Terima kasih kerana memilih Tamu Homestay Balik Pulau.", 50, y, saiz=9, warna=KELABU)

    # Cop syarikat di bawah kanan, atas tulisan Cop & Tandatangan Sah
    if cop:
        _, lebar_cop, tinggi_cop, _ = cop
        papar_lebar = 150
        papar_tinggi = papar_lebar * tinggi_cop / lebar_cop
        if papar_tinggi > 150:
            papar_tinggi = 150
            papar_lebar = papar_tinggi * lebar_cop / tinggi_cop
        cop_x = 545 - papar_lebar
        cop_y = 62
        aliran.append(f"q {papar_lebar:.1f} 0 0 {papar_tinggi:.1f} {cop_x:.1f} {cop_y} cm /Im1 Do Q")
        teks(aliran, "Cop & Tandatangan Sah",
             470 + len("Cop & Tandatangan Sah") * 9 * 0.26, 46,
             saiz=9, warna=KELABU, kanan=True)
    else:
        kotak_y = 70
        aliran.append(f"{HIJAU} RG 345 {kotak_y} 200 92 re S")
        aliran.append(f"{EMAS} rg 345 {kotak_y + 89} 200 3 re f")
        teks(aliran, "HARRAZ DREAM ENTERPRISE",
             445 + len("HARRAZ DREAM ENTERPRISE") * 8.5 * 0.26, kotak_y + 68,
             saiz=8.5, tebal=True, warna=HIJAU, kanan=True)
        teks(aliran, SYARIKAT_NO_PENDAFTARAN,
             445 + len(SYARIKAT_NO_PENDAFTARAN) * 8 * 0.26, kotak_y + 54,
             saiz=8, warna=KELABU, kanan=True)
        teks(aliran, "Cop & Tandatangan Sah",
             445 + len("Cop & Tandatangan Sah") * 9 * 0.26, kotak_y + 16,
             saiz=9, warna=KELABU, kanan=True)

    return bina_pdf(["\n".join(aliran).encode("latin-1")], lebar=595, tinggi=842, gambar=cop)

def jana_pdf_report(bulan, tahun, unit_pilih, report):
    def esc(teks):
        teks = str(teks).encode("latin-1", "replace").decode("latin-1")
        return teks.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    HIJAU = "0.078 0.325 0.176"
    HIJAU_CERAH = "0.863 0.988 0.906"
    EMAS = "0.992 0.902 0.541"
    KELABU = "0.42 0.45 0.50"
    GARIS = "0.85 0.82 0.74"

    total_jualan = sum(b["jumlah"] for b in report)
    total_diterima = sum(dah_bayar(b) for b in report)
    total_baki = total_jualan - total_diterima
    total_malam = sum(b["malam"] for b in report)

    kolum = [
        ("Kod Booking", 35, 88, "L"),
        ("Nama", 123, 100, "L"),
        ("No Tel", 223, 78, "L"),
        ("Unit", 301, 40, "C"),
        ("Check-in", 341, 60, "C"),
        ("Check-out", 401, 60, "C"),
        ("Malam", 461, 36, "C"),
        ("Total (RM)", 497, 58, "R"),
        ("Dah Bayar (RM)", 555, 72, "R"),
        ("Baki (RM)", 627, 52, "R"),
        ("Status", 679, 128, "L"),
    ]

    def teks_kolum(aliran, nilai, kol, y, saiz=8, tebal=False, warna="0 0 0"):
        tajuk, x, lebar, jajaran = kol
        nilai = str(nilai)
        maks_aksara = max(4, int(lebar / (saiz * 0.52)))
        if len(nilai) > maks_aksara:
            nilai = nilai[:maks_aksara - 1] + "."
        anggaran_lebar = len(nilai) * saiz * 0.52
        if jajaran == "R":
            tx = x + lebar - anggaran_lebar - 4
        elif jajaran == "C":
            tx = x + (lebar - anggaran_lebar) / 2
        else:
            tx = x + 4
        font = "F2" if tebal else "F1"
        aliran.append(f"BT /{font} {saiz} Tf {warna} rg {tx:.1f} {y} Td ({esc(nilai)}) Tj ET")

    def kepala_jadual(aliran, y):
        aliran.append(f"{HIJAU} rg 35 {y - 5} 772 20 re f")
        for kol in kolum:
            teks_kolum(aliran, kol[0], kol, y + 2, saiz=8, tebal=True, warna="1 1 1")
        return y - 24

    halaman_aliran = []
    kumpulan = []
    baki_senarai = list(report)
    kumpulan.append(baki_senarai[:15])
    baki_senarai = baki_senarai[15:]
    while baki_senarai:
        kumpulan.append(baki_senarai[:20])
        baki_senarai = baki_senarai[20:]
    if not kumpulan:
        kumpulan = [[]]
    jumlah_halaman = len(kumpulan)

    for no_halaman, senarai in enumerate(kumpulan, start=1):
        aliran = []
        aliran.append(f"{HIJAU} rg 0 505 842 90 re f")
        aliran.append(f"BT /F2 19 Tf 1 1 1 rg 35 558 Td (TAMU HOMESTAY BALIK PULAU) Tj ET")
        aliran.append(f"BT /F1 12 Tf {EMAS} rg 35 536 Td (Report Bulanan - {esc(BULAN_NAMA[bulan - 1])} {tahun}) Tj ET")
        aliran.append(f"BT /F1 9 Tf 1 1 1 rg 35 519 Td (Unit: {esc(unit_pilih)}    |    Dijana pada {hari_ini().strftime('%d/%m/%Y')}) Tj ET")

        y = 478
        if no_halaman == 1:
            aliran.append(f"{HIJAU_CERAH} rg 35 {y - 62} 772 78 re f")
            aliran.append(f"{GARIS} RG 35 {y - 62} 772 78 re S")
            ringkasan = [
                ("Jumlah Booking", str(len(report))),
                ("Jumlah Malam", str(total_malam)),
                ("Total Jualan", f"RM{total_jualan:,.0f}"),
                ("Jumlah Bayaran Diterima", f"RM{total_diterima:,.0f}"),
                ("Baki Belum Bayar", f"RM{total_baki:,.0f}"),
            ]
            lebar_kotak = 772 / len(ringkasan)
            for i, (label, nilai) in enumerate(ringkasan):
                x = 35 + i * lebar_kotak
                aliran.append(f"BT /F1 8 Tf {KELABU} rg {x + 12:.0f} {y - 6} Td ({esc(label)}) Tj ET")
                aliran.append(f"BT /F2 14 Tf {HIJAU} rg {x + 12:.0f} {y - 30} Td ({esc(nilai)}) Tj ET")
            y -= 92

        aliran.append(f"BT /F2 12 Tf {HIJAU} rg 35 {y + 8} Td (Senarai Tempahan) Tj ET")
        y = kepala_jadual(aliran, y - 12)

        for i, b in enumerate(senarai):
            if i % 2 == 1:
                aliran.append(f"0.98 0.96 0.92 rg 35 {y - 5} 772 19 re f")
            aliran.append(f"{GARIS} RG 35 {y - 5} 772 19 re S")
            bayar = dah_bayar(b)
            nilai_baris = [
                b["kod"], b["nama"], b["telefon"],
                b["unit"].replace("Tamu Homestay Balik Pulau", "Unit"),
                b["checkin"].strftime("%d/%m/%Y"),
                b["checkout"].strftime("%d/%m/%Y"),
                b["malam"],
                f'{b["jumlah"]:,.0f}', f"{bayar:,.0f}",
                f'{b["jumlah"] - bayar:,.0f}', b["status"],
            ]
            for nilai, kol in zip(nilai_baris, kolum):
                teks_kolum(aliran, nilai, kol, y + 1, saiz=8)
            y -= 19

        if no_halaman == jumlah_halaman:
            aliran.append(f"{HIJAU} rg 35 {y - 6} 772 21 re f")
            teks_kolum(aliran, "JUMLAH", kolum[1], y + 1, saiz=9, tebal=True, warna="1 1 1")
            teks_kolum(aliran, total_malam, kolum[6], y + 1, saiz=9, tebal=True, warna="1 1 1")
            teks_kolum(aliran, f"{total_jualan:,.0f}", kolum[7], y + 1, saiz=9, tebal=True, warna="1 1 1")
            teks_kolum(aliran, f"{total_diterima:,.0f}", kolum[8], y + 1, saiz=9, tebal=True, warna="1 1 1")
            teks_kolum(aliran, f"{total_baki:,.0f}", kolum[9], y + 1, saiz=9, tebal=True, warna="1 1 1")
            y -= 42
            aliran.append(f"BT /F1 8 Tf {KELABU} rg 35 {y} Td "
                          f"(Nota: Jumlah Bayaran Diterima ialah deposit dan bayaran penuh yang telah disahkan "
                          f"untuk tempahan check-in bulan ini.) Tj ET")

        aliran.append(f"BT /F1 8 Tf {KELABU} rg 760 24 Td (Muka {no_halaman} / {jumlah_halaman}) Tj ET")
        halaman_aliran.append("\n".join(aliran).encode("latin-1"))

    return bina_pdf(halaman_aliran)

def ringkasan_tahunan(bookings, tahun, unit_pilih):
    baris_bulan = []
    for bulan in range(1, 13):
        senarai = [b for b in bookings
                   if b["checkin"].year == tahun
                   and b["checkin"].month == bulan
                   and b["status"] not in STATUS_BATAL
                   and (unit_pilih == "Semua Unit" or b["unit"] == unit_pilih)]
        jualan = sum(b["jumlah"] for b in senarai)
        diterima = sum(dah_bayar(b) for b in senarai)
        baris_bulan.append({
            "bulan": BULAN_NAMA[bulan - 1],
            "booking": len(senarai),
            "malam": sum(b["malam"] for b in senarai),
            "jualan": jualan,
            "diterima": diterima,
            "baki": jualan - diterima,
        })
    return baris_bulan

def jana_pdf_report_tahunan(tahun, unit_pilih, baris_bulan):
    def esc(teks):
        teks = str(teks).encode("latin-1", "replace").decode("latin-1")
        return teks.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    HIJAU = "0.078 0.325 0.176"
    HIJAU_CERAH = "0.863 0.988 0.906"
    EMAS = "0.992 0.902 0.541"
    KELABU = "0.42 0.45 0.50"
    GARIS = "0.85 0.82 0.74"

    total_booking = sum(r["booking"] for r in baris_bulan)
    total_malam = sum(r["malam"] for r in baris_bulan)
    total_jualan = sum(r["jualan"] for r in baris_bulan)
    total_diterima = sum(r["diterima"] for r in baris_bulan)
    total_baki = total_jualan - total_diterima

    kolum = [
        ("Bulan", 35, 150, "L"),
        ("Jumlah Booking", 185, 110, "C"),
        ("Jumlah Malam", 295, 110, "C"),
        ("Total Jualan (RM)", 405, 140, "R"),
        ("Bayaran Diterima (RM)", 545, 150, "R"),
        ("Baki (RM)", 695, 112, "R"),
    ]

    def teks_kolum(aliran, nilai, kol, y, saiz=9, tebal=False, warna="0 0 0"):
        tajuk, x, lebar, jajaran = kol
        nilai = str(nilai)
        anggaran_lebar = len(nilai) * saiz * 0.52
        if jajaran == "R":
            tx = x + lebar - anggaran_lebar - 6
        elif jajaran == "C":
            tx = x + (lebar - anggaran_lebar) / 2
        else:
            tx = x + 6
        font = "F2" if tebal else "F1"
        aliran.append(f"BT /{font} {saiz} Tf {warna} rg {tx:.1f} {y} Td ({esc(nilai)}) Tj ET")

    aliran = []
    aliran.append(f"{HIJAU} rg 0 505 842 90 re f")
    aliran.append(f"BT /F2 19 Tf 1 1 1 rg 35 558 Td (TAMU HOMESTAY BALIK PULAU) Tj ET")
    aliran.append(f"BT /F1 12 Tf {EMAS} rg 35 536 Td (Report Tahunan - {tahun}) Tj ET")
    aliran.append(f"BT /F1 9 Tf 1 1 1 rg 35 519 Td (Unit: {esc(unit_pilih)}    |    Dijana pada {hari_ini().strftime('%d/%m/%Y')}) Tj ET")

    y = 478
    aliran.append(f"{HIJAU_CERAH} rg 35 {y - 62} 772 78 re f")
    aliran.append(f"{GARIS} RG 35 {y - 62} 772 78 re S")
    ringkasan = [
        ("Jumlah Booking", str(total_booking)),
        ("Jumlah Malam", str(total_malam)),
        ("Total Jualan", f"RM{total_jualan:,.0f}"),
        ("Jumlah Bayaran Diterima", f"RM{total_diterima:,.0f}"),
        ("Baki Belum Bayar", f"RM{total_baki:,.0f}"),
    ]
    lebar_kotak = 772 / len(ringkasan)
    for i, (label, nilai) in enumerate(ringkasan):
        x = 35 + i * lebar_kotak
        aliran.append(f"BT /F1 8 Tf {KELABU} rg {x + 12:.0f} {y - 6} Td ({esc(label)}) Tj ET")
        aliran.append(f"BT /F2 14 Tf {HIJAU} rg {x + 12:.0f} {y - 30} Td ({esc(nilai)}) Tj ET")
    y -= 92

    aliran.append(f"BT /F2 12 Tf {HIJAU} rg 35 {y + 8} Td (Ringkasan Mengikut Bulan) Tj ET")
    y -= 12
    aliran.append(f"{HIJAU} rg 35 {y - 5} 772 20 re f")
    for kol in kolum:
        teks_kolum(aliran, kol[0], kol, y + 2, saiz=9, tebal=True, warna="1 1 1")
    y -= 24

    for i, r in enumerate(baris_bulan):
        if i % 2 == 1:
            aliran.append(f"0.98 0.96 0.92 rg 35 {y - 5} 772 19 re f")
        aliran.append(f"{GARIS} RG 35 {y - 5} 772 19 re S")
        nilai_baris = [
            r["bulan"], r["booking"], r["malam"],
            f'{r["jualan"]:,.0f}', f'{r["diterima"]:,.0f}', f'{r["baki"]:,.0f}',
        ]
        for nilai, kol in zip(nilai_baris, kolum):
            teks_kolum(aliran, nilai, kol, y + 1, saiz=9)
        y -= 19

    aliran.append(f"{HIJAU} rg 35 {y - 6} 772 21 re f")
    jumlah_baris = ["JUMLAH SETAHUN", total_booking, total_malam,
                    f"{total_jualan:,.0f}", f"{total_diterima:,.0f}", f"{total_baki:,.0f}"]
    for nilai, kol in zip(jumlah_baris, kolum):
        teks_kolum(aliran, nilai, kol, y + 1, saiz=9, tebal=True, warna="1 1 1")
    y -= 42
    aliran.append(f"BT /F1 8 Tf {KELABU} rg 35 {y} Td "
                  f"(Nota: Setiap bulan dikira ikut bulan check-in. Jumlah Bayaran Diterima ialah deposit dan "
                  f"bayaran penuh yang telah disahkan.) Tj ET")
    aliran.append(f"BT /F1 8 Tf {KELABU} rg 760 24 Td (Muka 1 / 1) Tj ET")

    return bina_pdf(["\n".join(aliran).encode("latin-1")])

st.markdown("""
<div class="hero">
  <h1>🏡 Tamu Homestay Balik Pulau</h1>
  <p>Balik Pulau, Pulau Pinang</p>
  <p>Check-in 2:00 PM &nbsp;•&nbsp; Check-out 12:00 PM</p>
</div>
""", unsafe_allow_html=True)
st.write("Terima kasih sudi membuat tempahan. Sila lengkapkan tempahan Tuan/Puan di bawah.")

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Supabase belum disambung. Sila isi supabase_url dan supabase_service_key dalam Streamlit Secrets.")
    st.stop()

tab_tempah, tab_status, tab_admin = st.tabs(["Tempah", "Semak Status", "Admin"])

with tab_tempah:
    unit = st.selectbox("Pilih homestay", list(UNITS.keys()))
    info = UNITS[unit]
    st.success(f'🛏️ {info["bilik"]} &nbsp;•&nbsp; 👥 Maksimum {info["maks"]} orang &nbsp;•&nbsp; 💰 RM{info["harga"]} / malam &nbsp;•&nbsp; Harga sama 7 hari seminggu')

    papar_gambar(unit, info)

    st.subheader("📅 Semak Tarikh Kosong")
    try:
        papar_kalendar(unit, booking_unit(unit), "tempah")
    except Exception:
        st.warning("Kalender tidak dapat dimuatkan buat masa ini.")

    col1, col2 = st.columns(2)
    checkin = col1.date_input("Check-in", min_value=hari_ini())
    checkout = col2.date_input("Check-out", min_value=checkin + timedelta(days=1), value=checkin + timedelta(days=1))

    malam = (checkout - checkin).days
    harga_asal = malam * info["harga"]

    st.subheader("🎟️ Kupon Diskaun")
    kc1, kc2 = st.columns([2, 1])
    kod_kupon_input = kc1.text_input("Kod kupon (jika ada)", placeholder="Contoh TAMU-7K4P9X")
    kc2.write("")
    kc2.write("")
    if kc2.button("Semak Kupon", use_container_width=True):
        kod_bersih = kod_kupon_input.strip().upper()
        if not kod_bersih:
            st.session_state.kupon_disahkan = None
            st.warning("Sila masukkan kod kupon dahulu.")
        else:
            try:
                kupon, ralat = semak_kupon(kod_bersih, unit)
                if ralat:
                    st.session_state.kupon_disahkan = None
                    st.error(ralat)
                else:
                    st.session_state.kupon_disahkan = kupon
            except Exception:
                st.session_state.kupon_disahkan = None
                st.error("Tidak dapat semak kupon buat masa ini. Sila cuba lagi.")

    kupon_sah = st.session_state.kupon_disahkan
    if kupon_sah and kupon_sah["unit"] not in ("Semua Unit", unit):
        st.warning(f'Kupon {kupon_sah["kod"]} hanya untuk {kupon_sah["unit"]}, jadi diskaun tidak dipakai untuk unit ini.')
        kupon_sah = None

    diskaun = 0
    if kupon_sah:
        diskaun = min(harga_asal, kupon_sah["nilai_per_malam"] * malam)
        st.success(f'✅ Kupon {kupon_sah["kod"]} diterima: diskaun RM{kupon_sah["nilai_per_malam"]:,.0f} x {malam} malam = RM{diskaun:,.0f}.')
        if st.button("Buang Kupon"):
            st.session_state.kupon_disahkan = None
            st.rerun()

    jumlah = harga_asal - diskaun
    deposit = jumlah * 0.5
    baki = jumlah - deposit

    st.subheader("Ringkasan Tempahan")
    st.write(f"Unit: **{unit}**")
    st.write(f"Check-in: **{checkin.strftime('%d/%m/%Y')} jam 2:00 PM**")
    st.write(f"Check-out: **{checkout.strftime('%d/%m/%Y')} jam 12:00 PM**")
    st.write(f"Tempoh: **{malam} malam**")
    if diskaun:
        st.write(f'Harga asal: **RM{harga_asal:,.0f}**')
        st.write(f'Diskaun kupon {kupon_sah["kod"]}: **-RM{diskaun:,.0f}**')

    m1, m2, m3 = st.columns(3)
    m1.metric("Total", f"RM{jumlah:,.0f}")
    m2.metric("Deposit 50%", f"RM{deposit:,.0f}")
    m3.metric("Baki", f"RM{baki:,.0f}")

    st.subheader("💳 Maklumat Pembayaran")
    st.write("Untuk locked tarikh, boleh bank in ke akaun berikut:")
    st.markdown(f"""
    <div class="pay-card">
      <div class="pay-bank">{BANK_NAMA}</div>
      <div class="pay-akaun">{BANK_AKAUN}</div>
      <div class="pay-nama">{BANK_PEMILIK}</div>
      <div class="pay-note">Sila semak nombor akaun sebelum transfer</div>
    </div>
    """, unsafe_allow_html=True)
    st.caption("Tekan ikon copy di kotak bawah untuk copy nombor akaun:")
    st.code(BANK_AKAUN, language=None)
    st.write("Pembayaran DEPOSIT 50% boleh dilakukan untuk locked tarikh dan FULL PAYMENT sehari sebelum check-in.")
    st.write("Alamat, location & no box peti kunci akan diberikan selepas pembayaran penuh dibuat.")
    st.warning("Sebarang pembatalan setelah pembayaran, TIADA PEMULANGAN. Harap maklum.")
    st.write("Kami dahulukan LOCKED with payment.")

    mesej_admin = (
        f"Assalamualaikum, saya nak tanya {unit}.\n"
        f"Check-in: {checkin.strftime('%d/%m/%Y')}\n"
        f"Check-out: {checkout.strftime('%d/%m/%Y')}\n"
        f"Total: RM{jumlah:,.0f}, Deposit 50%: RM{deposit:,.0f}"
    )
    if diskaun:
        mesej_admin += f'\nKupon: {kupon_sah["kod"]} (diskaun RM{diskaun:,.0f})'
    st.write("Sebarang pertanyaan, WhatsApp admin:")
    col_admin1, col_admin2 = st.columns(2)
    col_admin1.markdown(
        f'<a class="wa-btn" href="https://wa.me/{ADMIN_1_PHONE}?text={urllib.parse.quote(mesej_admin)}" target="_blank">💬 WhatsApp Admin 1</a>',
        unsafe_allow_html=True,
    )
    col_admin2.markdown(
        f'<a class="wa-btn" href="https://wa.me/{ADMIN_2_PHONE}?text={urllib.parse.quote(mesej_admin)}" target="_blank">💬 WhatsApp Admin 2</a>',
        unsafe_allow_html=True,
    )

    try:
        bertindih = tarikh_bertindih(unit, checkin, checkout)
    except Exception:
        bertindih = False
        st.error("Tidak dapat semak tarikh buat masa ini. Sila cuba lagi.")

    baru_booking_sama = (
        st.session_state.last_booking
        and st.session_state.last_booking["unit"] == unit
        and st.session_state.last_booking["checkin"] == checkin
        and st.session_state.last_booking["checkout"] == checkout
    )

    if bertindih and not baru_booking_sama:
        st.error("Maaf, tarikh ini sudah ditempah untuk unit tersebut. Sila pilih tarikh lain.")
    else:
        st.subheader("Borang Tempahan")
        with st.form("borang_tempahan"):
            nama = st.text_input("Nama")
            telefon = st.text_input("No Tel / WhatsApp, contoh 60123456789")
            tetamu = st.number_input("Bilangan tetamu", min_value=1, max_value=info["maks"], value=2)
            jenis = st.radio("Jenis pembayaran", ["Deposit 50%", "Bayaran Penuh"])
            bukti = st.file_uploader("Upload resit pembayaran", type=["jpg", "jpeg", "png", "pdf"])
            setuju = st.checkbox("Saya faham pembatalan selepas pembayaran tiada pemulangan.")
            hantar = st.form_submit_button("Hantar Tempahan")

        if hantar:
            telefon_bersih = bersih_telefon(telefon)
            if not nama.strip():
                st.error("Sila isi nama.")
            elif len(telefon_bersih) < 10:
                st.error("Sila isi nombor WhatsApp yang betul.")
            elif bukti is None:
                st.error("Sila upload resit pembayaran.")
            elif not setuju:
                st.error("Sila tanda kotak persetujuan dahulu.")
            elif kod_kupon_input.strip() and not kupon_sah:
                st.error("Kod kupon belum disahkan. Sila tekan Semak Kupon dahulu, atau kosongkan kotak kupon.")
            elif tarikh_bertindih(unit, checkin, checkout):
                st.error("Maaf, tarikh ini baru sahaja ditempah. Sila pilih tarikh lain.")
            else:
                kupon_dituntut = None
                kupon_gagal = False
                if kupon_sah:
                    try:
                        kupon_dituntut = tuntut_kupon(kupon_sah["kod"], unit)
                    except Exception:
                        kupon_dituntut = None
                    if not kupon_dituntut:
                        kupon_gagal = True
                        st.session_state.kupon_disahkan = None
                        st.error("Maaf, kupon ini baru sahaja digunakan atau telah luput. Sila semak semula jumlah bayaran.")
                if not kupon_gagal:
                    try:
                        with st.spinner("Sedang simpan tempahan..."):
                            booking_baru = simpan_booking({
                                "unit": unit, "nama": nama.strip(),
                                "telefon": telefon_bersih, "tetamu": int(tetamu),
                                "checkin": checkin, "checkout": checkout, "malam": malam,
                                "harga_asal": harga_asal, "diskaun": diskaun,
                                "kupon_kod": kupon_sah["kod"] if kupon_sah else None,
                                "jumlah": jumlah, "deposit": deposit, "baki": baki,
                                "jenis": jenis,
                            }, bukti)
                        if kupon_dituntut:
                            tanda_kupon_booking(kupon_dituntut["kod"], booking_baru["id"])
                        st.session_state.kupon_disahkan = None
                        st.session_state.last_booking = booking_baru
                        st.rerun()
                    except Exception as e:
                        if kupon_dituntut:
                            try:
                                lepaskan_kupon(kupon_dituntut["kod"])
                            except Exception:
                                pass
                        st.error("Tempahan gagal disimpan. Sila WhatsApp admin.")
                        st.caption(str(e))

    if st.session_state.last_booking:
        b = st.session_state.last_booking
        salinan = teks_salinan(b)
        baris_diskaun_html = ""
        if b.get("diskaun"):
            baris_diskaun_html = (
                f'<b>Harga asal:</b> RM{b["harga_asal"]:,.0f} &nbsp;•&nbsp; '
                f'<b>Diskaun kupon {b.get("kupon_kod") or ""}:</b> -RM{b["diskaun"]:,.0f}<br>'
            )
        st.success("Tempahan diterima dan telah disimpan. Terima kasih.")
        st.markdown(f"""
        <div class="receipt-card">
          <h3>🧾 Salinan Tempahan Anda</h3>
          <p><b>Kod booking:</b> {b["kod"]}<br>
          <b>Tempahan dibuat:</b> {masa_tempahan(b)}<br>
          <b>Nama:</b> {b["nama"]}<br>
          <b>Unit:</b> {b["unit"]}<br>
          <b>Check-in:</b> {b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM<br>
          <b>Check-out:</b> {b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM<br>
          {baris_diskaun_html}
          <b>Total:</b> RM{b["jumlah"]:,.0f} &nbsp;•&nbsp; <b>Deposit:</b> RM{b["deposit"]:,.0f} &nbsp;•&nbsp; <b>Baki:</b> RM{b["baki"]:,.0f}<br>
          <b>Status:</b> {b["status"]}</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("Sila hantar salinan ini kepada admin melalui WhatsApp untuk pengesahan, atau download untuk simpanan anda:")
        mesej_salinan = "Assalamualaikum admin, saya baru buat tempahan.\n\n" + salinan
        c1, c2 = st.columns(2)
        c1.markdown(
            f'<a class="wa-btn" href="https://wa.me/{ADMIN_1_PHONE}?text={urllib.parse.quote(mesej_salinan)}" target="_blank">💬 Hantar ke Admin 1</a>',
            unsafe_allow_html=True,
        )
        c2.markdown(
            f'<a class="wa-btn" href="https://wa.me/{ADMIN_2_PHONE}?text={urllib.parse.quote(mesej_salinan)}" target="_blank">💬 Hantar ke Admin 2</a>',
            unsafe_allow_html=True,
        )
        st.download_button(
            "⬇️ Download Salinan Booking",
            data=salinan,
            file_name=f'salinan-{b["kod"]}.txt',
            mime="text/plain",
            use_container_width=True,
        )
        st.caption("Admin akan menyemak resit pembayaran. Sila simpan kod booking ini untuk semak status.")

with tab_status:
    st.subheader("Semak Status Tempahan")
    kod_semak = st.text_input("Kod booking", placeholder="Contoh THBP-2027-0001")
    tel_semak = st.text_input("No WhatsApp", placeholder="Contoh 60123456789")

    if st.button("Semak Status"):
        tel_bersih = bersih_telefon(tel_semak)
        try:
            st.session_state.status_booking = cari_booking(kod_semak.strip().upper(), tel_bersih)
        except Exception:
            st.session_state.status_booking = None
            st.error("Tidak dapat semak buat masa ini. Sila cuba lagi.")

    b = st.session_state.status_booking
    if b:
        st.success("Tempahan dijumpai.")
        st.write(f'Kod booking: **{b["kod"]}**')
        st.write(f'Tempahan dibuat: **{masa_tempahan(b)}**')
        st.write(f'Unit: **{b["unit"]}**')
        st.write(f'Nama: **{b["nama"]}**')
        st.write(f'Check-in: **{b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM**')
        st.write(f'Check-out: **{b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM**')
        if b.get("diskaun"):
            st.write(f'Harga asal: **RM{b["harga_asal"]:,.0f}**')
            st.write(f'Diskaun kupon {b.get("kupon_kod") or ""}: **-RM{b["diskaun"]:,.0f}**')
        st.write(f'Total: **RM{b["jumlah"]:,.0f}**')
        st.write(f'Deposit 50%: **RM{b["deposit"]:,.0f}**')
        st.write(f'Baki: **RM{b["baki"]:,.0f}**')
        st.write(f'Jenis pembayaran: **{b["jenis"]}**')
        st.write(f'Status: **{b["status"]}**')

        if b["status"] in STATUS_BATAL:
            st.error("Tempahan ini telah dibatalkan. Sila hubungi admin untuk maklumat lanjut.")
            mesej = f'Assalamualaikum admin, saya {b["nama"]} ({b["kod"]}). Tempahan saya status Dibatalkan, mohon penjelasan. Terima kasih.'
            c1, c2 = st.columns(2)
            c1.markdown(f'<a class="wa-btn" href="https://wa.me/{ADMIN_1_PHONE}?text={urllib.parse.quote(mesej)}" target="_blank">💬 WhatsApp Admin 1</a>', unsafe_allow_html=True)
            c2.markdown(f'<a class="wa-btn" href="https://wa.me/{ADMIN_2_PHONE}?text={urllib.parse.quote(mesej)}" target="_blank">💬 WhatsApp Admin 2</a>', unsafe_allow_html=True)
        elif b["status"] == "Menunggu Semakan":
            if b["jenis"] == "Bayaran Penuh":
                st.info("Admin sedang menyemak resit bayaran penuh anda.")
            else:
                st.info("Admin sedang menyemak resit deposit anda. Selepas deposit disahkan, ruangan upload bayaran penuh akan dibuka di sini.")
        elif b["status"] == "Deposit Disahkan":
            st.subheader("💳 Bayaran Penuh Baki")
            st.markdown(f"""
            <div class="pay-card">
              <div class="pay-bank">{BANK_NAMA}</div>
              <div class="pay-akaun">{BANK_AKAUN}</div>
              <div class="pay-nama">{BANK_PEMILIK}</div>
              <div class="pay-note">Baki perlu dibayar: <b>RM{b["baki"]:,.0f}</b></div>
            </div>
            """, unsafe_allow_html=True)
            st.caption("Tekan ikon copy di kotak bawah untuk copy nombor akaun:")
            st.code(BANK_AKAUN, language=None)
            with st.form("borang_bayaran_penuh"):
                bukti2 = st.file_uploader("Upload resit bayaran penuh", type=["jpg", "jpeg", "png", "pdf"])
                hantar2 = st.form_submit_button("Hantar Bukti Bayaran Penuh")
            if hantar2:
                if bukti2 is None:
                    st.error("Sila upload resit bayaran penuh.")
                else:
                    try:
                        with st.spinner("Sedang simpan resit..."):
                            st.session_state.status_booking = simpan_bukti2(b, bukti2)
                        st.rerun()
                    except Exception as e:
                        st.error("Resit gagal disimpan. Sila WhatsApp admin.")
                        st.caption(str(e))
        elif b["status"] == "Menunggu Semakan Bayaran Penuh":
            st.info("Resit bayaran penuh telah diterima. Admin sedang menyemak.")
            mesej = (
                f'Assalamualaikum admin, saya {b["nama"]} ({b["kod"]}) '
                f'baru upload resit bayaran penuh baki RM{b["baki"]:,.0f} '
                f'untuk {b["unit"]}, check-in {b["checkin"].strftime("%d/%m/%Y")}. '
                "Mohon semak. Terima kasih."
            )
            c1, c2 = st.columns(2)
            c1.markdown(f'<a class="wa-btn" href="https://wa.me/{ADMIN_1_PHONE}?text={urllib.parse.quote(mesej)}" target="_blank">💬 Alert Admin 1</a>', unsafe_allow_html=True)
            c2.markdown(f'<a class="wa-btn" href="https://wa.me/{ADMIN_2_PHONE}?text={urllib.parse.quote(mesej)}" target="_blank">💬 Alert Admin 2</a>', unsafe_allow_html=True)
        elif b["status"] == "Bayaran Penuh Disahkan":
            st.success("Bayaran penuh telah disahkan. Admin akan memberikan alamat, location dan no box peti kunci melalui WhatsApp.")
    elif kod_semak.strip():
        st.error("Kod booking atau nombor WhatsApp tidak dijumpai.")

with tab_admin:
    st.subheader("Admin")
    if not st.session_state.admin:
        password = st.text_input("Password admin", type="password")
        if st.button("Login Admin"):
            if password and password == st.secrets.get("admin_password", ""):
                st.session_state.admin = True
                st.rerun()
            else:
                st.error("Password salah.")
    else:
        st.success("Login sebagai admin.")
        if st.button("Logout"):
            st.session_state.admin = False
            st.rerun()

        try:
            bookings = semua_booking()
        except Exception as e:
            bookings = []
            st.error("Tidak dapat baca database.")
            st.caption(str(e))

        st.subheader("📅 Kalender Booking")
        for idx, unit_nama in enumerate(UNITS):
            papar_kalendar(unit_nama, bookings, f"admin{idx}")

        st.subheader("📊 Report Bulanan")
        tahun_ini = hari_ini().year
        rc1, rc2 = st.columns(2)
        bulan_pilih = rc1.selectbox("Bulan", list(range(1, 13)),
                                    index=hari_ini().month - 1,
                                    format_func=lambda x: BULAN_NAMA[x - 1],
                                    key="report_bulan")
        tahun_pilih = rc2.selectbox("Tahun", list(range(tahun_ini - 1, tahun_ini + 3)),
                                    index=1, key="report_tahun")
        unit_report_pilih = st.selectbox(
            "Unit", ["Semua Unit"] + list(UNITS.keys()),
            key="report_unit",
        )
        report = [b for b in bookings
                  if b["checkin"].month == bulan_pilih
                  and b["checkin"].year == tahun_pilih
                  and b["status"] not in STATUS_BATAL
                  and (unit_report_pilih == "Semua Unit" or b["unit"] == unit_report_pilih)]
        report.sort(key=lambda b: (b["checkin"], b["id"]))

        total_jualan = sum(b["jumlah"] for b in report)
        total_malam = sum(b["malam"] for b in report)
        deposit_kutip = sum(dah_bayar(b) for b in report)
        baki_belum = total_jualan - deposit_kutip

        r1, r2 = st.columns(2)
        r1.metric("Jumlah Booking", len(report))
        r2.metric("Jumlah Malam", total_malam)
        r3, r4 = st.columns(2)
        r3.metric("Total Jualan", f"RM{total_jualan:,.0f}")
        r4.metric("Jumlah Bayaran Diterima", f"RM{deposit_kutip:,.0f}")
        st.metric("Baki Belum Bayar", f"RM{baki_belum:,.0f}")

        unit_dipapar = list(UNITS.keys()) if unit_report_pilih == "Semua Unit" else [unit_report_pilih]
        for unit_nama in unit_dipapar:
            unit_report = [b for b in report if b["unit"] == unit_nama]
            st.write(f'**{unit_nama}:** {len(unit_report)} booking, '
                     f'{sum(b["malam"] for b in unit_report)} malam, '
                     f'RM{sum(b["jumlah"] for b in unit_report):,.0f}')

        format_report = st.radio(
            "Format report", ["CSV", "PDF"],
            horizontal=True, key="report_format",
        )
        if unit_report_pilih == "Semua Unit":
            slug_unit = "semua-unit"
        elif unit_report_pilih.endswith(" 1"):
            slug_unit = "unit-1"
        else:
            slug_unit = "unit-2"

        if report:
            if format_report == "CSV":
                output = io.StringIO()
                writer = csv.writer(output)
                writer.writerow(["Kod", "Nama", "Telefon", "Unit", "Check-in", "Check-out",
                                 "Malam", "Harga Asal", "Diskaun", "Kupon", "Total", "Deposit", "Baki", "Jenis", "Status", "Tempahan Dibuat"])
                for b in report:
                    writer.writerow([b["kod"], b["nama"], b["telefon"], b["unit"],
                                     b["checkin"].isoformat(), b["checkout"].isoformat(),
                                     b["malam"], b["harga_asal"], b["diskaun"], b.get("kupon_kod") or "",
                                     b["jumlah"], b["deposit"], b["baki"],
                                     b["jenis"], b["status"], masa_tempahan(b)])
                st.download_button(
                    "⬇️ Download Report CSV",
                    data=output.getvalue(),
                    file_name=f"report-{tahun_pilih}-{bulan_pilih:02d}-{slug_unit}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            else:
                st.download_button(
                    "⬇️ Download Report PDF",
                    data=jana_pdf_report(bulan_pilih, tahun_pilih, unit_report_pilih, report),
                    file_name=f"report-{tahun_pilih}-{bulan_pilih:02d}-{slug_unit}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
        else:
            st.info("Tiada tempahan untuk report ini.")

        st.divider()
        st.subheader("📈 Report Tahunan")
        tc1, tc2 = st.columns(2)
        tahun_tahunan = tc1.selectbox(
            "Tahun", list(range(tahun_ini - 1, tahun_ini + 3)),
            index=1, key="report_tahunan_tahun",
        )
        unit_tahunan = tc2.selectbox(
            "Unit", ["Semua Unit"] + list(UNITS.keys()),
            key="report_tahunan_unit",
        )
        baris_tahunan = ringkasan_tahunan(bookings, tahun_tahunan, unit_tahunan)
        tahunan_booking = sum(r["booking"] for r in baris_tahunan)
        tahunan_malam = sum(r["malam"] for r in baris_tahunan)
        tahunan_jualan = sum(r["jualan"] for r in baris_tahunan)
        tahunan_diterima = sum(r["diterima"] for r in baris_tahunan)
        tahunan_baki = tahunan_jualan - tahunan_diterima

        tr1, tr2 = st.columns(2)
        tr1.metric("Jumlah Booking Setahun", tahunan_booking)
        tr2.metric("Jumlah Malam Setahun", tahunan_malam)
        tr3, tr4 = st.columns(2)
        tr3.metric("Total Jualan Setahun", f"RM{tahunan_jualan:,.0f}")
        tr4.metric("Bayaran Diterima Setahun", f"RM{tahunan_diterima:,.0f}")
        st.metric("Baki Belum Bayar Setahun", f"RM{tahunan_baki:,.0f}")

        for r in baris_tahunan:
            if r["booking"]:
                st.write(f'**{r["bulan"]}:** {r["booking"]} booking, {r["malam"]} malam, '
                         f'jualan RM{r["jualan"]:,.0f}, diterima RM{r["diterima"]:,.0f}')

        format_tahunan = st.radio(
            "Format report tahunan", ["CSV", "PDF"],
            horizontal=True, key="report_tahunan_format",
        )
        if unit_tahunan == "Semua Unit":
            slug_tahunan = "semua-unit"
        elif unit_tahunan.endswith(" 1"):
            slug_tahunan = "unit-1"
        else:
            slug_tahunan = "unit-2"

        if format_tahunan == "CSV":
            output_tahunan = io.StringIO()
            writer_tahunan = csv.writer(output_tahunan)
            writer_tahunan.writerow(["Bulan", "Jumlah Booking", "Jumlah Malam",
                                     "Total Jualan", "Bayaran Diterima", "Baki"])
            for r in baris_tahunan:
                writer_tahunan.writerow([r["bulan"], r["booking"], r["malam"],
                                         r["jualan"], r["diterima"], r["baki"]])
            writer_tahunan.writerow(["JUMLAH SETAHUN", tahunan_booking, tahunan_malam,
                                     tahunan_jualan, tahunan_diterima, tahunan_baki])
            st.download_button(
                "⬇️ Download Report Tahunan CSV",
                data=output_tahunan.getvalue(),
                file_name=f"report-tahunan-{tahun_tahunan}-{slug_tahunan}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.download_button(
                "⬇️ Download Report Tahunan PDF",
                data=jana_pdf_report_tahunan(tahun_tahunan, unit_tahunan, baris_tahunan),
                file_name=f"report-tahunan-{tahun_tahunan}-{slug_tahunan}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        st.divider()
        st.subheader("🎟️ Kupon Diskaun")
        with st.form("borang_kupon"):
            nilai_kupon = st.number_input("Diskaun per malam (RM)", min_value=1, max_value=500, value=30, step=5)
            unit_kupon = st.selectbox("Kupon untuk unit", ["Semua Unit"] + list(UNITS.keys()))
            ada_luput = st.checkbox("Kupon ini ada tarikh luput")
            tarikh_luput_kupon = st.date_input("Tarikh luput (abaikan jika kotak atas tidak ditanda)", min_value=hari_ini())
            jana = st.form_submit_button("Jana Kupon")
        if jana:
            try:
                st.session_state.kupon_baru = jana_kupon(
                    nilai_kupon, unit_kupon,
                    tarikh_luput_kupon if ada_luput else None,
                )
                st.rerun()
            except Exception as e:
                st.error("Kupon gagal dijana.")
                st.caption(str(e))

        if st.session_state.kupon_baru:
            k = st.session_state.kupon_baru
            luput_teks = k["tarikh_luput"].strftime("%d/%m/%Y") if k.get("tarikh_luput") else "tiada tarikh luput"
            st.success(f'Kupon dijana: diskaun RM{k["nilai_per_malam"]:,.0f} per malam, {k["unit"]}, {luput_teks}.')
            st.caption("Tekan ikon copy untuk copy kod kupon:")
            st.code(k["kod"], language=None)
            st.caption("Ayat siap untuk hantar pada bakal penyewa, tekan ikon copy:")
            st.code(
                f'Assalamualaikum, ini kod kupon diskaun RM{k["nilai_per_malam"]:,.0f} per malam untuk {k["unit"]}: {k["kod"]}\n'
                "Masukkan kod ini dalam kotak Kupon Diskaun masa buat tempahan, lepas tu tekan Semak Kupon. "
                "Kod ini boleh guna sekali sahaja. Terima kasih.",
                language=None,
            )

        try:
            senarai_kupon = semua_kupon()
        except Exception:
            senarai_kupon = []
            st.warning("Senarai kupon tidak dapat dimuatkan.")
        if senarai_kupon:
            st.write("**Senarai kupon:**")
            paparan_kupon = st.selectbox(
                "Paparan kupon",
                ["Aktif", "Belum Guna", "Dah Guna", "Dah Luput", "Semua"],
                key="filter_paparan_kupon",
            )
            cari_kod_kupon = st.text_input("Cari kod kupon", key="filter_cari_kupon")

            kupon_tapis = []
            for k in senarai_kupon:
                dah_guna = k["digunakan"]
                dah_luput = (not dah_guna and k.get("tarikh_luput")
                             and k["tarikh_luput"] < hari_ini())
                aktif = not dah_guna and not dah_luput
                if paparan_kupon == "Aktif" and not aktif:
                    continue
                if paparan_kupon == "Belum Guna" and dah_guna:
                    continue
                if paparan_kupon == "Dah Guna" and not dah_guna:
                    continue
                if paparan_kupon == "Dah Luput" and not dah_luput:
                    continue
                if cari_kod_kupon.strip() and cari_kod_kupon.strip().lower() not in k["kod"].lower():
                    continue
                kupon_tapis.append(k)

            st.caption(f"Menunjuk {len(kupon_tapis)} daripada {len(senarai_kupon)} kupon.")
            if not kupon_tapis:
                st.info("Tiada kupon ikut filter ini.")

            for k in kupon_tapis:
                unit_pendek = k["unit"].replace("Tamu Homestay Balik Pulau", "Unit")
                luput_teks = k["tarikh_luput"].strftime("%d/%m/%Y") if k.get("tarikh_luput") else "Tiada luput"
                if k["digunakan"]:
                    ikon_kupon = "❌"
                    status_ringkas = "Dah guna"
                    status_kupon = f'Dah guna (booking id {k.get("booking_id") or "-"})'
                elif k.get("tarikh_luput") and k["tarikh_luput"] < hari_ini():
                    ikon_kupon = "⌛"
                    status_ringkas = "Dah luput"
                    status_kupon = "Dah luput"
                else:
                    ikon_kupon = "✅"
                    status_ringkas = f'Luput {luput_teks}' if k.get("tarikh_luput") else "Tiada luput"
                    status_kupon = "Belum guna"
                tajuk_kupon = (f'{ikon_kupon} {k["kod"]} • RM{k["nilai_per_malam"]:,.0f}/malam • '
                               f'{unit_pendek} • {status_ringkas}')
                with st.expander(tajuk_kupon):
                    st.write(f'Kod kupon: **{k["kod"]}**')
                    st.write(f'Diskaun: **RM{k["nilai_per_malam"]:,.0f} per malam**')
                    st.write(f'Unit: **{k["unit"]}**')
                    st.write(f'Tarikh luput: **{luput_teks}**')
                    st.write(f'Status: **{status_kupon}**')
                    st.write(f'Dijana: **{masa_tempahan(k)}**')
                    if not k["digunakan"]:
                        st.caption("Tekan ikon copy untuk copy kod kupon:")
                        st.code(k["kod"], language=None)
                        st.caption("Ayat siap untuk hantar pada bakal penyewa, tekan ikon copy:")
                        st.code(
                            f'Assalamualaikum, ini kod kupon diskaun RM{k["nilai_per_malam"]:,.0f} per malam untuk {k["unit"]}: {k["kod"]}\n'
                            "Masukkan kod ini dalam kotak Kupon Diskaun masa buat tempahan, lepas tu tekan Semak Kupon. "
                            "Kod ini boleh guna sekali sahaja. Terima kasih.",
                            language=None,
                        )
                        if st.button("Padam Kupon", key=f'padam_kupon_{k["id"]}'):
                            try:
                                padam_kupon(k["id"])
                                if st.session_state.kupon_baru and st.session_state.kupon_baru["id"] == k["id"]:
                                    st.session_state.kupon_baru = None
                                st.rerun()
                            except Exception:
                                st.error("Kupon tidak dapat dipadam.")

        st.divider()
        st.subheader("Senarai Tempahan")
        if not bookings:
            st.info("Belum ada tempahan.")
        else:
            paparan = st.selectbox(
                "Paparan",
                ["Perlu Tindakan + Akan Datang", "Perlu Tindakan", "Akan Datang",
                 "Semua", "Dah Lepas", "Dibatalkan"],
                key="filter_paparan",
            )
            fc1, fc2, fc3 = st.columns(3)
            filter_bulan = fc1.selectbox(
                "Bulan check-in", list(range(0, 13)),
                format_func=lambda x: "Semua Bulan" if x == 0 else BULAN_NAMA[x - 1],
                key="filter_bulan",
            )
            senarai_tahun = [0] + sorted({b["checkin"].year for b in bookings})
            filter_tahun = fc2.selectbox(
                "Tahun check-in", senarai_tahun,
                format_func=lambda x: "Semua Tahun" if x == 0 else str(x),
                key="filter_tahun",
            )
            filter_unit = fc3.selectbox(
                "Unit", ["Semua Unit"] + list(UNITS.keys()),
                key="filter_unit",
            )
            cari = st.text_input("Cari nama, kod booking atau no telefon", key="filter_cari")

            hari_semasa = hari_ini()
            senarai = []
            for b in bookings:
                perlu = b["status"] in STATUS_PERLU_TINDAKAN
                akan = b["checkout"] > hari_semasa and b["status"] not in STATUS_BATAL
                lepas = b["checkout"] <= hari_semasa and b["status"] not in STATUS_BATAL
                batal = b["status"] in STATUS_BATAL
                if paparan == "Perlu Tindakan + Akan Datang" and not (perlu or akan):
                    continue
                if paparan == "Perlu Tindakan" and not perlu:
                    continue
                if paparan == "Akan Datang" and not akan:
                    continue
                if paparan == "Dah Lepas" and not lepas:
                    continue
                if paparan == "Dibatalkan" and not batal:
                    continue
                if filter_bulan and b["checkin"].month != filter_bulan:
                    continue
                if filter_tahun and b["checkin"].year != filter_tahun:
                    continue
                if filter_unit != "Semua Unit" and b["unit"] != filter_unit:
                    continue
                if cari.strip():
                    teks_cari = f'{b["nama"]} {b["kod"]} {b["telefon"]}'.lower()
                    if cari.strip().lower() not in teks_cari:
                        continue
                senarai.append(b)

            senarai.sort(key=lambda b: (b["checkin"], b["id"]),
                         reverse=paparan in ("Semua", "Dah Lepas", "Dibatalkan"))
            st.caption(f"Menunjuk {len(senarai)} daripada {len(bookings)} tempahan.")

            senarai_penjaga = [
                b for b in bookings
                if b["status"] == "Bayaran Penuh Disahkan"
                and (not filter_bulan or b["checkin"].month == filter_bulan)
                and (not filter_tahun or b["checkin"].year == filter_tahun)
                and (filter_unit == "Semua Unit" or b["unit"] == filter_unit)
            ]
            senarai_penjaga.sort(key=lambda b: (b["checkin"], b["id"]))

            if filter_bulan and filter_tahun:
                tempoh_teks = f'bulan {BULAN_NAMA[filter_bulan - 1]} {filter_tahun}'
            elif filter_bulan:
                tempoh_teks = f'bulan {BULAN_NAMA[filter_bulan - 1]}'
            elif filter_tahun:
                tempoh_teks = f'tahun {filter_tahun}'
            else:
                tempoh_teks = "semua tempahan"

            st.write("**Hantar senarai penyewa:**")
            st.caption(f'{len(senarai_penjaga)} penyewa bayaran penuh disahkan untuk {tempoh_teks}. '
                       "Senarai ikut filter Bulan, Tahun dan Unit di atas.")
            if not senarai_penjaga:
                st.info("Tiada penyewa bayaran penuh disahkan ikut filter ini, jadi tiada senarai untuk dihantar.")
            else:
                def mesej_penjaga(nama_penerima):
                    baris = [
                        f"Assalamualaikum {nama_penerima}, ini senarai penyewa yang akan masuk homestay "
                        f"untuk {tempoh_teks}, untuk persediaan perkemasan homestay.",
                        "",
                    ]
                    for i, b in enumerate(senarai_penjaga, start=1):
                        if b["unit"].endswith(" 1"):
                            unit_teks = "Home 1 (1 Bilik)"
                        elif b["unit"].endswith(" 2"):
                            unit_teks = "Home 2 (3 Bilik)"
                        else:
                            unit_teks = b["unit"]
                        baris.append(f'{i}. {b["nama"]}')
                        baris.append(f'No Tel: {b["telefon"]}')
                        baris.append(f'Unit: {unit_teks}')
                        baris.append(f'Check-in: {b["checkin"].strftime("%d/%m/%Y")}')
                        baris.append(f'Check-out: {b["checkout"].strftime("%d/%m/%Y")}')
                        baris.append("")
                    baris.append(f"Jumlah: {len(senarai_penjaga)} tempahan. Terima kasih.")
                    return "\n".join(baris)

                nama_penjaga_1 = CONTACT_1_NAMA or "En. Saad"
                nama_penjaga_2 = CONTACT_2_NAMA or "Pn. Ani"
                pc1, pc2 = st.columns(2)
                pc1.markdown(
                    f'<a class="wa-btn" href="https://wa.me/{bersih_telefon(CONTACT_1_PHONE)}?text={urllib.parse.quote(mesej_penjaga(nama_penjaga_1))}" target="_blank">💬 Hantar ke {nama_penjaga_1}</a>',
                    unsafe_allow_html=True,
                )
                pc2.markdown(
                    f'<a class="wa-btn" href="https://wa.me/{bersih_telefon(CONTACT_2_PHONE)}?text={urllib.parse.quote(mesej_penjaga(nama_penjaga_2))}" target="_blank">💬 Hantar ke {nama_penjaga_2}</a>',
                    unsafe_allow_html=True,
                )
                st.write("")
                ac1, ac2 = st.columns(2)
                ac1.markdown(
                    f'<a class="wa-btn" href="https://wa.me/{bersih_telefon(ADMIN_1_PHONE)}?text={urllib.parse.quote(mesej_penjaga(ADMIN_1_NAMA))}" target="_blank">💬 Hantar ke {ADMIN_1_NAMA}</a>',
                    unsafe_allow_html=True,
                )
                ac2.markdown(
                    f'<a class="wa-btn" href="https://wa.me/{bersih_telefon(ADMIN_2_PHONE)}?text={urllib.parse.quote(mesej_penjaga(ADMIN_2_NAMA))}" target="_blank">💬 Hantar ke {ADMIN_2_NAMA}</a>',
                    unsafe_allow_html=True,
                )

            if not senarai:
                st.info("Tiada tempahan ikut filter ini.")

            ikon_status = {
                "Menunggu Semakan": "🟡",
                "Menunggu Semakan Bayaran Penuh": "🟠",
                "Deposit Disahkan": "🔵",
                "Bayaran Penuh Disahkan": "✅",
                "Dibatalkan": "❌",
                "Ditolak": "❌",
            }

            for b in senarai:
                unit_pendek = b["unit"].replace("Tamu Homestay Balik Pulau", "Unit")
                tajuk = (f'{ikon_status.get(b["status"], "•")} '
                         f'{b["checkin"].strftime("%d/%m/%Y")} • {unit_pendek} • '
                         f'{b["nama"]} • {b["status"]}')
                with st.expander(tajuk):
                    st.write(f'### {b["kod"]} | {b["unit"]}')
                    st.write(f'Status: **{b["status"]}**')
                    st.write(f'Tempahan dibuat: **{masa_tempahan(b)}**')
                    st.write(f'Nama: **{b["nama"]}**')
                    st.write(f'No Tel: **{b["telefon"]}**')
                    st.write(f'Bilangan tetamu: **{b["tetamu"]} orang**')
                    st.write(f'Check-in: **{b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM**')
                    st.write(f'Check-out: **{b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM**')
                    if b.get("diskaun"):
                        st.write(f'Harga asal: **RM{b["harga_asal"]:,.0f}**')
                        st.write(f'Diskaun kupon {b.get("kupon_kod") or ""}: **-RM{b["diskaun"]:,.0f}**')
                    st.write(f'Total: **RM{b["jumlah"]:,.0f}**')
                    st.write(f'Deposit 50%: **RM{b["deposit"]:,.0f}**')
                    st.write(f'Baki: **RM{b["baki"]:,.0f}**')
                    st.write(f'Jenis pembayaran dipilih: **{b["jenis"]}**')

                    st.download_button(
                        "🧾 Download Resit PDF",
                        data=jana_pdf_resit(b),
                        file_name=f'resit-{b["kod"]}.pdf',
                        mime="application/pdf",
                        key=f'resit_pdf_{b["id"]}',
                        use_container_width=True,
                    )

                    rc1, rc2 = st.columns(2)
                    if b.get("bukti_path") and rc1.button("Lihat Resit Deposit", key=f'resit_{b["id"]}'):
                        try:
                            data_resit = download_resit(b["bukti_path"])
                            if (b.get("bukti_type") or "").startswith("image/"):
                                st.image(data_resit, caption=b.get("bukti_nama"), width=350)
                            else:
                                st.download_button("Download Resit Deposit PDF", data=data_resit,
                                                   file_name=b.get("bukti_nama") or "resit.pdf",
                                                   mime=b.get("bukti_type") or "application/pdf",
                                                   key=f'pdf_{b["id"]}')
                        except Exception:
                            st.error("Resit deposit tidak dapat dibuka.")
                    if b.get("bukti2_path") and rc2.button("Lihat Resit Bayaran Penuh", key=f'resit2_{b["id"]}'):
                        try:
                            data_resit2 = download_resit(b["bukti2_path"])
                            if (b.get("bukti2_type") or "").startswith("image/"):
                                st.image(data_resit2, caption=b.get("bukti2_nama"), width=350)
                            else:
                                st.download_button("Download Resit Bayaran Penuh PDF", data=data_resit2,
                                                   file_name=b.get("bukti2_nama") or "resit2.pdf",
                                                   mime=b.get("bukti2_type") or "application/pdf",
                                                   key=f'pdf2_{b["id"]}')
                        except Exception:
                            st.error("Resit bayaran penuh tidak dapat dibuka.")

                    status_b = b["status"]
                    dah_batal = status_b in STATUS_BATAL
                    tarikh_lepas = b["checkout"] <= hari_ini()
                    col1, col2 = st.columns(2)

                    if status_b == "Menunggu Semakan" and b["jenis"] != "Bayaran Penuh":
                        if col1.button("Sahkan Deposit", key=f'deposit_{b["id"]}'):
                            update_status(b["id"], "Deposit Disahkan")
                            st.rerun()
                    elif dah_batal:
                        col1.button("Sahkan Deposit", key=f'deposit_batal_{b["id"]}', disabled=True)
                    elif b["jenis"] == "Bayaran Penuh" and status_b != "Bayaran Penuh Disahkan":
                        col1.button("Bayaran Penuh, Tiada Deposit", key=f'deposit_tiada_{b["id"]}', disabled=True)
                    elif b["jenis"] == "Bayaran Penuh":
                        col1.button("Bayaran Penuh, Tiada Deposit", key=f'deposit_tiada_done_{b["id"]}', disabled=True)
                    else:
                        col1.button("✅ Deposit Disahkan", key=f'deposit_done_{b["id"]}', disabled=True)

                    if status_b in ("Menunggu Semakan", "Menunggu Semakan Bayaran Penuh"):
                        if col2.button("Sahkan Bayaran Penuh", key=f'penuh_{b["id"]}'):
                            update_status(b["id"], "Bayaran Penuh Disahkan")
                            st.rerun()
                    elif status_b == "Bayaran Penuh Disahkan":
                        col2.button("✅ Bayaran Penuh Disahkan", key=f'penuh_done_{b["id"]}', disabled=True)
                    else:
                        col2.button("Sahkan Bayaran Penuh", key=f'penuh_wait_{b["id"]}', disabled=True)

                    if dah_batal:
                        st.button(f"❌ {status_b}", key=f'batal_done_{b["id"]}', disabled=True, use_container_width=True)
                    elif tarikh_lepas:
                        st.button("❌ Batalkan Tempahan (Tarikh Dah Lepas)", key=f'batal_lepas_{b["id"]}', disabled=True, use_container_width=True)
                    else:
                        tunjuk_batal = st.checkbox("❌ Batalkan Tempahan", key=f'tunjuk_batal_{b["id"]}')
                        if tunjuk_batal:
                            st.warning(f'Pasti mahu batalkan tempahan {b["kod"]} atas nama {b["nama"]}? Tarikh {b["checkin"].strftime("%d/%m/%Y")} hingga {b["checkout"].strftime("%d/%m/%Y")} akan dibuka semula.')
                            pasti = st.checkbox("Saya pasti mahu batalkan tempahan ini", key=f'pasti_batal_{b["id"]}')
                            if st.button("Ya, Batalkan Tempahan", key=f'batal_{b["id"]}', disabled=not pasti):
                                update_status(b["id"], "Dibatalkan")
                                st.rerun()

                    if b["status"] == "Bayaran Penuh Disahkan":
                        unit_info = UNITS[b["unit"]]
                        lock_code = st.secrets.get(unit_info["lock_key"], "XXXX")
                        location = st.secrets.get(unit_info["location_key"], "[LINK LOCATION]")
                        alamat = st.secrets.get(unit_info["alamat_key"], "[ALAMAT]")
                        landmark = st.secrets.get(unit_info["landmark_key"], "")
                        mesej = (
                            f'Terima kasih atas pembayaran penuh bagi tempahan *{b["unit"]}*\n\n'
                            f'Kod booking: {b["kod"]}\n'
                            f'Check-in: {b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM\n'
                            f'Check-out: {b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM\n\n'
                            f'Berikut adalah alamat, lokasi & No peti kunci 👇🏼 *{landmark}*\n\n'
                            f'{location}\n\n'
                            f'Alamat : {alamat}\n\n'
                            f'No box kunci : {lock_code}\n\n'
                            'Untuk urusan kunci & penginapan di homestay boleh berurusan dengan :\n\n'
                            f'{CONTACT_1_NAMA} : {CONTACT_1_PHONE}\n'
                            f'{CONTACT_2_NAMA} : {CONTACT_2_PHONE}\n'
                            f'Homestay : {HOMESTAY_PHONE}\n\n'
                            'Saya hanya admin yang menguruskan tempahan untuk locked 🔐 tarikh. Harap maklum.\n\n'
                            'Syukran. 🥰'
                        )
                        st.link_button("Hantar Alamat & Kod Kunci via WhatsApp",
                                       f'https://wa.me/{b["telefon"]}?text=' + urllib.parse.quote(mesej),
                                       key=f'wa_{b["id"]}')

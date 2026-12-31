import streamlit as st
from datetime import date, timedelta
from pathlib import Path
import urllib.parse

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
.wa-btn {
    display: block; text-align: center; background: #25D366; color: white !important;
    padding: 12px; border-radius: 12px; font-weight: 700; text-decoration: none;
}
.wa-btn:hover { background: #1EBE5B; }
div[data-testid="stMetric"] {
    background: white; border: 1px solid #E7DFC9; border-radius: 14px;
    padding: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
div[data-testid="stMetricValue"] { color: #14532D; }
.stButton button, .stFormSubmitButton button, .stDownloadButton button {
    background: #14532D; color: white; border-radius: 12px; border: none; font-weight: 700;
}
.stButton button:hover, .stFormSubmitButton button:hover, .stDownloadButton button:hover { background: #1E7A46; color: white; }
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

BANK_NAMA = "MBSB"
BANK_AKAUN = "2005007000068226"
BANK_PEMILIK = "NURFARAHLIANA SAAD"
ADMIN_1_PHONE = "60133932462"
ADMIN_2_PHONE = "60195743799"

if "bookings" not in st.session_state:
    st.session_state.bookings = []
if "admin" not in st.session_state:
    st.session_state.admin = False
if "last_booking" not in st.session_state:
    st.session_state.last_booking = None

def tarikh_bertindih(unit, mula, tamat):
    for b in st.session_state.bookings:
        if b["unit"] == unit and b["status"] != "Ditolak":
            if mula < b["checkout"] and tamat > b["checkin"]:
                return True
    return False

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

def teks_salinan(b):
    return (
        "SALINAN TEMPAHAN TAMU HOMESTAY BALIK PULAU\n"
        "----------------------------------------\n"
        f'Kod booking: {b["kod"]}\n'
        f'Nama: {b["nama"]}\n'
        f'No WhatsApp: {b["telefon"]}\n'
        f'Unit: {b["unit"]}\n'
        f'Bilangan tetamu: {b["tetamu"]} orang\n'
        f'Check-in: {b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM\n'
        f'Check-out: {b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM\n'
        f'Tempoh: {b["malam"]} malam\n'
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

st.markdown("""
<div class="hero">
  <h1>🏡 Tamu Homestay Balik Pulau</h1>
  <p>Balik Pulau, Pulau Pinang</p>
  <p>Check-in 2:00 PM &nbsp;•&nbsp; Check-out 12:00 PM</p>
</div>
""", unsafe_allow_html=True)
st.write("Terima kasih sudi membuat tempahan. Sila lengkapkan tempahan Tuan/Puan di bawah.")

tab_tempah, tab_status, tab_admin = st.tabs(["Tempah", "Semak Status", "Admin"])

with tab_tempah:
    unit = st.selectbox("Pilih homestay", list(UNITS.keys()))
    info = UNITS[unit]
    st.success(f'🛏️ {info["bilik"]} &nbsp;•&nbsp; 👥 Maksimum {info["maks"]} orang &nbsp;•&nbsp; 💰 RM{info["harga"]} / malam &nbsp;•&nbsp; Harga sama 7 hari seminggu')

    papar_gambar(unit, info)

    col1, col2 = st.columns(2)
    checkin = col1.date_input("Check-in", min_value=date.today())
    checkout = col2.date_input("Check-out", min_value=checkin + timedelta(days=1), value=checkin + timedelta(days=1))

    malam = (checkout - checkin).days
    jumlah = malam * info["harga"]
    deposit = jumlah * 0.5
    baki = jumlah - deposit

    st.subheader("Ringkasan Tempahan")
    st.write(f"Unit: **{unit}**")
    st.write(f"Check-in: **{checkin.strftime('%d/%m/%Y')} jam 2:00 PM**")
    st.write(f"Check-out: **{checkout.strftime('%d/%m/%Y')} jam 12:00 PM**")
    st.write(f"Tempoh: **{malam} malam**")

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

    if tarikh_bertindih(unit, checkin, checkout) and not (
        st.session_state.last_booking
        and st.session_state.last_booking["unit"] == unit
        and st.session_state.last_booking["checkin"] == checkin
        and st.session_state.last_booking["checkout"] == checkout
    ):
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
            else:
                kod = f"THBP-2027-{len(st.session_state.bookings) + 1:04d}"
                booking_baru = {
                    "kod": kod, "unit": unit, "nama": nama.strip(),
                    "telefon": telefon_bersih, "tetamu": int(tetamu),
                    "checkin": checkin, "checkout": checkout, "malam": malam,
                    "jumlah": jumlah, "deposit": deposit, "baki": baki,
                    "jenis": jenis, "bukti_nama": bukti.name,
                    "bukti_bytes": bukti.getvalue(), "bukti_type": bukti.type,
                    "status": "Menunggu Semakan",
                }
                st.session_state.bookings.append(booking_baru)
                st.session_state.last_booking = booking_baru

    if st.session_state.last_booking:
        b = st.session_state.last_booking
        salinan = teks_salinan(b)
        st.success("Tempahan diterima. Terima kasih.")
        st.markdown(f"""
        <div class="receipt-card">
          <h3>🧾 Salinan Tempahan Anda</h3>
          <p><b>Kod booking:</b> {b["kod"]}<br>
          <b>Nama:</b> {b["nama"]}<br>
          <b>Unit:</b> {b["unit"]}<br>
          <b>Check-in:</b> {b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM<br>
          <b>Check-out:</b> {b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM<br>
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
        jumpa = [b for b in st.session_state.bookings
                 if b["kod"].upper() == kod_semak.strip().upper() and b["telefon"] == tel_bersih]
        if jumpa:
            b = jumpa[0]
            st.success("Tempahan dijumpai.")
            st.write(f'Kod booking: **{b["kod"]}**')
            st.write(f'Unit: **{b["unit"]}**')
            st.write(f'Nama: **{b["nama"]}**')
            st.write(f'Check-in: **{b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM**')
            st.write(f'Check-out: **{b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM**')
            st.write(f'Total: **RM{b["jumlah"]:,.0f}**')
            st.write(f'Jenis pembayaran: **{b["jenis"]}**')
            st.write(f'Status: **{b["status"]}**')
            if b["status"] == "Deposit Disahkan":
                st.info(f'Deposit telah disahkan. Baki RM{b["baki"]:,.0f} perlu dibayar selewat-lewatnya sehari sebelum check-in.')
            elif b["status"] == "Bayaran Penuh Disahkan":
                st.info("Bayaran penuh telah disahkan. Admin akan memberikan alamat, location dan no box peti kunci melalui WhatsApp.")
        else:
            st.error("Kod booking atau nombor WhatsApp tidak dijumpai.")

with tab_admin:
    st.subheader("Admin")
    if not st.session_state.admin:
        password = st.text_input("Password admin", type="password")
        if st.button("Login Admin"):
            if password == st.secrets.get("admin_password", "admin123"):
                st.session_state.admin = True
                st.rerun()
            else:
                st.error("Password salah.")
    else:
        st.success("Login sebagai admin.")
        if st.button("Logout"):
            st.session_state.admin = False
            st.rerun()
        if not st.session_state.bookings:
            st.info("Belum ada tempahan.")

        for i, b in enumerate(st.session_state.bookings):
            st.divider()
            st.write(f'### {b["kod"]} | {b["unit"]}')
            st.write(f'Status: **{b["status"]}**')
            st.write(f'Nama: **{b["nama"]}**')
            st.write(f'No Tel: **{b["telefon"]}**')
            st.write(f'Bilangan tetamu: **{b["tetamu"]} orang**')
            st.write(f'Check-in: **{b["checkin"].strftime("%d/%m/%Y")} jam 2:00 PM**')
            st.write(f'Check-out: **{b["checkout"].strftime("%d/%m/%Y")} jam 12:00 PM**')
            st.write(f'Total: **RM{b["jumlah"]:,.0f}**')
            st.write(f'Deposit 50%: **RM{b["deposit"]:,.0f}**')
            st.write(f'Baki: **RM{b["baki"]:,.0f}**')
            st.write(f'Jenis pembayaran dipilih: **{b["jenis"]}**')

            if b["bukti_type"].startswith("image/"):
                st.image(b["bukti_bytes"], caption=b["bukti_nama"], width=350)
            else:
                st.download_button("Download / Lihat Bukti PDF", data=b["bukti_bytes"],
                                   file_name=b["bukti_nama"], mime=b["bukti_type"], key=f"pdf_{i}")

            col1, col2, col3 = st.columns(3)
            if col1.button("Sahkan Deposit", key=f"deposit_{i}"):
                b["status"] = "Deposit Disahkan"
                st.rerun()
            if col2.button("Sahkan Bayaran Penuh", key=f"penuh_{i}"):
                b["status"] = "Bayaran Penuh Disahkan"
                st.rerun()
            if col3.button("Tolak", key=f"tolak_{i}"):
                b["status"] = "Ditolak"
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
                    'En. Saad : 0134882351\n'
                    'Pn. Ani : 0134852351\n'
                    'Homestay : 048660003\n\n'
                    'Saya hanya admin yang menguruskan tempahan untuk locked 🔐 tarikh. Harap maklum.\n\n'
                    'Syukran. 🥰'
                )
                st.link_button("Hantar Alamat & Kod Kunci via WhatsApp",
                               f'https://wa.me/{b["telefon"]}?text=' + urllib.parse.quote(mesej))

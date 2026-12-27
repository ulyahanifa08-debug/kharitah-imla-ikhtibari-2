import json
import os
import pandas as pd
import requests
import streamlit as st
from google import genai
from google.genai import types

# ==========================================
# KONFIGURASI HALAMAN & GAYA (PASTEL MINT)
# ==========================================
st.set_page_config(
    page_title="خريطة الإملاء — الألف اللينة (الاختباري)",
    page_icon="📝",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #f6faf8; }
    .hero-card {
        background: #ffffff;
        border: 1.5px solid #cde7dc;
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 14px;
    }
    .rtl-box {
        direction: rtl;
        text-align: right;
        font-size: 1.25rem;
        line-height: 2.0;
        background-color: #ffffff;
        border: 1.5px solid #b8e0d2;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 10px 0 14px 0;
        color: #1c3831;
    }
    .stTextArea textarea, .stTextInput input {
        direction: rtl;
        text-align: right;
        font-size: 1.15rem !important;
    }
    .hint-bar {
        background-color: #e8f5ef;
        border-left: 4px solid #3d8b74;
        padding: 10px 14px;
        border-radius: 6px;
        font-size: 0.94rem;
        color: #1c3831;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# BANK SOAL IKHTIBARI (BAB 2 - TANPA AUDIO)
# ==========================================
SOAL_IKHTIBARI = {
    "المستوى ١ — المبتدئ (١٠ درجات)": {
        "kode": "lvl1",
        "bobot": 10,
        "soal_teks": (
            "أكمل الكلمات التالية بـ (ا) أو (ى) مع بيان السبب المختصر:\n"
            "1. دَعـ… (من أصل الكلمة: يَدْعُو)\n"
            "2. بَنـ… (من أصل الكلمة: يَبْنِي)\n"
            "3. عَصـ… (اسم ثلاثي)\n"
            "4. فَتـ… (اسم ثلاثي)\n"
            "5. إِلـ… (حرف)\n"
            "6. عَلـ… (حرف)\n"
            "7. حَتّـ… (حرف)\n"
            "8. رَجـ… (من أصل الكلمة: يَرْجُو)\n"
            "9. هَدَ… (مسبوقة بياء)\n"
            "10. دُنْيـ… (مسبوقة بياء)"
        ),
        "kunci": "1. دَعَا (واوي) · 2. بَنَى (يائي) · 3. عَصًا (واوي) · 4. فَتًى (يائي) · 5. إِلَى · 6. عَلَى · 7. حَتَّى · 8. رَجَا (واوي) · 9. هَدَايَا (مسبوقة بياء) · 10. الدُّنْيَا (مسبوقة بياء)",
        "catatan_penilaian": "Nilai ketepatan penulisan ا/ى dan alasan singkat (10 butir × 1 poin).",
    },
    "المستوى ٢ — المتوسط (٢٠ درجة)": {
        "kode": "lvl2",
        "bobot": 20,
        "soal_teks": (
            "أ. اختر الرسم الإملائي الصحيح (٥ درجات):\n"
            "1. (يَحْيَا / يَحْيَى) الطالبُ حياةً كريمةً.\n"
            "2. زارَ المريضُ (المُسْتَشْفَا / المُسْتَشْفَى).\n"
            "3. وزّعتِ الكليّةُ (هَدَايَا / هَدَايَى) على المتفوّقين.\n"
            "4. سافرَ الوفدُ إلى (كَنَدَا / كَنَدَى).\n"
            "5. قَبِلَ الأستاذُ (الرُّؤْيَا / الرُّؤْيَى) العلمية.\n\n"
            "ب. صوّب الخطأ الإملائي في الألف اللينة (٥ درجات):\n"
            "1. موسى عليه السلام نبيٌّ كريم.\n"
            "2. استدعى المديرُ أعضاءَ اللجنة.\n"
            "3. قضى القاضيُ بالعدل.\n"
            "4. مرايا الفصلِ نظيفةٌ.\n"
            "5. بلى، فهمتُ القاعدةَ.\n\n"
            "ج. أعد كتابة الجمل التالية مع تصحيح الألف اللينة إن وُجد (١٠ درجات):\n"
            "1. أَعْطَى الْمُعَلِّمُ هَدَايَا لِلْمُتَفَوِّقِينَ.\n"
            "2. تَوَلَّى الْقَائِدُ الْمَسْئُولِيَّةَ حَتَّى تَحَقَّقَ النَّجَاحُ.\n"
            "3. اِسْتَحْيَا الطَّالِبُ مِنَ التَّأَخُّرِ عَنِ الْمَوْعِدِ.\n"
            "4. زَارَ مُوسَى وَعِيسَى الْمُسْتَشْفَى لِلْعِلَاجِ.\n"
            "5. نَظَرَتْ زَيْنَبُ فِي الْمَرَايَا قَبْلَ السَّفَرِ إِلَى كَنَدَا."
        ),
        "kunci": (
            "أ: 1. يَحْيَا · 2. المُسْتَشْفَى · 3. هَدَايَا · 4. كَنَدَا · 5. الرُّؤْيَا\n"
            "ب: جميع الجمل صحيحة إملائيًا (موسى، استدعى، قضى، مرايا، بلى).\n"
            "ج: جميع الجمل صحيحة إملائيًا مع الالتزام برسم الألف اللينة في هدايا، تولّى، استحيَا، موسى، عيسى، المستشفى، المرايا، كندا."
        ),
        "catatan_penilaian": "Bagian أ (5), Bagian ب (5 — jebakan semua kalimat sudah benar), Bagian ج (10). Total 20.",
    },
    "المستوى ٣ — المتقدم (٢٠ درجة)": {
        "kode": "lvl3",
        "bobot": 20,
        "soal_teks": (
            "راجع الفقرة التالية واكتبها كاملة مع التحقق من صحة رسم الألف اللينة (ا / ى):\n"
            "«تُعَدُّ الْأَلِفُ اللَّيِّنَةُ فِي أَوَاخِرِ الْكَلِمَاتِ مِنْ مَبَاحِثِ الْإِمْلَاءِ الَّتِي تَسْتَدْعِي دِقَّةً فِي التَّمْيِيزِ بَيْنَ الْأَصْلِ الصَّرْفِيِّ وَالرَّسْمِ الْخَطِّيِّ، "
            "إِذْ يَسْعَى الْبَاحِثُ إِلَى تَحْقِيقِ الِاتِّسَاقِ الْكِتَابِيِّ فِي نُصُوصِهِ الْعِلْمِيَّةِ. "
            "وَقَدْ يَظْهَرُ التَّبَايُنُ بَيْنَ الْأَعْلَامِ وَالْأَفْعَالِ فِي سِيَاقَاتٍ مِثْلَ يَحْيَى وَيَحْيَا، "
            "كَمَا يَتَجَلَّى أَثَرُ السَّبْقِ بِالْيَاءِ فِي أَلْفَاظٍ مِثْلَ هَدَايَا وَمَرَايَا وَالدُّنْيَا، "
            "فَضْلًا عَنِ الْحُرُوفِ وَالْأَسْمَاءِ الْأَعْجَمِيَّةِ كَمُوسَى وَعِيسَى حَتَّى تَبْقَى الذِّكْرَى الْعِلْمِيَّةُ وَاضِحَةً بِلَا لَبْسٍ.»"
        ),
        "kunci": (
            "تُعَدُّ الْأَلِفُ اللَّيِّنَةُ فِي أَوَاخِرِ الْكَلِمَاتِ مِنْ مَبَاحِثِ الْإِمْلَاءِ الَّتِي تَسْتَدْعِي دِقَّةً فِي التَّمْيِيزِ بَيْنَ الْأَصْلِ الصَّرْفِيِّ وَالرَّسْمِ الْخَطِّيِّ، "
            "إِذْ يَسْعَى الْبَاحِثُ إِلَى تَحْقِيقِ الِاتِّسَاقِ الْكِتَابِيِّ فِي نُصُوصِهِ الْعِلْمِيَّةِ. "
            "وَقَدْ يَظْهَرُ التَّبَايُنُ بَيْنَ الْأَعْلَامِ وَالْأَفْعَالِ فِي سِيَاقَاتٍ مِثْلَ يَحْيَى وَيَحْيَا، "
            "كَمَا يَتَجَلَّى أَثَرُ السَّبْقِ بِالْيَاءِ فِي أَلْفَاظٍ مِثْلَ هَدَايَا وَمَرَايَا وَالدُّنْيَا، "
            "فَضْلًا عَنِ الْحُرُوفِ وَالْأَسْمَاءِ الْأَعْجَمِيَّةِ كَمُوسَى وَعِيسَى حَتَّى تَبْقَى الذِّكْرَى الْعِلْمِيَّةُ وَاضِحَةً بِلَا لَبْسٍ."
        ),
        "catatan_penilaian": "Fokus ketepatan Alif Layyinah (ا vs ى) pada kata kunci: يسعى، يحيى، يحيا، هدايا، مرايا، الدنيا، موسى، عيسى، الذكرى.",
    },
}


# ==========================================
# FUNGSI BANTUAN
# ==========================================
def get_secret(key: str, default: str = "") -> str:
    try:
        val = st.secrets[key]
        return "" if val is None else str(val)
    except Exception:
        return os.environ.get(key, default)


def nilai_ikhtibari(mustawa: str, soal: dict, jawaban: str) -> dict:
    api_key = get_secret("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY belum diatur di Secrets.")

    client = genai.Client(api_key=api_key)
    bobot = soal["bobot"]
    prompt = f"""
Nilai jawaban ujian *Imla' Ikhtibari* mahasiswa pada BAB 2: الألف اللينة ({mustawa}).
Skala nilai: 0 sampai {bobot}.
Catatan khusus: {soal["catatan_penilaian"]}

KUNCI / TEKS ACUAN:
{soal["kunci"]}

JAWABAN MAHASISWA:
{jawaban}

Balas HANYA JSON valid:
{{
  "nilai_mentah": 0,
  "persen": 0,
  "ringkasan": "ringkasan singkat bahasa Indonesia",
  "koreksi": [
    {{"ditulis": "...", "seharusnya": "...", "alasan": "..."}}
  ]
}}
"""
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.2),
    )
    return json.loads(res.text)


def simpan_gsheet(payload: dict) -> tuple[bool, str]:
    url = get_secret("GSHEET_WEBHOOK_URL")
    token = get_secret("GSHEET_TOKEN")
    if not url:
        return False, "GSHEET_WEBHOOK_URL belum diatur."
    try:
        r = requests.post(url, json={**payload, "token": token}, timeout=15)
        return (True, "Tersimpan ke Google Sheets.") if r.status_code == 200 else (False, f"HTTP {r.status_code}")
    except Exception as e:
        return False, f"Error: {e}"


def muat_gsheet() -> tuple[bool, pd.DataFrame | str]:
    url = get_secret("GSHEET_WEBHOOK_URL")
    token = get_secret("GSHEET_TOKEN")
    if not url:
        return False, "GSHEET_WEBHOOK_URL belum diatur."
    try:
        r = requests.get(url, params={"token": token}, timeout=15)
        if r.status_code != 200:
            return False, f"HTTP {r.status_code}"
        data = r.json()
        if not data.get("ok"):
            return False, data.get("error", "Respons tidak valid.")
        rows = data.get("rows", [])
        return True, pd.DataFrame(rows) if rows else pd.DataFrame()
    except Exception as e:
        return False, f"Error: {e}"


# ==========================================
# ANTARMUKA UTAMA
# ==========================================
st.markdown(
    """
    <div class="hero-card">
      <div style="font-size:1.75rem;font-weight:700;color:#18332c;direction:rtl;text-align:right;">خَرِيطَةُ الْإِمْلَاءِ</div>
      <div style="font-size:1.05rem;color:#3d6b5e;margin-top:4px;">الباب الثاني: الألف اللينة — الإملاء الاختباري (Total ٥٠ درجة)</div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_ujian, tab_admin = st.tabs(["📝 Ujian Ikhtibari", "🔐 Admin"])

with tab_ujian:
    st.markdown(
        '<div class="hint-bar"><strong>Petunjuk:</strong> Matikan <em>autocorrect</em>. Tidak perlu mengisi nama atau NIM.</div>',
        unsafe_allow_html=True,
    )

    mustawa = st.selectbox("Pilih Mustawa:", list(SOAL_IKHTIBARI.keys()))
    soal = SOAL_IKHTIBARI[mustawa]

    st.markdown(f'<div class="rtl-box" style="white-space:pre-line;">{soal["soal_teks"]}</div>', unsafe_allow_html=True)

    with st.form("form_ikhtibari_bab2"):
        jawaban = st.text_area("اكتب إجابتك هنا / Jawaban Ujian:", height=200, placeholder="اكتب هنا...")
        kirim = st.form_submit_button("✅ Kirim & Nilai Ujian", type="primary", use_container_width=True)

    if kirim:
        if not jawaban.strip():
            st.warning("Jawaban tidak boleh kosong.")
        else:
            with st.spinner("Menilai ujian..."):
                try:
                    hasil = nilai_ikhtibari(mustawa, soal, jawaban.strip())
                    bobot = soal["bobot"]
                    mentah = float(hasil.get("nilai_mentah", 0))
                    persen = float(hasil.get("persen", (mentah / bobot) * 100 if bobot else 0))

                    st.success(f"Nilai: **{mentah:.1f} / {bobot}** (**{persen:.1f}%**)")
                    st.write(hasil.get("ringkasan", ""))

                    for item in hasil.get("koreksi", []):
                        st.markdown(
                            f"- `{item.get('ditulis', '-')}` → **`{item.get('seharusnya', '-')}`** — _{item.get('alasan', '')}_"
                        )

                    with st.expander("📖 Kunci Jawaban"):
                        st.markdown(f'<div class="rtl-box" style="white-space:pre-line;">{soal["kunci"]}</div>', unsafe_allow_html=True)

                    ok, msg = simpan_gsheet(
                        {
                            "jenis": "Imla Ikhtibari - Bab 2 (Alif Layyinah)",
                            "mustawa": mustawa,
                            "skor": round(persen, 1),
                            "jawaban": jawaban.strip(),
                            "ringkasan": f"{mentah:.1f}/{bobot} | {hasil.get('ringkasan', '')}",
                        }
                    )
                    st.caption(f"{'📁' if ok else 'ℹ️'} {msg}")
                except Exception as e:
                    st.error(f"Gagal menilai: {e}")

with tab_admin:
    st.markdown("### Rekap Nilai Ikhtibari")
    expected_pass = get_secret("ADMIN_PASSWORD", get_secret("GSHEET_TOKEN", "kharitah-imla-ikhtibari-2"))
    pwd = st.text_input("Password Admin:", type="password")

    if pwd == expected_pass:
        if st.button("🔄 Refresh Data"):
            st.session_state.pop("df_ikhtibari_bab2", None)

        if "df_ikhtibari_bab2" not in st.session_state:
            ok, res = muat_gsheet()
            st.session_state.df_ikhtibari_bab2 = res if ok else st.error(res)

        df = st.session_state.get("df_ikhtibari_bab2")
        if isinstance(df, pd.DataFrame) and not df.empty:
            view = df.copy()
            view["Skor"] = pd.to_numeric(view["Skor"], errors="coerce").fillna(0)
            benar_pct = view["Skor"].mean()
            salah_pct = max(0.0, 100.0 - benar_pct)

            k1, k2, k3 = st.columns(3)
            k1.metric("Total Masuk", len(view))
            k2.metric("Rata-rata Benar", f"{benar_pct:.1f}%")
            k3.metric("Rata-rata Salah", f"{salah_pct:.1f}%")

            st.dataframe(view, use_container_width=True)
            st.download_button(
                "📥 Download CSV",
                data=view.to_csv(index=False).encode("utf-8-sig"),
                file_name="kharitah-imla-ikhtibari-2.csv",
                mime="text/csv",
                use_container_width=True,
            )
        elif isinstance(df, pd.DataFrame):
            st.info("Belum ada data masuk.")
    elif pwd:
        st.error("Password salah.")

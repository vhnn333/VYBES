
import streamlit as st
import pandas as pd
import html

from database.connection import get_connection
from recommendation import (
    load_songs,
    get_filter_options,
    recommend_songs
)


# ==========================================
# MENGAMBIL DATA LAGU
# ==========================================

def get_songs():

    db = None

    try:
        db = get_connection()

        if db is not None:
            return pd.read_sql(
                "SELECT * FROM songs ORDER BY id",
                db
            )

    except Exception as error:
        st.warning(f"Database tidak tersedia: {error}")

    finally:
        if db is not None:
            db.close()

    # Jika database kosong, gunakan CSV
    try:
        return load_songs()

    except Exception as error:
        st.error(f"Gagal membaca dataset: {error}")
        return pd.DataFrame()


# ==========================================
# MENAMPILKAN KARTU LAGU
# ==========================================

def show_song_card(lagu, index=0, score=None):

    judul = html.escape(str(lagu.get("judul", "Tanpa Judul")))
    artis = html.escape(str(lagu.get("artis", "Unknown")))
    genre = html.escape(str(lagu.get("genre", "Unknown")))

    warna = "purple" if index % 2 == 0 else "blue"

    st.markdown(
        f"""
        <div class="song-row">
            <div class="song-art {warna}">
                ♪
            </div>
            <div class="song-details">
                <div class="song-name">{judul}</div>
                <div class="song-artist">
                    {artis} · {genre}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if score is not None:
        st.caption(f"Skor kecocokan: {score:.2f}%")


# ==========================================
# HALAMAN BERANDA
# ==========================================

def show_home():

    user = st.session_state.get("user")
    nama = user.get("nama", "Pengguna") if user else "Pengguna"

    semua_lagu = get_songs()

    try:
        filter_options = get_filter_options()
    except Exception as error:
        st.error(f"Gagal membaca filter: {error}")
        return

    # ======================================
    # CSS DASHBOARD
    # ======================================

    st.markdown("""
    <style>

    .block-container {
        max-width: 1250px !important;
        padding-top: 2rem !important;
        padding-bottom: 4rem !important;
    }

    .home-brand {
        font-size: 32px;
        font-weight: 900;
        letter-spacing: 4px;
        color: white;
        margin-bottom: 35px;
    }

    .greeting {
        color: #aaa0bd;
        font-size: 15px;
    }

    .main-heading {
        color: white;
        font-size: clamp(27px, 4vw, 42px);
        font-weight: 850;
        margin-bottom: 25px;
    }

    .section-title {
        color: white;
        font-size: 23px;
        font-weight: 800;
        margin-top: 35px;
        margin-bottom: 18px;
    }

    .mix-card {
        display: flex;
        align-items: center;
        gap: 22px;
        background: linear-gradient(
            110deg,
            #39205d,
            #211a39
        );
        border: 1px solid #60418a;
        border-radius: 20px;
        padding: 25px;
        margin-bottom: 20px;
    }

    .mix-art {
        width: 105px;
        height: 105px;
        min-width: 105px;
        border-radius: 18px;
        background: linear-gradient(
            135deg,
            #e1a0ff,
            #8950ef
        );
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 60px;
    }

    .mix-label {
        color: #d1adff;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 2px;
    }

    .mix-name {
        color: white;
        font-size: 24px;
        font-weight: 800;
        margin-top: 8px;
    }

    .mix-info {
        color: #b6a9c9;
        font-size: 13px;
        margin-top: 7px;
    }

    .song-row {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 13px 8px;
        border-bottom: 1px solid rgba(255,255,255,0.08);
    }

    .song-art {
        width: 58px;
        height: 58px;
        min-width: 58px;
        border-radius: 13px;
        display: flex;
        justify-content: center;
        align-items: center;
        color: white;
        font-size: 30px;
    }

    .song-art.purple {
        background: linear-gradient(135deg,#dba0ff,#7541d8);
    }

    .song-art.blue {
        background: linear-gradient(135deg,#60d8ef,#6572ed);
    }

    .song-details {
        flex: 1;
        min-width: 0;
    }

    .song-name {
        color: white;
        font-size: 16px;
        font-weight: 750;
    }

    .song-artist {
        color: #aaa0bd;
        font-size: 13px;
        margin-top: 5px;
    }

    .home-footer {
        color: #8c83a5;
        text-align: center;
        font-size: 12px;
        margin-top: 55px;
    }

    div[data-testid="stTextInput"] input,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] {
        border-radius: 12px;
    }

    div.stButton > button {
        border-radius: 12px;
        min-height: 48px;
        font-weight: 700;
        background: linear-gradient(100deg,#a77aff,#773ee0);
        color: white;
        border: none;
    }

    div.stButton > button:hover {
        color: white;
        border: 1px solid #d0b5ff;
    }

    @media screen and (max-width: 640px) {

        .home-brand {
            font-size: 25px;
        }

        .main-heading {
            font-size: 26px;
        }

        .mix-card {
            padding: 14px;
            gap: 13px;
        }

        .mix-art {
            width: 75px;
            height: 75px;
            min-width: 75px;
            font-size: 40px;
        }

        .mix-name {
            font-size: 17px;
        }

        .song-art {
            width: 48px;
            height: 48px;
            min-width: 48px;
        }

    }

    </style>
    """, unsafe_allow_html=True)


    # ======================================
    # HEADER
    # ======================================

    st.markdown(
        '<div class="home-brand">VYBES ♪</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="greeting">Selamat datang kembali,</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="main-heading">Lagi ingin dengar apa, {html.escape(str(nama))}?</div>',
        unsafe_allow_html=True
    )


    # ======================================
    # SEARCH LAGU
    # ======================================

    st.markdown(
        '<div class="section-title">Cari musik favoritmu</div>',
        unsafe_allow_html=True
    )

    pencarian = st.text_input(
        "Cari lagu",
        placeholder="Cari judul lagu, artis, atau genre...",
        label_visibility="collapsed",
        key="home_search"
    )

    if pencarian.strip():

        if not semua_lagu.empty:

            kolom_cari = [
                kolom for kolom in ["judul", "artis", "genre"]
                if kolom in semua_lagu.columns
            ]

            mask = semua_lagu[kolom_cari].fillna("").astype(str).apply(
                lambda kolom: kolom.str.contains(
                    pencarian,
                    case=False,
                    regex=False
                )
            ).any(axis=1)

            hasil_cari = semua_lagu[mask]

            st.markdown(
                '<div class="section-title">Hasil Pencarian</div>',
                unsafe_allow_html=True
            )

            if not hasil_cari.empty:

                for i, (_, lagu) in enumerate(hasil_cari.iterrows()):
                    show_song_card(lagu, i)

            else:
                st.info("Lagu tidak ditemukan.")

        else:
            st.warning("Dataset lagu belum tersedia.")


    # ======================================
    # MOOD DAN PREFERENSI
    # ======================================

    st.markdown(
        '<div class="section-title">Bagaimana perasaanmu hari ini?</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Pilih preferensi musik agar VYBES dapat menemukan lagu yang cocok."
    )

    col1, col2 = st.columns(2)

    with col1:

        mood = st.selectbox(
            "Pilih Mood",
            ["Semua"] + filter_options["mood"],
            index=(
                ["Semua"] + filter_options["mood"]
            ).index("Senang")
            if "Senang" in filter_options["mood"] else 0
        )

        genre = st.selectbox(
            "Pilih Genre",
            ["Semua"] + filter_options["genre"]
        )

    with col2:

        aktivitas = st.selectbox(
            "Aktivitas",
            ["Semua"] + filter_options["aktivitas"]
        )

        energi = st.selectbox(
            "Tingkat Energi",
            ["Semua"] + filter_options["energi"]
        )


    # ======================================
    # VYBES MIX
    # ======================================

    st.markdown("""
    <div class="mix-card">
        <div class="mix-art">♫</div>
        <div>
            <div class="mix-label">VYBES PERSONAL MIX</div>
            <div class="mix-name">Your daily soundtrack</div>
            <div class="mix-info">
                Musik yang cocok dengan mood dan aktivitasmu.
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


    # ======================================
    # TOMBOL REKOMENDASI
    # ======================================

    if st.button(
        "♫ Temukan Rekomendasi Lagu",
        use_container_width=True
    ):

        with st.spinner("VYBES sedang mencari lagu untukmu..."):

            hasil = recommend_songs(
                mood=None if mood == "Semua" else mood,
                aktivitas=None if aktivitas == "Semua" else aktivitas,
                genre=None if genre == "Semua" else genre,
                energi=None if energi == "Semua" else energi,
                top_n=10
            )

            st.session_state.home_recommendations = hasil

            st.session_state.recommendation_preferences = {
                "mood": mood,
                "aktivitas": aktivitas,
                "genre": genre,
                "energi": energi
            }


    # ======================================
    # HASIL REKOMENDASI
    # ======================================

    if "home_recommendations" in st.session_state:

        hasil = st.session_state.home_recommendations

        st.markdown(
            '<div class="section-title">Lagu yang cocok untukmu ♫</div>',
            unsafe_allow_html=True
        )

        if not hasil.empty:

            st.success(
                f"Ditemukan {len(hasil)} rekomendasi lagu untukmu!"
            )

            for i, (_, lagu) in enumerate(hasil.iterrows()):

                score = (
                    lagu["skor_rekomendasi"]
                    if "skor_rekomendasi" in lagu.index
                    else None
                )

                show_song_card(
                    lagu,
                    i,
                    score
                )

        else:
            st.info(
                "Belum ada lagu yang cocok. "
                "Coba ubah pilihan mood atau aktivitas."
            )


    # ======================================
    # KOLEKSI LAGU
    # ======================================

    st.markdown(
        '<div class="section-title">Koleksi Musik VYBES</div>',
        unsafe_allow_html=True
    )

    if not semua_lagu.empty:

        st.caption(
            f"Menampilkan koleksi dari {len(semua_lagu)} lagu."
        )

        for i, (_, lagu) in enumerate(
            semua_lagu.head(10).iterrows()
        ):

            show_song_card(lagu, i)

    else:
        st.info("Belum ada koleksi lagu.")


    # ======================================
    # FOOTER
    # ======================================

    st.markdown("""
    <div class="home-footer">
        VYBES MUSIC · YOUR MOOD, YOUR MUSIC
        <br><br>
        Discover music that matches your vibes.
    </div>
    """, unsafe_allow_html=True)

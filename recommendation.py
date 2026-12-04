
import pandas as pd
import os
import re
import unicodedata

# ==========================================
# VYBES MUSIC - MUSIC RECOMMENDATION SYSTEM
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "data", "songs.csv")


def normalize_text(value):
    """Membersihkan teks agar mudah dibandingkan."""
    if pd.isna(value):
        return ""

    value = str(value).strip().lower()
    value = unicodedata.normalize("NFKD", value)
    return re.sub(r"\s+", " ", value)


def load_songs():
    """Membaca dataset lagu dari CSV."""

    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH, skip_blank_lines=True)

    df.columns = [
        str(column).strip().lower()
        for column in df.columns
    ]

    required_columns = [
        "judul",
        "artis",
        "genre",
        "mood",
        "aktivitas",
        "energi"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Kolom dataset belum lengkap: {missing}"
        )

    df = df.dropna(subset=["judul", "artis"])
    df = df.drop_duplicates(subset=["judul", "artis"])

    return df.reset_index(drop=True)


def get_filter_options():
    """Mengambil pilihan filter dari dataset."""

    df = load_songs()

    return {
        "genre": sorted(df["genre"].dropna().unique().tolist()),
        "mood": sorted(df["mood"].dropna().unique().tolist()),
        "aktivitas": sorted(
            df["aktivitas"].dropna().unique().tolist()
        ),
        "energi": sorted(df["energi"].dropna().unique().tolist())
    }


def recommend_songs(
    mood=None,
    aktivitas=None,
    genre=None,
    energi=None,
    top_n=10
):
    """
    Merekomendasikan lagu berdasarkan preferensi pengguna.

    Bobot:
    Mood       = 35%
    Aktivitas  = 30%
    Genre      = 20%
    Energi     = 15%
    """

    df = load_songs()

    weights = {
        "mood": 35,
        "aktivitas": 30,
        "genre": 20,
        "energi": 15
    }

    preferences = {
        "mood": mood,
        "aktivitas": aktivitas,
        "genre": genre,
        "energi": energi
    }

    # Menghitung jumlah bobot filter yang dipilih
    active_preferences = {
        key: value
        for key, value in preferences.items()
        if value is not None and str(value).strip() != ""
    }

    if not active_preferences:
        return df.head(top_n).copy()

    total_weight = sum(
        weights[key] for key in active_preferences
    )

    scores = []

    for _, song in df.iterrows():
        score = 0

        for column, preference in active_preferences.items():

            song_value = normalize_text(song[column])
            selected_value = normalize_text(preference)

            if song_value == selected_value:
                score += weights[column]

        # Normalisasi skor menjadi persentase
        final_score = (score / total_weight) * 100

        scores.append(final_score)

    df["skor_rekomendasi"] = scores

    # Mengurutkan lagu berdasarkan skor tertinggi
    result = df.sort_values(
        by="skor_rekomendasi",
        ascending=False
    )

    # Mengambil lagu yang sesuai dengan preferensi
    result = result[result["skor_rekomendasi"] > 0]

    return result.head(top_n).reset_index(drop=True)


def search_songs(keyword):
    """Mencari lagu berdasarkan judul atau artis."""

    df = load_songs()

    keyword = normalize_text(keyword)

    if not keyword:
        return df

    result = df[
        df["judul"].apply(
            lambda x: keyword in normalize_text(x)
        )
        |
        df["artis"].apply(
            lambda x: keyword in normalize_text(x)
        )
    ]

    return result.reset_index(drop=True)


def get_song_statistics():
    """Mengambil statistik dataset musik."""

    df = load_songs()

    return {
        "total_lagu": len(df),
        "total_artis": df["artis"].nunique(),
        "total_genre": df["genre"].nunique(),
        "total_mood": df["mood"].nunique()
    }


# ==========================================
# TESTING
# ==========================================

if __name__ == "__main__":

    print("=== VYBES MUSIC RECOMMENDATION ===")

    songs = load_songs()

    print("\nTotal lagu:", len(songs))

    print("\nPilihan filter:")
    print(get_filter_options())

    print("\nRekomendasi lagu:")

    recommendations = recommend_songs(
        mood="Senang",
        aktivitas="Olahraga",
        energi="Tinggi",
        top_n=5
    )

    print(recommendations.to_string(index=False))

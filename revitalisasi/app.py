import pandas as pd
import json

# === 1. BACA DATA EXCEL ===
df = pd.read_excel("data_Source.xlsx")

# === 2. AGREGASI PER PROVINSI (SUM KABUPATEN) ===
rekap_prov = df[df["kode_kab"] != 0].groupby(
    ["kode_pro"], as_index=False
).agg({
    "Jml_rev_paud": "sum",
    "Jml_revi_sd": "sum",
    "Jml_rev_smp": "sum",
    "Jml_rev_sma": "sum",
    "anggaran_rev_paud": "sum",
    "anggaran_rev_sd": "sum",
    "anggaran_rev_smp": "sum",
    "anggaran_rev_sma": "sum",
    "total_jml_rev_sekolah": "sum",
    "total_anggaran_rev": "sum"
})

print("===== HASIL REKAP PROVINSI (SUM DARI KABUPATEN) =====")
print(rekap_prov)

# === 3. BACA GEOJSON DARI Pemilu2019.js ===
with open("Pemilu2019.js", "r", encoding="utf-8") as f:
    content = f.read()

geojson_str = content.replace("var idnProvinces = ", "").rstrip(";")
data = json.loads(geojson_str)

# === 4. UPDATE PROPERTY DI PROVINSI ===
for feature in data["features"]:
    nama_prov_geo = feature["properties"]["NAME_1"].upper()

    # cari kode_pro lewat mapping nama_prov
    prov_mapping = {
        11: "ACEH", 12: "SUMATERA UTARA", 13: "SUMATERA BARAT", 14: "RIAU",
        15: "JAMBI", 16: "SUMATERA SELATAN", 17: "BENGKULU", 18: "LAMPUNG",
        19: "BANGKA-BELITUNG", 21: "KEPULAUAN RIAU", 31: "JAKARTA RAYA",
        32: "JAWA BARAT", 33: "JAWA TENGAH", 34: "YOGYAKARTA", 35: "JAWA TIMUR",
        36: "BANTEN", 51: "BALI", 52: "NUSA TENGGARA BARAT", 53: "NUSA TENGGARA TIMUR",
        61: "KALIMANTAN BARAT", 62: "KALIMANTAN TENGAH", 63: "KALIMANTAN SELATAN",
        64: "KALIMANTAN TIMUR", 65: "KALIMANTAN UTARA", 71: "SULAWESI UTARA",
        72: "SULAWESI TENGAH", 73: "SULAWESI SELATAN", 74: "SULAWESI TENGGARA",
        75: "GORONTALO", 76: "SULAWESI BARAT", 81: "MALUKU", 82: "MALUKU UTARA",
        91: "PAPUA BARAT", 92: "PAPUA BARAT DAYA", 93: "PAPUA TENGAH",
        94: "IRIAN JAYA TENGAH", 95: "PAPUA", 96: "IRIAN JAYA BARAT"
    }

    # cari kode_pro sesuai nama_prov_geo
    kode_pro = None
    for k, v in prov_mapping.items():
        if v == nama_prov_geo:
            kode_pro = k
            break

    if kode_pro is not None:
        row = rekap_prov[rekap_prov["kode_pro"] == kode_pro]
        if not row.empty:
            r = row.iloc[0]
            feature["properties"]["PAUD"] = int(r["Jml_rev_paud"])
            feature["properties"]["SD"] = int(r["Jml_revi_sd"])
            feature["properties"]["SMP"] = int(r["Jml_rev_smp"])
            feature["properties"]["SMA"] = int(r["Jml_rev_sma"])
            feature["properties"]["TOTAL_SEKOLAH"] = int(r["total_jml_rev_sekolah"])
            feature["properties"]["TOTAL_ANGGARAN"] = int(r["total_anggaran_rev"])
        else:
            feature["properties"]["PAUD"] = 0
            feature["properties"]["SD"] = 0
            feature["properties"]["SMP"] = 0
            feature["properties"]["SMA"] = 0
            feature["properties"]["TOTAL_SEKOLAH"] = 0
            feature["properties"]["TOTAL_ANGGARAN"] = 0

# === 4. UPDATE PROPERTY DI PROVINSI + DETAIL KABUPATEN ===
for feature in data["features"]:
    nama_prov_geo = feature["properties"]["NAME_1"].upper()

    kode_pro = None
    for k, v in prov_mapping.items():
        if v == nama_prov_geo:
            kode_pro = k
            break

    if kode_pro is not None:
        # Total per provinsi
        row = rekap_prov[rekap_prov["kode_pro"] == kode_pro]
        
        # Detail kabupaten
        df_kab = df[(df["kode_pro"] == kode_pro) & (df["kode_kab"] != 0)]
        details = []
        for _, r in df_kab.iterrows():
            details.append({
                "nama": r["nama_wilayah"],
                "PAUD": int(r["Jml_rev_paud"]),
                "SD": int(r["Jml_revi_sd"]),
                "SMP": int(r["Jml_rev_smp"]),
                "SMA": int(r["Jml_rev_sma"]),
                "Anggaran_Paud": int(r["anggaran_rev_paud"]),
                "Anggaran_SD": int(r["anggaran_rev_sd"]),
                "Anggaran_SMP": int(r["anggaran_rev_smp"]),
                "Anggaran_SMA": int(r["anggaran_rev_sma"]),
                "TOTAL": int(r["total_jml_rev_sekolah"]),
                "ANGGARAN": int(r["total_anggaran_rev"])
            })

        if not row.empty:
            r = row.iloc[0]
            feature["properties"]["PAUD"] = int(r["Jml_rev_paud"])
            feature["properties"]["SD"] = int(r["Jml_revi_sd"])
            feature["properties"]["SMP"] = int(r["Jml_rev_smp"])
            feature["properties"]["SMA"] = int(r["Jml_rev_sma"])
            feature["properties"]["Anggaran_Paud "] = int(r["anggaran_rev_paud"])
            feature["properties"]["Anggaran_SD "] = int(r["anggaran_rev_sd"])
            feature["properties"]["Anggaran_SMP "] = int(r["anggaran_rev_smp"])
            feature["properties"]["Anggaran_SMA "] = int(r["anggaran_rev_sma"])
            feature["properties"]["TOTAL_SEKOLAH"] = int(r["total_jml_rev_sekolah"])
            feature["properties"]["TOTAL_ANGGARAN"] = int(r["total_anggaran_rev"])
            feature["properties"]["DETAILS"] = details
        else:
            feature["properties"]["DETAILS"] = []


# === 5. SIMPAN ULANG FILE JS ===
with open("Pemilu2019.js", "w", encoding="utf-8") as f:
    f.write("var idnProvinces = ")
    json.dump(data, f)
    f.write(";")

print("✅ Pemilu2019.js berhasil diupdate (pakai SUM kabupaten per provinsi)")

import random
from datetime import datetime, timedelta

# Konfigurasi jumlah data
JUMLAH_PENYEWA_TAMBAHAN = 5000      # Ditambah 2 dari insert_data.sql -> 5002 penyewa
JUMLAH_PENYEWAAN = 500000           # Target 500.000 baris penyewaan
JUMLAH_DETAIL_PENYEWAAN = 500000    # 500.000 baris detail penyewaan
BATCH_SIZE = 1000                   # Multi-row INSERT per 1.000 baris

# Berdasarkan insert_data.sql: id_alat 1..7
ALAT_IDS = [1, 2, 3, 4, 5, 6, 7]
STATUS_SEWA = ["diajukan", "berlangsung", "selesai", "dibatalkan"]
BOBOT_STATUS = [0.10, 0.20, 0.60, 0.10]

NAMA_DEPAN = [
    "Aditya", "Bagas", "Citra", "Dimas", "Eka", "Fajar", "Gita", "Hendra",
    "Indra", "Joko", "Kartika", "Lukman", "Maya", "Nadia", "Oscar", "Putri",
    "Rizky", "Sari", "Taufik", "Utami", "Vina", "Wahyu", "Yusuf", "Zahra"
]
NAMA_BELAKANG = [
    "Pratama", "Saputra", "Wijaya", "Kurniawan", "Hidayat", "Nugroho",
    "Lestari", "Sari", "Ramadhan", "Maulana", "Santoso", "Putra", "Putri",
    "Hakim", "Fauzi", "Puspita", "Ananda", "Setiawan"
]
KOTA = [
    "Indramayu", "Cirebon", "Bandung", "Jakarta", "Bekasi",
    "Semarang", "Yogyakarta", "Purwokerto", "Tegal", "Majalengka"
]

def sql_str(val):
    if val is None:
        return "NULL"
    escaped = str(val).replace("\\", "\\\\").replace("'", "\\'")
    return f"'{escaped}'"

def generate_sql_file(output_path="insert_500k.sql"):
    random.seed(2026)
    base_date = datetime(2025, 1, 1, 8, 0, 0)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("-- ============================================================\n")
        f.write("-- Merbabu Base Camp - insert_500k.sql\n")
        f.write("-- Jalankan setelah create_database.sql, create_tables.sql,\n")
        f.write("-- dan insert_data.sql.\n")
        f.write("-- ============================================================\n")
        f.write("USE db_merbabu_base_camp;\n")
        f.write("SET autocommit = 0;\n")
        f.write("SET unique_checks = 0;\n")
        f.write("SET foreign_key_checks = 0;\n\n")

        # 1. Generate data_penyewa tambahan (id 3 .. 5002)
        f.write("-- 1. Tambahan data_penyewa\n")
        for start in range(1, JUMLAH_PENYEWA_TAMBAHAN + 1, BATCH_SIZE):
            end = min(start + BATCH_SIZE - 1, JUMLAH_PENYEWA_TAMBAHAN)
            rows = []
            for i in range(start, end + 1):
                nama = f"{random.choice(NAMA_DEPAN)} {random.choice(NAMA_BELAKANG)} {i}"
                nik = f"3212{100000000000 + i}"
                telp = f"08{random.randint(11, 99)}{random.randint(10000000, 99999999)}"
                email = None if i % 4 == 0 else f"penyewa{i}@mail.example.com"
                alamat = f"Jl. Pendakian No. {random.randint(1, 300)}, {random.choice(KOTA)}"
                rows.append(
                    f"({sql_str(nama)}, {sql_str(nik)}, {sql_str(telp)}, {sql_str(email)}, {sql_str(alamat)})"
                )
            f.write(
                "INSERT INTO data_penyewa (nama_penyewa, no_identitas, no_telepon, email, alamat) VALUES\n"
                + ",\n".join(rows)
                + ";\n"
            )
        f.write("COMMIT;\n\n")

        total_penyewa = 2 + JUMLAH_PENYEWA_TAMBAHAN

        # 2. Generate 500.000 baris data_penyewaan
        f.write("-- 2. 500.000 data_penyewaan\n")
        for start in range(1, JUMLAH_PENYEWAAN + 1, BATCH_SIZE):
            end = min(start + BATCH_SIZE - 1, JUMLAH_PENYEWAAN)
            rows = []
            for i in range(start, end + 1):
                kode = f"SW-{i:07d}"
                id_penyewa = random.randint(1, total_penyewa)
                tgl_sewa = base_date + timedelta(
                    days=random.randint(0, 600),
                    hours=random.randint(0, 12),
                    minutes=random.choice([0, 15, 30, 45])
                )
                durasi_hari = random.randint(1, 7)
                tgl_kembali = tgl_sewa + timedelta(days=durasi_hari)
                status = random.choices(STATUS_SEWA, weights=BOBOT_STATUS, k=1)[0]
                catatan = None if i % 3 != 0 else f"Catatan sewa ke-{i}"

                rows.append(
                    f"({sql_str(kode)}, {id_penyewa}, {sql_str(tgl_sewa.strftime('%Y-%m-%d %H:%M:%S'))}, "
                    f"{sql_str(tgl_kembali.strftime('%Y-%m-%d %H:%M:%S'))}, {sql_str(status)}, {sql_str(catatan)}, NULL)"
                )
            f.write(
                "INSERT INTO data_penyewaan "
                "(kode_penyewaan, id_penyewa, tanggal_sewa, tanggal_rencana_kembali, status_penyewaan, catatan, id_petugas) VALUES\n"
                + ",\n".join(rows)
                + ";\n"
            )
        f.write("COMMIT;\n\n")

        # 3. Generate 500.000 baris detail_penyewaan
        f.write("-- 3. 500.000 detail_penyewaan\n")
        for start in range(1, JUMLAH_DETAIL_PENYEWAAN + 1, BATCH_SIZE):
            end = min(start + BATCH_SIZE - 1, JUMLAH_DETAIL_PENYEWAAN)
            rows = []
            for i in range(start, end + 1):
                id_penyewaan = ((i - 1) % JUMLAH_PENYEWAAN) + 1
                alat_offset = (i - 1) // JUMLAH_PENYEWAAN
                id_alat = ALAT_IDS[alat_offset % len(ALAT_IDS)]
                jumlah = random.randint(1, 3)
                catatan = None if i % 5 != 0 else "Dicek sebelum keluar base camp"

                rows.append(
                    f"({id_penyewaan}, {id_alat}, {jumlah}, {sql_str(catatan)})"
                )
            f.write(
                "INSERT INTO detail_penyewaan (id_penyewaan, id_alat, jumlah_disewa, catatan) VALUES\n"
                + ",\n".join(rows)
                + ";\n"
            )
        f.write("COMMIT;\n\n")

        f.write("SET foreign_key_checks = 1;\n")
        f.write("SET unique_checks = 1;\n")
        f.write("SET autocommit = 1;\n")

    print(f"Selesai membuat {output_path}")

if __name__ == "__main__":
    generate_sql_file()
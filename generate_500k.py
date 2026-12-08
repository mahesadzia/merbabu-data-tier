import random
from datetime import datetime, timedelta

# ==========================================
# KONFIGURASI UTAMA
# ==========================================
TOTAL_PEMINJAMAN = 500_000
BATCH_SIZE = 5_000
OUTPUT_SQL_FILE = "seed_500k_full.sql"

JUMLAH_KATEGORI = 6
JUMLAH_PENYEWA = 500
JUMLAH_PETUGAS = 10
JUMLAH_ALAT = 20

DDL_SQL = """CREATE DATABASE IF NOT EXISTS `db_merbabu_base_camp`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `db_merbabu_base_camp`;

-- 1. Master Data: kategori_alat
CREATE TABLE `kategori_alat` (
  `id_kategori` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas unik kategori',
  `nama_kategori` VARCHAR(100) NOT NULL COMMENT 'Nama kategori alat',
  `deskripsi` TEXT NULL COMMENT 'Keterangan kategori',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui',
  PRIMARY KEY (`id_kategori`),
  UNIQUE KEY `uq_kategori_alat_nama_kategori` (`nama_kategori`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Master Data: data_penyewa
CREATE TABLE `data_penyewa` (
  `id_penyewa` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas unik penyewa',
  `nama_penyewa` VARCHAR(100) NOT NULL COMMENT 'Nama lengkap penyewa',
  `no_identitas` VARCHAR(30) NULL COMMENT 'Nomor identitas jika diperlukan; pertimbangkan pembatasan akses',
  `no_telepon` VARCHAR(20) NOT NULL COMMENT 'Nomor kontak penyewa',
  `email` VARCHAR(100) NULL COMMENT 'Alamat email',
  `alamat` TEXT NULL COMMENT 'Alamat penyewa',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui',
  PRIMARY KEY (`id_penyewa`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Akses dan Pencatatan Petugas: data_petugas
CREATE TABLE `data_petugas` (
  `id_petugas` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas unik petugas',
  `nama_petugas` VARCHAR(100) NOT NULL COMMENT 'Nama petugas',
  `username` VARCHAR(50) NOT NULL COMMENT 'Nama pengguna untuk login',
  `password` VARCHAR(255) NOT NULL COMMENT 'Password disimpan sebagai hash, bukan teks asli',
  `role` ENUM('admin', 'petugas') NOT NULL COMMENT 'Hak akses pengguna',
  `status_akun` ENUM('aktif', 'nonaktif') NOT NULL COMMENT 'Status akun petugas',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui',
  PRIMARY KEY (`id_petugas`),
  UNIQUE KEY `uq_data_petugas_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Master Data: data_alat
CREATE TABLE `data_alat` (
  `id_alat` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas unik alat',
  `id_kategori` BIGINT UNSIGNED NOT NULL COMMENT 'Kategori alat',
  `kode_alat` VARCHAR(20) NOT NULL COMMENT 'Kode unik inventaris',
  `nama_alat` VARCHAR(100) NOT NULL COMMENT 'Nama alat',
  `merek` VARCHAR(50) NULL COMMENT 'Merek alat',
  `spesifikasi` TEXT NULL COMMENT 'Detail spesifikasi alat',
  `jumlah_total` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Total unit yang dimiliki',
  `satuan` VARCHAR(20) NOT NULL COMMENT 'Satuan inventaris',
  `foto_alat` VARCHAR(255) NULL COMMENT 'Nama/lokasi file foto',
  `status_data` ENUM('aktif', 'nonaktif') NOT NULL DEFAULT 'aktif' COMMENT 'Status pencatatan alat',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat (Laravel timestamps)',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui (Laravel timestamps)',
  PRIMARY KEY (`id_alat`),
  UNIQUE KEY `uq_data_alat_kode_alat` (`kode_alat`),
  KEY `idx_data_alat_id_kategori` (`id_kategori`),
  CONSTRAINT `fk_data_alat_kategori`
    FOREIGN KEY (`id_kategori`) REFERENCES `kategori_alat` (`id_kategori`)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Operasional Penyewaan: data_penyewaan
CREATE TABLE `data_penyewaan` (
  `id_penyewaan` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas unik penyewaan',
  `kode_penyewaan` VARCHAR(30) NOT NULL COMMENT 'Nomor referensi penyewaan',
  `id_penyewa` BIGINT UNSIGNED NOT NULL COMMENT 'Penyewa yang melakukan penyewaan',
  `tanggal_sewa` DATE NOT NULL COMMENT 'Tanggal mulai penyewaan',
  `tanggal_rencana_kembali` DATE NOT NULL COMMENT 'Tanggal rencana pengembalian',
  `status_penyewaan` ENUM('diajukan', 'berlangsung', 'selesai', 'dibatalkan') NOT NULL COMMENT 'Status proses penyewaan',
  `catatan` TEXT NULL COMMENT 'Catatan operasional',
  `id_petugas` BIGINT UNSIGNED NULL COMMENT 'Petugas yang mencatat penyewaan',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui',
  PRIMARY KEY (`id_penyewaan`),
  UNIQUE KEY `uq_data_penyewaan_kode_penyewaan` (`kode_penyewaan`),
  KEY `idx_data_penyewaan_id_penyewa` (`id_penyewa`),
  KEY `idx_data_penyewaan_id_petugas` (`id_petugas`),
  CONSTRAINT `fk_data_penyewaan_penyewa`
    FOREIGN KEY (`id_penyewa`) REFERENCES `data_penyewa` (`id_penyewa`)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT `fk_data_penyewaan_petugas`
    FOREIGN KEY (`id_petugas`) REFERENCES `data_petugas` (`id_petugas`)
    ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Operasional Penyewaan: detail_penyewaan
CREATE TABLE `detail_penyewaan` (
  `id_detail_penyewaan` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas unik detail penyewaan',
  `id_penyewaan` BIGINT UNSIGNED NOT NULL COMMENT 'Penyewaan induk',
  `id_alat` BIGINT UNSIGNED NOT NULL COMMENT 'Alat yang disewa',
  `jumlah_disewa` INT UNSIGNED NOT NULL COMMENT 'Jumlah unit alat yang disewa',
  `catatan` TEXT NULL COMMENT 'Catatan khusus item',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui',
  PRIMARY KEY (`id_detail_penyewaan`),
  KEY `idx_detail_penyewaan_id_penyewaan` (`id_penyewaan`),
  KEY `idx_detail_penyewaan_id_alat` (`id_alat`),
  CONSTRAINT `fk_detail_penyewaan_penyewaan`
    FOREIGN KEY (`id_penyewaan`) REFERENCES `data_penyewaan` (`id_penyewaan`)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT `fk_detail_penyewaan_alat`
    FOREIGN KEY (`id_alat`) REFERENCES `data_alat` (`id_alat`)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Operasional Penyewaan: pengembalian_alat
CREATE TABLE `pengembalian_alat` (
  `id_pengembalian` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas unik pengembalian',
  `kode_pengembalian` VARCHAR(30) NOT NULL COMMENT 'Nomor referensi pengembalian',
  `id_penyewaan` BIGINT UNSIGNED NOT NULL COMMENT 'Penyewaan yang dikembalikan',
  `tanggal_pengembalian` DATETIME NOT NULL COMMENT 'Tanggal dan waktu alat diterima',
  `id_petugas` BIGINT UNSIGNED NULL COMMENT 'Petugas penerima alat',
  `catatan` TEXT NULL COMMENT 'Catatan proses pengembalian',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui',
  PRIMARY KEY (`id_pengembalian`),
  UNIQUE KEY `uq_pengembalian_alat_kode_pengembalian` (`kode_pengembalian`),
  KEY `idx_pengembalian_alat_id_penyewaan` (`id_penyewaan`),
  KEY `idx_pengembalian_alat_id_petugas` (`id_petugas`),
  CONSTRAINT `fk_pengembalian_alat_penyewaan`
    FOREIGN KEY (`id_penyewaan`) REFERENCES `data_penyewaan` (`id_penyewaan`)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT `fk_pengembalian_alat_petugas`
    FOREIGN KEY (`id_petugas`) REFERENCES `data_petugas` (`id_petugas`)
    ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Operasional Penyewaan: detail_pengembalian
CREATE TABLE `detail_pengembalian` (
  `id_detail_pengembalian` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas detail pengembalian',
  `id_pengembalian` BIGINT UNSIGNED NOT NULL COMMENT 'Pengembalian induk',
  `id_detail_penyewaan` BIGINT UNSIGNED NOT NULL COMMENT 'Item penyewaan yang dikembalikan',
  `jumlah_kembali` INT UNSIGNED NOT NULL COMMENT 'Jumlah unit yang diterima kembali',
  `kondisi_alat` ENUM('baik', 'rusak_ringan', 'rusak_berat', 'hilang') NOT NULL COMMENT 'Kondisi alat setelah digunakan',
  `keterangan` TEXT NULL COMMENT 'Catatan kondisi alat',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui',
  PRIMARY KEY (`id_detail_pengembalian`),
  KEY `idx_detail_pengembalian_id_pengembalian` (`id_pengembalian`),
  KEY `idx_detail_pengembalian_id_detail_penyewaan` (`id_detail_penyewaan`),
  CONSTRAINT `fk_detail_pengembalian_pengembalian`
    FOREIGN KEY (`id_pengembalian`) REFERENCES `pengembalian_alat` (`id_pengembalian`)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT `fk_detail_pengembalian_detail_penyewaan`
    FOREIGN KEY (`id_detail_penyewaan`) REFERENCES `detail_penyewaan` (`id_detail_penyewaan`)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Inventaris: pemeliharaan_alat
CREATE TABLE `pemeliharaan_alat` (
  `id_pemeliharaan` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identitas catatan pemeliharaan',
  `id_alat` BIGINT UNSIGNED NOT NULL COMMENT 'Alat yang diperiksa/dirawat',
  `tanggal_pemeliharaan` DATE NOT NULL COMMENT 'Tanggal pemeriksaan atau perawatan',
  `jenis_pemeliharaan` ENUM('pemeriksaan', 'perawatan', 'perbaikan') NOT NULL COMMENT 'Jenis kegiatan pemeliharaan',
  `jumlah_unit` INT UNSIGNED NOT NULL COMMENT 'Jumlah unit yang ditangani',
  `deskripsi` TEXT NOT NULL COMMENT 'Detail pekerjaan pemeliharaan',
  `status_pemeliharaan` ENUM('dijadwalkan', 'proses', 'selesai') NOT NULL COMMENT 'Status pekerjaan',
  `id_petugas` BIGINT UNSIGNED NULL COMMENT 'Petugas yang menangani',
  `created_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data dibuat',
  `updated_at` TIMESTAMP NULL DEFAULT NULL COMMENT 'Waktu data diperbarui',
  PRIMARY KEY (`id_pemeliharaan`),
  KEY `idx_pemeliharaan_alat_id_alat` (`id_alat`),
  KEY `idx_pemeliharaan_alat_id_petugas` (`id_petugas`),
  CONSTRAINT `fk_pemeliharaan_alat_alat`
    FOREIGN KEY (`id_alat`) REFERENCES `data_alat` (`id_alat`)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT `fk_pemeliharaan_alat_petugas`
    FOREIGN KEY (`id_petugas`) REFERENCES `data_petugas` (`id_petugas`)
    ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

KATEGORI_SEED = [
    (1, "Peralatan Tidur", "Tenda, sleeping bag, dan matras gunung"),
    (2, "Peralatan Masak", "Kompor portable, nesting, dan gas kaleng"),
    (3, "Penerangan", "Headlamp dan lampu tenda"),
    (4, "Tas & Carrier", "Carrier 40L-60L dan daypack"),
    (5, "Pakaian & Alas Kaki", "Jaket gunung, trekking pole, dan rain cover"),
    (6, "Navigasi & Keamanan", "Kompas, trekking gear, dan perlengkapan base camp"),
]

ALAT_SEED = [
    (1, 1, "ALT001", "Tenda Dome Kapasitas 4", "Consina", "Double layer kapasitas 4 orang", 25, "Unit", "tenda_dome_4.jpg"),
    (2, 1, "ALT002", "Sleeping Bag Polar", "Eiger", "Nyaman untuk suhu pegunungan", 60, "Unit", "sleeping_bag.jpg"),
    (3, 1, "ALT003", "Matras Spons Foil", "Arei", "Matras gulung anti lembap", 50, "Unit", "matras.jpg"),
    (4, 2, "ALT004", "Kompor Portable Mini", "Fire-Maple", "Kompor lipat ringan", 35, "Unit", "kompor.jpg"),
    (5, 2, "ALT005", "Nesting Cooking Set", "Consina", "Panci masak camping 1 set", 30, "Set", "nesting.jpg"),
    (6, 3, "ALT006", "Headlamp LED 300LM", "Eiger", "Lampu kepala untuk jalur malam", 45, "Unit", "headlamp.jpg"),
    (7, 4, "ALT007", "Carrier 60L", "Deuter", "Tas ransel gunung kapasitas 60 liter", 20, "Unit", "carrier_60l.jpg"),
    (8, 5, "ALT008", "Trekking Pole", "Arei", "Tongkat bantu jalan menanjak", 40, "Pasang", "trekking_pole.jpg"),
    (9, 5, "ALT009", "Jaket Gunung Windproof", "Consina", "Jaket tahan angin dan gerimis", 30, "Unit", "jaket.jpg"),
    (10, 6, "ALT010", "Lampu Tenda Rechargeable", "Naturehike", "Lampu gantung tenda", 25, "Unit", "lampu_tenda.jpg"),
]

NAMA_DEPAN = ["Budi", "Siti", "Rizky", "Ayu", "Dimas", "Nadia", "Fajar", "Putri", "Bagus", "Dewi", "Hendra", "Laras"]
NAMA_BELAKANG = ["Santoso", "Wijaya", "Pratama", "Kusuma", "Nugroho", "Saputra", "Rahmawati", "Hidayat", "Utami", "Kurniawan"]
KOTA_ASAL = ["Boyolali", "Salatiga", "Magelang", "Semarang", "Solo", "Klaten", "Yogyakarta", "Cirebon"]

STATUS_LIST = ["diajukan", "berlangsung", "selesai", "dibatalkan"]
STATUS_WEIGHTS = [0.05, 0.10, 0.80, 0.05]

CATATAN_SEWA = [
    "Untuk pendakian jalur Selo",
    "Untuk pendakian jalur Suwanting",
    "Untuk kegiatan camp akhir pekan",
    "Sewa rombongan pecinta alam",
    None,
]

KONDISI_ITEM_CATATAN = [
    "Standar peminjaman base camp",
    "Cek kelengkapan frame dan pasak",
    "Prioritas alat kondisi prima",
    None,
]


def sql_escape(val):
    if val is None:
        return "NULL"
    escaped = str(val).replace("\\", "\\\\").replace("'", "\\'")
    return f"'{escaped}'"


def random_date_and_timestamps(rng):
    start_base = datetime(2024, 1, 1, 8, 0, 0)
    offset_days = rng.randint(0, 1070)
    offset_seconds = rng.randint(0, 36000)

    created_dt = start_base + timedelta(days=offset_days, seconds=offset_seconds)
    tgl_sewa = created_dt.date()
    durasi_hari = rng.randint(1, 5)
    tgl_kembali = tgl_sewa + timedelta(days=durasi_hari)
    updated_dt = created_dt + timedelta(hours=rng.randint(0, 48))

    return (
        tgl_sewa.strftime("%Y-%m-%d"),
        tgl_kembali.strftime("%Y-%m-%d"),
        created_dt.strftime("%Y-%m-%d %H:%M:%S"),
        updated_dt.strftime("%Y-%m-%d %H:%M:%S"),
    )


def build_full_sql(filename=OUTPUT_SQL_FILE, total_peminjaman=TOTAL_PEMINJAMAN, batch_size=BATCH_SIZE):
    rng = random.Random(42)
    ts_seed = "2026-12-07 09:00:00"

    with open(filename, "w", encoding="utf-8") as f:
        f.write("SET NAMES utf8mb4;\n")
        f.write("SET FOREIGN_KEY_CHECKS = 0;\n")
        f.write("SET AUTOCOMMIT = 0;\n")
        f.write("START TRANSACTION;\n\n")

        # 1. Database & Tabel DDL
        f.write(DDL_SQL.strip() + "\n\n")

        # 2. Seed kategori_alat
        kat_rows = [
            f"({k_id}, {sql_escape(nama)}, {sql_escape(desk)}, '{ts_seed}', '{ts_seed}')"
            for k_id, nama, desk in KATEGORI_SEED
        ]
        f.write(
            "INSERT INTO `kategori_alat` (`id_kategori`, `nama_kategori`, `deskripsi`, `created_at`, `updated_at`) VALUES\n"
            + ",\n".join(kat_rows)
            + ";\n\n"
        )

        # 3. Seed data_petugas
        petugas_rows = []
        for p_id in range(1, JUMLAH_PETUGAS + 1):
            nama_p = f"{rng.choice(NAMA_DEPAN)} {rng.choice(NAMA_BELAKANG)}"
            uname = f"petugas{p_id}"
            role = "admin" if p_id == 1 else "petugas"
            petugas_rows.append(
                f"({p_id}, {sql_escape(nama_p)}, {sql_escape(uname)}, "
                f"'$2y$10$examplehashpasswordforseedonly000000000000000000000000', "
                f"'{role}', 'aktif', '{ts_seed}', '{ts_seed}')"
            )
        f.write(
            "INSERT INTO `data_petugas` (`id_petugas`, `nama_petugas`, `username`, `password`, `role`, `status_akun`, `created_at`, `updated_at`) VALUES\n"
            + ",\n".join(petugas_rows)
            + ";\n\n"
        )

        # 4. Seed data_penyewa
        penyewa_rows = []
        for s_id in range(1, JUMLAH_PENYEWA + 1):
            nama_s = f"{rng.choice(NAMA_DEPAN)} {rng.choice(NAMA_BELAKANG)} {s_id}"
            nik = f"3321{100000000000 + s_id}"
            no_telp = f"08{rng.randint(11, 99)}{rng.randint(10000000, 99999999)}"
            email = f"penyewa{s_id}@example.com"
            alamat = rng.choice(KOTA_ASAL)
            penyewa_rows.append(
                f"({s_id}, {sql_escape(nama_s)}, {sql_escape(nik)}, {sql_escape(no_telp)}, "
                f"{sql_escape(email)}, {sql_escape(alamat)}, '{ts_seed}', '{ts_seed}')"
            )
        f.write(
            "INSERT INTO `data_penyewa` (`id_penyewa`, `nama_penyewa`, `no_identitas`, `no_telepon`, `email`, `alamat`, `created_at`, `updated_at`) VALUES\n"
            + ",\n".join(penyewa_rows)
            + ";\n\n"
        )

        # 5. Seed data_alat
        alat_rows = [
            f"({a_id}, {k_id}, {sql_escape(kode)}, {sql_escape(nama)}, {sql_escape(merek)}, "
            f"{sql_escape(spek)}, {jml}, {sql_escape(satuan)}, {sql_escape(foto)}, 'aktif', '{ts_seed}', '{ts_seed}')"
            for a_id, k_id, kode, nama, merek, spek, jml, satuan, foto in ALAT_SEED
        ]
        f.write(
            "INSERT INTO `data_alat` (`id_alat`, `id_kategori`, `kode_alat`, `nama_alat`, `merek`, `spesifikasi`, `jumlah_total`, `satuan`, `foto_alat`, `status_data`, `created_at`, `updated_at`) VALUES\n"
            + ",\n".join(alat_rows)
            + ";\n\n"
        )

        # 6. Seed 500.000 data_penyewaan + detail_penyewaan per batch
        detail_id = 1
        id_penyewa_pool = list(range(1, JUMLAH_PENYEWA + 1))
        id_petugas_pool = list(range(1, JUMLAH_PETUGAS + 1))
        id_alat_pool = [a[0] for a in ALAT_SEED]

        for start_idx in range(1, total_peminjaman + 1, batch_size):
            end_idx = min(start_idx + batch_size - 1, total_peminjaman)
            penyewaan_rows = []
            detail_rows = []

            for penyewaan_id in range(start_idx, end_idx + 1):
                tgl_sewa, tgl_kembali, created_at, updated_at = random_date_and_timestamps(rng)
                tahun_kode = tgl_sewa[:4]
                kode_penyewaan = f"SWA-{tahun_kode}-{penyewaan_id:07d}"

                id_penyewa = rng.choice(id_penyewa_pool)
                id_petugas = None if rng.random() < 0.05 else rng.choice(id_petugas_pool)
                status = rng.choices(STATUS_LIST, weights=STATUS_WEIGHTS, k=1)[0]
                catatan_sewa = rng.choice(CATATAN_SEWA)

                penyewaan_rows.append(
                    f"({penyewaan_id}, {sql_escape(kode_penyewaan)}, {id_penyewa}, "
                    f"{sql_escape(tgl_sewa)}, {sql_escape(tgl_kembali)}, {sql_escape(status)}, "
                    f"{sql_escape(catatan_sewa)}, {id_petugas if id_petugas is not None else 'NULL'}, "
                    f"{sql_escape(created_at)}, {sql_escape(updated_at)})"
                )

                jumlah_item = rng.randint(1, 3)
                alat_terpilih = rng.sample(id_alat_pool, k=jumlah_item)

                for id_alat in alat_terpilih:
                    jumlah_disewa = rng.randint(1, 3)
                    catatan_detail = rng.choice(KONDISI_ITEM_CATATAN)
                    detail_rows.append(
                        f"({detail_id}, {penyewaan_id}, {id_alat}, {jumlah_disewa}, "
                        f"{sql_escape(catatan_detail)}, {sql_escape(created_at)}, {sql_escape(updated_at)})"
                    )
                    detail_id += 1

            f.write(
                "INSERT INTO `data_penyewaan` "
                "(`id_penyewaan`, `kode_penyewaan`, `id_penyewa`, `tanggal_sewa`, "
                "`tanggal_rencana_kembali`, `status_penyewaan`, `catatan`, `id_petugas`, "
                "`created_at`, `updated_at`) VALUES\n"
                + ",\n".join(penyewaan_rows)
                + ";\n\n"
            )

            f.write(
                "INSERT INTO `detail_penyewaan` "
                "(`id_detail_penyewaan`, `id_penyewaan`, `id_alat`, `jumlah_disewa`, "
                "`catatan`, `created_at`, `updated_at`) VALUES\n"
                + ",\n".join(detail_rows)
                + ";\n\n"
            )

            if end_idx % 50_000 == 0 or end_idx == total_peminjaman:
                print(f"Progress: {end_idx:,} / {total_peminjaman:,} data peminjaman...")

        f.write("COMMIT;\n")
        f.write("SET FOREIGN_KEY_CHECKS = 1;\n")

    print(f"Selesai! File '{filename}' siap diimport sekali jalan.")


if __name__ == "__main__":
    build_full_sql()
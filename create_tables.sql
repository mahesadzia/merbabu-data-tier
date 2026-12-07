-- ============================================================
-- Merbabu Base Camp - create_tables.sql
-- 9 tabel + 1 view ketersediaan.
-- Urutan pembuatan mengikuti ketergantungan foreign key.
-- ============================================================
USE db_merbabu_base_camp;

-- 1. kategori_alat -------------------------------------------
CREATE TABLE kategori_alat (
    id_kategori    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    nama_kategori  VARCHAR(100)    NOT NULL,
    deskripsi      TEXT            NULL,
    created_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_kategori),
    UNIQUE KEY uq_kategori_nama (nama_kategori)
) ENGINE=InnoDB;

-- 2. data_petugas --------------------------------------------
-- password WAJIB berisi hash (mis. BCrypt), bukan teks asli.
CREATE TABLE data_petugas (
    id_petugas    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    nama_petugas  VARCHAR(100)    NOT NULL,
    username      VARCHAR(50)     NOT NULL,
    password      VARCHAR(255)    NOT NULL,
    role          ENUM('admin','petugas') NOT NULL DEFAULT 'petugas',
    status_akun   ENUM('aktif','nonaktif') NOT NULL DEFAULT 'aktif',
    created_at    TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_petugas),
    UNIQUE KEY uq_petugas_username (username)
) ENGINE=InnoDB;

-- 3. data_penyewa --------------------------------------------
CREATE TABLE data_penyewa (
    id_penyewa    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    nama_penyewa  VARCHAR(100)    NOT NULL,
    no_identitas  VARCHAR(50)     NULL,
    no_telepon    VARCHAR(20)     NOT NULL,
    email         VARCHAR(100)    NULL,
    alamat        TEXT            NULL,
    created_at    TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_penyewa),
    KEY idx_penyewa_nama (nama_penyewa),
    KEY idx_penyewa_identitas (no_identitas)
) ENGINE=InnoDB;

-- 4. data_alat -----------------------------------------------
CREATE TABLE data_alat (
    id_alat       BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_kategori   BIGINT UNSIGNED NOT NULL,
    kode_alat     VARCHAR(30)     NOT NULL,
    nama_alat     VARCHAR(100)    NOT NULL,
    merek         VARCHAR(100)    NULL,
    spesifikasi   TEXT            NULL,
    jumlah_total  INT UNSIGNED    NOT NULL DEFAULT 0,
    satuan        VARCHAR(30)     NOT NULL DEFAULT 'unit',
    foto_alat     VARCHAR(255)    NULL,
    status_data   ENUM('aktif','nonaktif') NOT NULL DEFAULT 'aktif',
    created_at    TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_alat),
    UNIQUE KEY uq_alat_kode (kode_alat),
    KEY idx_alat_kategori (id_kategori),
    KEY idx_alat_nama (nama_alat),
    CONSTRAINT fk_alat_kategori FOREIGN KEY (id_kategori)
        REFERENCES kategori_alat (id_kategori)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 5. data_penyewaan ------------------------------------------
CREATE TABLE data_penyewaan (
    id_penyewaan             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    kode_penyewaan           VARCHAR(30)     NOT NULL,
    id_penyewa               BIGINT UNSIGNED NOT NULL,
    tanggal_sewa             DATETIME        NOT NULL,
    tanggal_rencana_kembali  DATETIME        NOT NULL,
    status_penyewaan         ENUM('diajukan','berlangsung','selesai','dibatalkan')
                             NOT NULL DEFAULT 'diajukan',
    catatan                  TEXT            NULL,
    id_petugas               BIGINT UNSIGNED NULL,
    created_at               TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at               TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_penyewaan),
    UNIQUE KEY uq_penyewaan_kode (kode_penyewaan),
    KEY idx_penyewaan_penyewa (id_penyewa),
    KEY idx_penyewaan_petugas (id_petugas),
    KEY idx_penyewaan_periode (tanggal_sewa, tanggal_rencana_kembali),
    KEY idx_penyewaan_status (status_penyewaan),
    CONSTRAINT chk_penyewaan_tanggal CHECK (tanggal_rencana_kembali > tanggal_sewa),
    CONSTRAINT fk_penyewaan_penyewa FOREIGN KEY (id_penyewa)
        REFERENCES data_penyewa (id_penyewa)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_penyewaan_petugas FOREIGN KEY (id_petugas)
        REFERENCES data_petugas (id_petugas)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;

-- 6. detail_penyewaan ----------------------------------------
CREATE TABLE detail_penyewaan (
    id_detail_penyewaan  BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_penyewaan         BIGINT UNSIGNED NOT NULL,
    id_alat              BIGINT UNSIGNED NOT NULL,
    jumlah_disewa        INT UNSIGNED    NOT NULL,
    catatan              TEXT            NULL,
    created_at           TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at           TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_detail_penyewaan),
    UNIQUE KEY uq_detail_penyewaan_alat (id_penyewaan, id_alat),
    KEY idx_detail_penyewaan_alat (id_alat),
    CONSTRAINT chk_detail_penyewaan_jumlah CHECK (jumlah_disewa > 0),
    CONSTRAINT fk_detail_penyewaan_induk FOREIGN KEY (id_penyewaan)
        REFERENCES data_penyewaan (id_penyewaan)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_detail_penyewaan_alat FOREIGN KEY (id_alat)
        REFERENCES data_alat (id_alat)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 7. pengembalian_alat ---------------------------------------
-- Satu penyewaan boleh punya banyak baris pengembalian (bertahap).
CREATE TABLE pengembalian_alat (
    id_pengembalian       BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    kode_pengembalian     VARCHAR(30)     NOT NULL,
    id_penyewaan          BIGINT UNSIGNED NOT NULL,
    tanggal_pengembalian  DATETIME        NOT NULL,
    id_petugas            BIGINT UNSIGNED NULL,
    catatan               TEXT            NULL,
    created_at            TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at            TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_pengembalian),
    UNIQUE KEY uq_pengembalian_kode (kode_pengembalian),
    KEY idx_pengembalian_penyewaan (id_penyewaan),
    KEY idx_pengembalian_petugas (id_petugas),
    KEY idx_pengembalian_tanggal (tanggal_pengembalian),
    CONSTRAINT fk_pengembalian_penyewaan FOREIGN KEY (id_penyewaan)
        REFERENCES data_penyewaan (id_penyewaan)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_pengembalian_petugas FOREIGN KEY (id_petugas)
        REFERENCES data_petugas (id_petugas)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;

-- 8. detail_pengembalian -------------------------------------
-- Satu baris = sejumlah unit dengan SATU kondisi. Jika dari 5 unit
-- 4 baik dan 1 rusak, buat dua baris untuk id_detail_penyewaan yang sama.
-- Validasi jumlah_kembali <= sisa belum kembali dilakukan di Service Layer.
CREATE TABLE detail_pengembalian (
    id_detail_pengembalian  BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_pengembalian         BIGINT UNSIGNED NOT NULL,
    id_detail_penyewaan     BIGINT UNSIGNED NOT NULL,
    jumlah_kembali          INT UNSIGNED    NOT NULL,
    kondisi_alat            ENUM('baik','rusak_ringan','rusak_berat','hilang') NOT NULL DEFAULT 'baik',
    keterangan              TEXT            NULL,
    created_at              TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_detail_pengembalian),
    KEY idx_detail_kembali_pengembalian (id_pengembalian),
    KEY idx_detail_kembali_detail_sewa (id_detail_penyewaan),
    CONSTRAINT chk_detail_kembali_jumlah CHECK (jumlah_kembali > 0),
    CONSTRAINT fk_detail_kembali_induk FOREIGN KEY (id_pengembalian)
        REFERENCES pengembalian_alat (id_pengembalian)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_detail_kembali_detail_sewa FOREIGN KEY (id_detail_penyewaan)
        REFERENCES detail_penyewaan (id_detail_penyewaan)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 9. pemeliharaan_alat ---------------------------------------
CREATE TABLE pemeliharaan_alat (
    id_pemeliharaan       BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_alat               BIGINT UNSIGNED NOT NULL,
    tanggal_pemeliharaan  DATETIME        NOT NULL,
    jenis_pemeliharaan    ENUM('pemeriksaan','perawatan','perbaikan') NOT NULL,
    jumlah_unit           INT UNSIGNED    NOT NULL,
    deskripsi             TEXT            NULL,
    status_pemeliharaan   ENUM('dijadwalkan','proses','selesai') NOT NULL DEFAULT 'dijadwalkan',
    id_petugas            BIGINT UNSIGNED NULL,
    created_at            TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at            TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_pemeliharaan),
    KEY idx_pemeliharaan_alat (id_alat),
    KEY idx_pemeliharaan_petugas (id_petugas),
    KEY idx_pemeliharaan_status (status_pemeliharaan),
    CONSTRAINT chk_pemeliharaan_jumlah CHECK (jumlah_unit > 0),
    CONSTRAINT fk_pemeliharaan_alat FOREIGN KEY (id_alat)
        REFERENCES data_alat (id_alat)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_pemeliharaan_petugas FOREIGN KEY (id_petugas)
        REFERENCES data_petugas (id_petugas)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;

-- ============================================================
-- VIEW: ketersediaan alat SAAT INI (snapshot, bukan per rentang tanggal)
-- Asumsi perhitungan:
--   sedang_disewa  = jumlah disewa pada penyewaan 'berlangsung' dikurangi
--                    jumlah yang sudah dikembalikan
--   tidak_layak    = unit kembali berkondisi rusak_berat / hilang
--   dalam_perawatan= unit pada pemeliharaan berstatus 'proses'
-- Catatan: jika unit rusak_berat juga dicatat di pemeliharaan 'proses',
-- unit tersebut terhitung dua kali. Tentukan aturan pencatatannya.
-- Pengecekan bentrok per rentang tanggal tetap dilakukan di Service Layer.
-- ============================================================
CREATE OR REPLACE VIEW v_ketersediaan_alat AS
SELECT
    a.id_alat,
    a.kode_alat,
    a.nama_alat,
    a.jumlah_total,
    COALESCE(s.sedang_disewa, 0)    AS sedang_disewa,
    COALESCE(t.tidak_layak, 0)      AS tidak_layak,
    COALESCE(p.dalam_perawatan, 0)  AS dalam_perawatan,
    CAST(a.jumlah_total AS SIGNED)
      - COALESCE(s.sedang_disewa, 0)
      - COALESCE(t.tidak_layak, 0)
      - COALESCE(p.dalam_perawatan, 0) AS jumlah_tersedia
FROM data_alat a
LEFT JOIN (
    SELECT dp.id_alat,
           SUM(dp.jumlah_disewa - COALESCE(k.kembali, 0)) AS sedang_disewa
    FROM detail_penyewaan dp
    JOIN data_penyewaan ps ON ps.id_penyewaan = dp.id_penyewaan
                          AND ps.status_penyewaan = 'berlangsung'
    LEFT JOIN (
        SELECT id_detail_penyewaan, SUM(jumlah_kembali) AS kembali
        FROM detail_pengembalian
        GROUP BY id_detail_penyewaan
    ) k ON k.id_detail_penyewaan = dp.id_detail_penyewaan
    GROUP BY dp.id_alat
) s ON s.id_alat = a.id_alat
LEFT JOIN (
    SELECT dp.id_alat, SUM(dk.jumlah_kembali) AS tidak_layak
    FROM detail_pengembalian dk
    JOIN detail_penyewaan dp ON dp.id_detail_penyewaan = dk.id_detail_penyewaan
    WHERE dk.kondisi_alat IN ('rusak_berat','hilang')
    GROUP BY dp.id_alat
) t ON t.id_alat = a.id_alat
LEFT JOIN (
    SELECT id_alat, SUM(jumlah_unit) AS dalam_perawatan
    FROM pemeliharaan_alat
    WHERE status_pemeliharaan = 'proses'
    GROUP BY id_alat
) p ON p.id_alat = a.id_alat;

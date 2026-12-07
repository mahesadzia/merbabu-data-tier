-- ============================================================
-- Merbabu Base Camp - insert_data.sql
-- Data contoh untuk pengembangan. Jalankan setelah create_tables.sql.
-- data_petugas sengaja TIDAK diisi: password harus berupa hash (BCrypt)
-- yang dibuat oleh aplikasi. Buat akun admin pertama lewat kode/seeder Java.
-- ============================================================
USE db_merbabu_base_camp;

INSERT INTO kategori_alat (nama_kategori, deskripsi) VALUES
('Tenda',          'Tenda berbagai kapasitas'),
('Tas Gunung',     'Carrier dan daypack'),
('Perlengkapan Tidur', 'Sleeping bag, matras, dan sejenisnya'),
('Peralatan Masak','Kompor, nesting, dan gas'),
('Penerangan',     'Headlamp dan lampu tenda');

INSERT INTO data_alat (id_kategori, kode_alat, nama_alat, merek, spesifikasi, jumlah_total, satuan) VALUES
(1, 'TND-001', 'Tenda Dome Kapasitas 4', NULL, 'Double layer, kapasitas 4 orang', 6, 'unit'),
(1, 'TND-002', 'Tenda Dome Kapasitas 2', NULL, 'Double layer, kapasitas 2 orang', 8, 'unit'),
(2, 'TAS-001', 'Carrier 60L',            NULL, 'Dilengkapi rain cover', 10, 'unit'),
(3, 'SLP-001', 'Sleeping Bag',           NULL, NULL, 15, 'unit'),
(3, 'MTR-001', 'Matras Gulung',          NULL, NULL, 20, 'unit'),
(4, 'KMP-001', 'Kompor Portable',        NULL, NULL, 8,  'unit'),
(5, 'HDL-001', 'Headlamp',               NULL, NULL, 12, 'unit');

INSERT INTO data_penyewa (nama_penyewa, no_identitas, no_telepon, email, alamat) VALUES
('Penyewa Contoh 1', '0000000000000001', '081200000001', 'contoh1@example.com', 'Alamat contoh 1'),
('Penyewa Contoh 2', '0000000000000002', '081200000002', NULL, 'Alamat contoh 2');

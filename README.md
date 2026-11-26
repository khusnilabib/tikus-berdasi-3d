# Tikus Berdasi 3D - Karakter GLB untuk Babylon.js

Aset karakter 3D tikus antropomorfik: **kepala tikus**, **anggota badan manusia**, dan **dasi merah**. Model dibangun secara prosedural (murni Python, tanpa Blender) dan diekspor sebagai glTF 2.0 biner (GLB) yang siap dimuat di Babylon.js.

![Pratinjau karakter](docs/preview.png)

## Spesifikasi

- Format: GLB (glTF 2.0), satuan meter, sumbu Y ke atas, wajah menghadap +Z
- Tinggi karakter: sekitar 1,44 unit
- Pose: berdiri, lengan sedikit terbuka (A-pose ringan) - siap untuk rigging
- Material: PBR `baseColorFactor`, metallic 0, roughness 0.85 (tampilan mainan lembut)
- 44 bagian bernama (node) sehingga mudah dipilih dan dianimasikan per bagian
- Ukuran file: sekitar 2-3 MB, tanpa tekstur eksternal (warna langsung di material)

## Rencana & struktur karakter

| Bagian | Nama node | Keterangan |
| --- | --- | --- |
| Kepala tikus | `Head`, `Muzzle`, `Nose`, `EyeL/R`, `GlintL/R` | bulu abu-abu, moncong krem, hidung pink |
| Telinga | `EarL/R`, `EarInnerL/R` | telinga bundar besar, bagian dalam pink |
| Kumis | `WhiskerL1-3`, `WhiskerR1-3` | 3 helai per sisi |
| Badan manusia | `Torso`, `Collar` | kemeja putih + kerah |
| Dasi | `TieKnot`, `TieBlade` | merah, simpul + badan dasi berlian |
| Lengan | `ArmL/R`, `HandL/R` | pose A ringan, tangan bulu abu-abu |
| Kaki | `Pants`, `LegL/R`, `ShoeL/R` | celana navy, sepatu coklat |
| Ekor | `Tail1-14` | pink, melengkung seperti huruf J |

## Struktur proyek

```
assets/mouse_character.glb          aset utama (GLB)
index.html                          viewer Babylon.js
scripts/build_character.py          generator model (trimesh)
scripts/octopus_helper.sh           alat bantu REST Octopus Deploy
deploy/octopus-setup.md             panduan deploy ke Octopus
docs/preview.png                    pratinjau karakter
.github/workflows/octopus-deploy.yml  pipeline CI/CD Octopus
```

## Menjalankan viewer secara lokal

```bash
python -m http.server 8000
# lalu buka http://localhost:8000
```

Catatan: model GLB dimuat lewat `fetch`, jadi viewer harus dibuka lewat HTTP (bukan langsung `file://`).

## Memakai di proyek Babylon.js Anda

```javascript
const result = await BABYLON.SceneLoader.ImportMeshAsync(
    "", "/assets/", "mouse_character.glb", scene
);
const root = result.meshes[0];
root.position.y = 0; // sesuaikan posisi/ukuran sesuai game Anda
```

Semua node bernama dapat diakses lewat `scene.getMeshByName("TieKnot")`, `scene.getMeshByName("Head")`, dst.

## Regenerasi model

```bash
pip install trimesh numpy matplotlib
python scripts/build_character.py
```

Palet warna dan ukuran setiap bagian bisa diubah di bagian atas `scripts/build_character.py`, lalu jalankan ulang untuk menghasilkan GLB baru.

## Deploy ke Octopus Deploy

Panduan lengkap ada di [deploy/octopus-setup.md](deploy/octopus-setup.md). Ringkas:

1. Isi secret repo GitHub: `OCTOPUS_SERVER_URL` dan `OCTOPUS_API_KEY`.
2. (Opsional) variable repo: `OCTOPUS_SPACE` (default `Default`) dan `OCTOPUS_ENVIRONMENT` (default `Production`).
3. Workflow `.github/workflows/octopus-deploy.yml` akan mengemas viewer menjadi paket ZIP, push ke feed Octopus, membuat release, dan men-deploy secara otomatis setiap push ke `main`.

## Lisensi

Aset dan kode bebas dipakai untuk proyek game Anda.

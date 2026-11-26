# Panduan Deploy ke Octopus Deploy

Dokumen ini menjelaskan cara men-deploy situs viewer (statis: `index.html` + `assets/`) ke server Octopus Deploy.

## 0. Prasyarat

1. **URL server Octopus**, contoh: `https://nama-instance.octopus.app` (Octopus Cloud) atau alamat server Octopus sendiri.
2. **API key** (diawali `API-`): buat di Octopus lewat menu **Profile (avatar) -> API Keys -> New API Key**.
3. **Environment**, contoh `Production` / `Staging`.
4. **Deployment target**: minimal satu mesin, misalnya Linux via SSH dengan role `web` (disiplin lain seperti Docker/IIS/Kubernetes juga bisa, sesuaikan langkah nomor 3).

## 1. Siapkan project di Octopus (sekali saja, lewat UI)

1. Masuk ke space kerja Anda (biasanya `Default`).
2. **Projects -> ADD PROJECT**, beri nama `tikus-berdasi-3d`.
3. Buka project -> **Process -> ADD STEP**:
   - Kategori **Package** -> pilih **Deploy a Package**.
   - Package ID: `tikus-berdasi-3d`.
   - Roles: `web`.
   - Destination: `/var/www/tikus-berdasi-3d` (atau folder web server Anda, misal root nginx).
4. Pastikan ada mesin dengan role `web` yang terhubung ke environment tujuan (**Infrastructure -> Machines**).

## 2. Jalankan lewat GitHub Actions (otomatis)

1. Buka repo GitHub -> **Settings -> Secrets and variables -> Actions**.
2. Tambahkan **secret**:
   - `OCTOPUS_SERVER_URL` : URL server Octopus, contoh `https://instance.octopus.app`
   - `OCTOPUS_API_KEY`    : API key (diawali `API-`)
3. (Opsional) tambahkan **variable**:
   - `OCTOPUS_SPACE`       : nama space, default `Default`
   - `OCTOPUS_ENVIRONMENT` : environment tujuan, default `Production`
4. Workflow `.github/workflows/octopus-deploy.yml` akan:
   - mengemas `index.html` + `assets/` menjadi `tikus-berdasi-3d.1.0.<nomor-run>.zip`,
   - push paket ke built-in feed,
   - membuat release `1.0.<nomor-run>`,
   - men-deploy ke environment tujuan.

Workflow berjalan otomatis pada setiap push ke `main`, dan bisa dijalankan manual lewat tab **Actions -> Deploy ke Octopus -> Run workflow**.

## 3. Jalankan manual dengan script bantu

Script `scripts/octopus_helper.sh` memakai REST API Octopus (butuh `curl` dan `python3`):

```bash
# Validasi API key (menampilkan data user)
bash scripts/octopus_helper.sh check https://instance.octopus.app API-xxxx

# Lihat daftar environment / project
bash scripts/octopus_helper.sh envs     https://instance.octopus.app API-xxxx
bash scripts/octopus_helper.sh projects https://instance.octopus.app API-xxxx

# Kemas lalu upload paket
zip -qr tikus-berdasi-3d.1.0.1.zip index.html assets
bash scripts/octopus_helper.sh push    https://instance.octopus.app API-xxxx tikus-berdasi-3d.1.0.1.zip Default

# Buat release dan deploy
bash scripts/octopus_helper.sh release https://instance.octopus.app API-xxxx tikus-berdasi-3d 1.0.1 Default
bash scripts/octopus_helper.sh deploy  https://instance.octopus.app API-xxxx tikus-berdasi-3d 1.0.1 Production Default
```

## 4. Alternatif: REST API langsung (curl)

```bash
KEY="API-xxxx"; URL="https://instance.octopus.app"

# Validasi key
curl -H "X-Octopus-Apikey: $KEY" "$URL/api/users/me"

# Upload paket ke built-in feed (space Spaces-1)
curl -H "X-Octopus-Apikey: $KEY" -F "file=@tikus-berdasi-3d.1.0.1.zip" \
     "$URL/api/Spaces-1/packages/raw?replace=true"

# Buat release (butuh PackageId "tikus-berdasi-3d" sudah dipakai di deployment process)
curl -X POST -H "X-Octopus-Apikey: $KEY" -H "Content-Type: application/json" \
     -d '{"Version":"1.0.1"}' \
     "$URL/api/Spaces-1/projects/tikus-berdasi-3d/releases"

# Deploy release ke environment
curl -X POST -H "X-Octopus-Apikey: $KEY" -H "Content-Type: application/json" \
     -d '{"ReleaseId":"Releases-1","EnvironmentId":"Environments-1","Comments":"deploy awal"}' \
     "$URL/api/Spaces-1/deployments"
```

## 5. Catatan

- Script bantu dan workflow di atas diuji saat server Octopus sudah tersedia; bila versi server Anda berbeda, sesuaikan endpoint sesuai dokumentasi Swagger di `<URL>/api`.
- Idioma space: semua endpoint berpola `/api/<SpaceId>/...`; ID space bisa dilihat dari `GET /api/spaces/all`.

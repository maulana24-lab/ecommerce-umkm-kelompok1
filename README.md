# E-Commerce UMKM Lokal (Kelompok 1 - Cloud Computing)

Implementasi arsitektur aplikasi *cloud-native* untuk sistem pemesanan **E-Commerce UMKM Lokal** yang menerapkan prinsip *12-Factor App*, *Least Privilege* (HashiCorp Vault), *asynchronous messaging* (RabbitMQ), *load balancing* (Nginx), *Infrastructure as Code* (Terraform), dan *Continuous Integration* (GitHub Actions).

## Anggota Kelompok & Pembagian Peran

| Peran | Anggota | Akun GitHub | Tanggung Jawab & File |
| :--- | :--- | :--- | :--- |
| **Peran A (App & Security Engineer)** | Maulana | `maulana24-lab` | `app.py`, `requirements.txt`, `Dockerfile`, `vault-policy.hcl` (Endpoint `POST /checkout`, integrasi HashiCorp Vault *read-only*, & JSON *structured logging* ke `stdout`) |
| **Peran B (Integration & Scaling Engineer)** | Gusnaldi | `gusnaldi10` | `worker.py`, `nginx.conf`, `docker-compose.yml` (Antrean RabbitMQ `antrean_invoice`, simulasi invoice PDF & email, Nginx *Round-Robin* Load Balancer, & *scaling* 3 replika) |
| **Peran C (IaC & CI/CD Engineer)** | Syafiq | `syafiqdhya` | `terraform-infra/main.tf`, `test_app.py`, `.github/workflows/ci.yml` (Representasi IaC Terraform, *unit test* `pytest`, & *pipeline* GitHub Actions CI) |

## Arsitektur Singkat

1. **Client** mengirim request ke **Nginx Load Balancer** (`http://localhost:8080`).
2. **Nginx** membagi beban secara *Round-Robin* ke **3 replika container Flask (`app`)**.
3. **Flask App** mengambil kredensial secara aman dari **HashiCorp Vault** menggunakan token terbatas (*read-only policy*).
4. Request `POST /checkout` dimasukkan ke antrean **RabbitMQ (`antrean_invoice`)**.
5. **Worker Python (`worker.py`)** memproses pesanan di latar belakang (simulasi pembuatan PDF invoice & pengiriman email konfirmasi).
6. Setiap perubahan ke branch `main` otomatis divalidasi oleh **GitHub Actions CI**.

## Cara Menjalankan di Lokal

1. **Clone repositori:**
   ```bash
   git clone [https://github.com/maulana24-lab/ecommerce-umkm-kelompok1.git](https://github.com/maulana24-lab/ecommerce-umkm-kelompok1.git)
   cd ecommerce-umkm-kelompok1

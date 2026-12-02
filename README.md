# NOVISA — Dynamic Portfolio Website (UTS Pemrograman Web)

Aplikasi website Portofolio / CV Dinamis berbasis **Python (Flask)** dan **SQLite** dengan tampilan editorial interaktif berbasis **HTML5, CSS3, dan GSAP**.

## Fitur Utama
1. **Halaman Portofolio Publik (`/`)**: Menampilkan profil, statistik pencapaian, *marquee skills*, perjalanan pengalaman kerja/organisasi (*horizontal scroll*), galeri proyek, layanan (*accordion*), dan kontak secara dinamis dari *database*.
2. **Autentikasi Pengelola (`/login`)**: Sistem *login* berbasis *session* untuk membatasi akses dasbor admin.
3. **Dasbor Pengelola & CRUD Lengkap (`/dashboard`)**: Mendukung operasi **Create, Read, Update, dan Delete** lengkap dengan validasi input di sisi *server* maupun *client* untuk data Profil & Statistik, *Skills*, Pengalaman, Proyek, dan Layanan.
4. **UI/UX Responsif**: Desain konsisten dan responsif untuk perangkat *desktop* maupun *mobile*.

## Teknologi yang Digunakan
- **Backend**: Python 3, Flask, SQLite3
- **Frontend**: HTML5, CSS3, Vanilla JavaScript, GSAP + ScrollTrigger

## Cara Instalasi & Menjalankan Secara Lokal

1. **Clone repositori**
   ```bash
   git clone [https://github.com/novisazaidasih-ui/portfolio-uts.git](https://github.com/novisazaidasih-ui/portfolio-uts.git)
   cd portfolio-uts
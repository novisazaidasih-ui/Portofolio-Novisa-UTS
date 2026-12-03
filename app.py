import os
import re
import shutil
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DB = os.path.join(BASE_DIR, "portfolio.db")

if os.environ.get("VERCEL"):
    DB_NAME = "/tmp/portfolio.db"
    if not os.path.exists(DB_NAME) and os.path.exists(SOURCE_DB):
        shutil.copyfile(SOURCE_DB, DB_NAME)
else:
    DB_NAME = SOURCE_DB

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "novisa-uts-pemweb-2026")

# Kredensial Login Admin (dapat diubah lewat Environment Variable saat deploy)
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # 1. Tabel Profil Utama
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            brand_name TEXT NOT NULL,
            hero_title TEXT NOT NULL,
            hero_subtitle TEXT NOT NULL,
            tag_left TEXT NOT NULL,
            hero_lead TEXT NOT NULL,
            tag_right TEXT NOT NULL,
            portrait_url TEXT,
            about_image_url TEXT,
            about_text TEXT NOT NULL,
            stat1_num INTEGER NOT NULL,
            stat1_label TEXT NOT NULL,
            stat2_num INTEGER NOT NULL,
            stat2_label TEXT NOT NULL,
            stat3_num INTEGER NOT NULL,
            stat3_label TEXT NOT NULL,
            email TEXT NOT NULL,
            instagram_url TEXT,
            linkedin_url TEXT,
            behance_url TEXT
        )
    """)

    # 2. Tabel Skills (Tampil pada Marquee)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)

    # 3. Tabel Pengalaman (Tampil pada Horizontal Scroll "WHERE I'VE BEEN.")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS experiences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            period TEXT NOT NULL,
            role TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """)

    # 4. Tabel Proyek (Tampil pada Section "LANDING PAGES")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            year TEXT NOT NULL,
            gradient TEXT NOT NULL,
            image_url TEXT,
            demo_url TEXT
        )
    """)

    # 5. Tabel Layanan (Tampil pada Accordion "THE SERVICES WE PROVIDE")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """)
    # 6. Tabel Riwayat Pendidikan (Tampil pada Horizontal Scroll "MY EDUCATION.")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS educations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            period TEXT NOT NULL,
            institution TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """)

    if not cursor.execute("SELECT id FROM educations LIMIT 1").fetchone():
        cursor.executemany(
            "INSERT INTO educations (period, institution, description) VALUES (?, ?, ?)",
            [
                ("2025 — Present", "Universitas Nahdlatul Ulama Yogyakarta", "Bachelor of Informatics — Focusing on full-stack web development, relational database systems, and UI/UX design."),
                ("2022 — 2025", "Senior High School", "Active in Youth Red Cross (PMR) organization and foundational computing activities."),
            ]
        )
    # Seed Data Awal sesuai isi asli index (2).html
    if not cursor.execute("SELECT id FROM profile WHERE id = 1").fetchone():
        cursor.execute("""
            INSERT INTO profile (
                id, brand_name, hero_title, hero_subtitle, tag_left, hero_lead, tag_right,
                portrait_url, about_image_url, about_text,
                stat1_num, stat1_label, stat2_num, stat2_label, stat3_num, stat3_label,
                email, instagram_url, linkedin_url, behance_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            1,
            "NOVISA",
            "EXPLORE MY",
            "PORTFOLIO",
            "Informatics · Yogyakarta",
            "I build clean, functional web applications and structured databases with thoughtful UI.",
            "Web Development\nDatabase Design\nVisual & UI",
            "image.png",
            "image.png",
            "Hi, I'm Novisa Zaida Laili Asih — an Informatics undergraduate student at University of Nahdlatul Ulama Yogyakarta and Secretary of HIMA Informatika. I enjoy building full-stack web applications with Python and Flask, designing relational databases, and crafting clean, responsive interfaces.",
            4, "Featured Projects",
            8, "Core Tech Tools",
            4, "Campus & Org Roles",
            "novisazaidasih@email.com",
            "https://www.instagram.com/_nvisa.zaida/",
            "https://www.linkedin.com/in/visaa-noviii-88a1a3315/",
            "https://github.com/novisazaidasih-ui"
        ))

        cursor.executemany(
            "INSERT INTO skills (name) VALUES (?)",
            [
                ("PYTHON & FLASK",),
                ("HTML & TAILWIND CSS",),
                ("MYSQL & RELATIONAL DB",),
                ("REST API",),
                ("GIT & GITHUB",),
                ("CANVA & UI DESIGN",),
            ]
        )

        cursor.executemany(
            "INSERT INTO experiences (period, role, description) VALUES (?, ?, ?)",
            [
                ("2026 — Present", "Secretary — HIMA Informatika", "Managing administrative workflows, formal correspondence, and event documentation for the Informatics Student Association at UNU Yogyakarta."),
                ("2026", "Medical Team — GENIUS GROW & UKESMA", "Coordinated first-aid readiness and health support for campus orientation programs and student health unit activities."),
                ("2026", "Co-Organizer — Campus UMKM Expo", "Facilitated student-mentored micro-enterprises across culinary, handicraft, and service sectors in a campus-wide exhibition."),
                ("2026", "Digital Affiliate Creator", "Produced multi-part fashion and beauty review content on Threads for Shopee and TikTok Linkshare."),
            ]
        )
    
        cursor.executemany(
            "INSERT INTO projects (title, category, year, gradient, image_url, demo_url) VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("StackMate", "Full-Stack Web App", "2026", "linear-gradient(160deg,#18181b,#4d7cff)", "proyek1.jpg", "https://github.com/novisazaidasih-ui"),
                ("KosManager (db_kos)", "Relational Database", "2026", "linear-gradient(160deg,#1e293b,#0ea5e9)", "proyek2.jpg", "https://github.com/novisazaidasih-ui"),
                ("Gen Z Fashion Store", "Frontend Prototype", "2026", "linear-gradient(160deg,#3b0764,#ec4899)", "proyek3.jpg", "https://github.com/novisazaidasih-ui"),
                ("Dynamic Portfolio CMS", "Python Flask & SQLite", "2026", "linear-gradient(160deg,#27272a,#8a7560)", "proyek4.jpg", "https://github.com/novisazaidasih-ui"),
            ]
        )

        cursor.executemany(
            "INSERT INTO services (title, description) VALUES (?, ?)",
            [
                ("Full-Stack Web Development", "Building dynamic, database-driven web applications using Python, Flask, MySQL, and SQLite."),
                ("Responsive Frontend UI", "Crafting clean, mobile-friendly interfaces with HTML5, Tailwind CSS, and interactive animations."),
                ("Relational Database Design", "Designing normalized ERD schemas, complex SQL queries, and CRUD systems using MySQL and Oracle Data Modeler."),
                ("Graphic & Visual Design", "Designing event flyers, presentation decks, and social media visuals using Canva."),
            ]
        )
    conn.commit()
    conn.close()


init_db()


# --- HELPER AUTH & VALIDASI ---
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Silakan login terlebih dahulu untuk mengakses dasbor pengelola.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))


def is_valid_link(link: str) -> bool:
    if not link or link == "#":
        return True
    return bool(re.match(r"^(https?://|/)[^\s]*$", link))


def is_valid_asset(path: str) -> bool:
    if not path:
        return True
    return bool(re.match(r"^(https?://|/|[\w\-./]+\.(png|jpg|jpeg|webp|svg|gif))$", path, re.IGNORECASE))


# --- HALAMAN PUBLIK ---
@app.route("/")
def index():
    conn = get_db()
    profile = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
    skills = conn.execute("SELECT * FROM skills ORDER BY id ASC").fetchall()
    experiences = conn.execute("SELECT * FROM experiences ORDER BY id ASC").fetchall()
    educations = conn.execute("SELECT * FROM educations ORDER BY id ASC").fetchall()  # <-- TAMBAH INI
    projects = conn.execute("SELECT * FROM projects ORDER BY id ASC").fetchall()
    services = conn.execute("SELECT * FROM services ORDER BY id ASC").fetchall()
    conn.close()

    return render_template(
        "index.html",
        profile=profile,
        skills=skills,
        experiences=experiences,
        educations=educations,  # <-- TAMBAH INI
        projects=projects,
        services=services
    )

    return render_template(
        "index.html",
        profile=profile,
        skills=skills,
        experiences=experiences,
        projects=projects,
        services=services
    )


# --- AUTH LOGIN / LOGOUT ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Username dan password wajib diisi.", "error")
        elif username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["logged_in"] = True
            flash("Login berhasil! Selamat datang di Dasbor Pengelola.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Username atau password salah.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Berhasil logout dari dasbor.", "success")
    return redirect(url_for("index"))


# --- DASBOR PENGELOLA (CRUD + VALIDASI) ---
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    profile = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
    skills = conn.execute("SELECT * FROM skills ORDER BY id ASC").fetchall()
    experiences = conn.execute("SELECT * FROM experiences ORDER BY id ASC").fetchall()
    educations = conn.execute("SELECT * FROM educations ORDER BY id ASC").fetchall()  # <-- TAMBAH INI
    projects = conn.execute("SELECT * FROM projects ORDER BY id ASC").fetchall()
    services = conn.execute("SELECT * FROM services ORDER BY id ASC").fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        profile=profile,
        skills=skills,
        experiences=experiences,
        educations=educations,  # <-- TAMBAH INI
        projects=projects,
        services=services
    )

    return render_template(
        "dashboard.html",
        profile=profile,
        skills=skills,
        experiences=experiences,
        projects=projects,
        services=services
    )


# 1. UPDATE PROFIL & STATISTIK
@app.route("/dashboard/profile", methods=["POST"])
@login_required
def update_profile():
    brand_name = request.form.get("brand_name", "").strip()
    hero_title = request.form.get("hero_title", "").strip()
    hero_subtitle = request.form.get("hero_subtitle", "").strip()
    tag_left = request.form.get("tag_left", "").strip()
    hero_lead = request.form.get("hero_lead", "").strip()
    tag_right = request.form.get("tag_right", "").strip()
    portrait_url = request.form.get("portrait_url", "").strip()
    about_image_url = request.form.get("about_image_url", "").strip()
    about_text = request.form.get("about_text", "").strip()
    stat1_label = request.form.get("stat1_label", "").strip()
    stat2_label = request.form.get("stat2_label", "").strip()
    stat3_label = request.form.get("stat3_label", "").strip()
    email = request.form.get("email", "").strip()
    instagram_url = request.form.get("instagram_url", "").strip()
    linkedin_url = request.form.get("linkedin_url", "").strip()
    behance_url = request.form.get("behance_url", "").strip()

    if not all([brand_name, hero_title, hero_subtitle, tag_left, hero_lead, tag_right, about_text, stat1_label, stat2_label, stat3_label, email]):
        flash("Semua kolom teks profil dan statistik wajib diisi.", "error")
        return redirect(url_for("dashboard"))

    try:
        stat1_num = int(request.form.get("stat1_num", 0))
        stat2_num = int(request.form.get("stat2_num", 0))
        stat3_num = int(request.form.get("stat3_num", 0))
        if stat1_num < 0 or stat2_num < 0 or stat3_num < 0:
            raise ValueError
    except ValueError:
        flash("Angka statistik harus berupa bilangan bulat positif.", "error")
        return redirect(url_for("dashboard"))

    if not is_valid_email(email):
        flash("Format email tidak valid.", "error")
        return redirect(url_for("dashboard"))

    if not all([is_valid_asset(portrait_url), is_valid_asset(about_image_url)]):
        flash("Path/URL gambar harus diawali http://, https://, atau nama file gambar valid.", "error")
        return redirect(url_for("dashboard"))

    if not all([is_valid_link(instagram_url), is_valid_link(linkedin_url), is_valid_link(behance_url)]):
        flash("URL media sosial harus diawali http:// atau https://.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    conn.execute("""
        UPDATE profile SET
            brand_name = ?, hero_title = ?, hero_subtitle = ?, tag_left = ?,
            hero_lead = ?, tag_right = ?, portrait_url = ?, about_image_url = ?,
            about_text = ?, stat1_num = ?, stat1_label = ?, stat2_num = ?,
            stat2_label = ?, stat3_num = ?, stat3_label = ?, email = ?,
            instagram_url = ?, linkedin_url = ?, behance_url = ?
        WHERE id = 1
    """, (
        brand_name, hero_title, hero_subtitle, tag_left, hero_lead, tag_right,
        portrait_url, about_image_url, about_text, stat1_num, stat1_label,
        stat2_num, stat2_label, stat3_num, stat3_label, email,
        instagram_url, linkedin_url, behance_url
    ))
    conn.commit()
    conn.close()

    flash("Data profil dan statistik berhasil diperbarui.", "success")
    return redirect(url_for("dashboard"))


# 2. CRUD SKILLS (MARQUEE)
@app.route("/dashboard/skills/add", methods=["POST"])
@login_required
def add_skill():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Nama skill tidak boleh kosong.", "error")
        return redirect(url_for("dashboard") + "#skills-sec")
    if len(name) > 40:
        flash("Nama skill maksimal 40 karakter.", "error")
        return redirect(url_for("dashboard") + "#skills-sec")

    conn = get_db()
    conn.execute("INSERT INTO skills (name) VALUES (?)", (name.upper(),))
    conn.commit()
    conn.close()
    flash(f"Skill '{name.upper()}' berhasil ditambahkan.", "success")
    return redirect(url_for("dashboard") + "#skills-sec")


@app.route("/dashboard/skills/edit/<int:id>", methods=["POST"])
@login_required
def edit_skill(id):
    name = request.form.get("name", "").strip()
    if not name:
        flash("Nama skill tidak boleh kosong.", "error")
        return redirect(url_for("dashboard") + "#skills-sec")

    conn = get_db()
    conn.execute("UPDATE skills SET name = ? WHERE id = ?", (name.upper(), id))
    conn.commit()
    conn.close()
    flash("Skill berhasil diperbarui.", "success")
    return redirect(url_for("dashboard") + "#skills-sec")


@app.route("/dashboard/skills/delete/<int:id>", methods=["POST"])
@login_required
def delete_skill(id):
    conn = get_db()
    conn.execute("DELETE FROM skills WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Skill berhasil dihapus.", "success")
    return redirect(url_for("dashboard") + "#skills-sec")


# 3. CRUD PENGALAMAN (EXPERIENCE)
@app.route("/dashboard/experiences/add", methods=["POST"])
@login_required
def add_experience():
    period = request.form.get("period", "").strip()
    role = request.form.get("role", "").strip()
    description = request.form.get("description", "").strip()

    if not all([period, role, description]):
        flash("Periode, peran/jabatan, dan deskripsi pengalaman wajib diisi.", "error")
        return redirect(url_for("dashboard") + "#exp-sec")

    conn = get_db()
    conn.execute(
        "INSERT INTO experiences (period, role, description) VALUES (?, ?, ?)",
        (period, role, description)
    )
    conn.commit()
    conn.close()
    flash("Pengalaman berhasil ditambahkan.", "success")
    return redirect(url_for("dashboard") + "#exp-sec")


@app.route("/dashboard/experiences/edit/<int:id>", methods=["POST"])
@login_required
def edit_experience(id):
    period = request.form.get("period", "").strip()
    role = request.form.get("role", "").strip()
    description = request.form.get("description", "").strip()

    if not all([period, role, description]):
        flash("Semua kolom pengalaman wajib diisi.", "error")
        return redirect(url_for("dashboard") + "#exp-sec")

    conn = get_db()
    conn.execute(
        "UPDATE experiences SET period = ?, role = ?, description = ? WHERE id = ?",
        (period, role, description, id)
    )
    conn.commit()
    conn.close()
    flash("Pengalaman berhasil diperbarui.", "success")
    return redirect(url_for("dashboard") + "#exp-sec")


@app.route("/dashboard/experiences/delete/<int:id>", methods=["POST"])
@login_required
def delete_experience(id):
    conn = get_db()
    conn.execute("DELETE FROM experiences WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Pengalaman berhasil dihapus.", "success")
    return redirect(url_for("dashboard") + "#exp-sec")


# 4. CRUD PROYEK (WORKS)
@app.route("/dashboard/projects/add", methods=["POST"])
@login_required
def add_project():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    year = request.form.get("year", "").strip()
    gradient = request.form.get("gradient", "linear-gradient(160deg,#2b2b2b,#8a7560)").strip()
    image_url = request.form.get("image_url", "").strip()
    demo_url = request.form.get("demo_url", "#").strip() or "#"

    if not all([title, category, year]):
        flash("Judul proyek, kategori, dan tahun wajib diisi.", "error")
        return redirect(url_for("dashboard") + "#works-sec")

    if not is_valid_asset(image_url):
        flash("Format path/URL gambar proyek tidak valid.", "error")
        return redirect(url_for("dashboard") + "#works-sec")

    if not is_valid_link(demo_url):
        flash("Link proyek harus diawali http://, https://, atau #.", "error")
        return redirect(url_for("dashboard") + "#works-sec")

    conn = get_db()
    conn.execute("""
        INSERT INTO projects (title, category, year, gradient, image_url, demo_url)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, category, year, gradient, image_url, demo_url))
    conn.commit()
    conn.close()
    flash(f"Proyek '{title}' berhasil ditambahkan.", "success")
    return redirect(url_for("dashboard") + "#works-sec")


@app.route("/dashboard/projects/edit/<int:id>", methods=["POST"])
@login_required
def edit_project(id):
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    year = request.form.get("year", "").strip()
    gradient = request.form.get("gradient", "linear-gradient(160deg,#2b2b2b,#8a7560)").strip()
    image_url = request.form.get("image_url", "").strip()
    demo_url = request.form.get("demo_url", "#").strip() or "#"

    if not all([title, category, year]):
        flash("Judul proyek, kategori, dan tahun wajib diisi.", "error")
        return redirect(url_for("dashboard") + "#works-sec")

    if not is_valid_asset(image_url) or not is_valid_link(demo_url):
        flash("Format gambar atau link proyek tidak valid.", "error")
        return redirect(url_for("dashboard") + "#works-sec")

    conn = get_db()
    conn.execute("""
        UPDATE projects
        SET title = ?, category = ?, year = ?, gradient = ?, image_url = ?, demo_url = ?
        WHERE id = ?
    """, (title, category, year, gradient, image_url, demo_url, id))
    conn.commit()
    conn.close()
    flash("Proyek berhasil diperbarui.", "success")
    return redirect(url_for("dashboard") + "#works-sec")


@app.route("/dashboard/projects/delete/<int:id>", methods=["POST"])
@login_required
def delete_project(id):
    conn = get_db()
    conn.execute("DELETE FROM projects WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Proyek berhasil dihapus.", "success")
    return redirect(url_for("dashboard") + "#works-sec")


# 5. CRUD LAYANAN (SERVICES)
@app.route("/dashboard/services/add", methods=["POST"])
@login_required
def add_service():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    if not all([title, description]):
        flash("Judul layanan dan deskripsi wajib diisi.", "error")
        return redirect(url_for("dashboard") + "#srv-sec")

    conn = get_db()
    conn.execute("INSERT INTO services (title, description) VALUES (?, ?)", (title, description))
    conn.commit()
    conn.close()
    flash(f"Layanan '{title}' berhasil ditambahkan.", "success")
    return redirect(url_for("dashboard") + "#srv-sec")


@app.route("/dashboard/services/edit/<int:id>", methods=["POST"])
@login_required
def edit_service(id):
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    if not all([title, description]):
        flash("Judul layanan dan deskripsi wajib diisi.", "error")
        return redirect(url_for("dashboard") + "#srv-sec")

    conn = get_db()
    conn.execute("UPDATE services SET title = ?, description = ? WHERE id = ?", (title, description, id))
    conn.commit()
    conn.close()
    flash("Layanan berhasil diperbarui.", "success")
    return redirect(url_for("dashboard") + "#srv-sec")


@app.route("/dashboard/services/delete/<int:id>", methods=["POST"])
@login_required
def delete_service(id):
    conn = get_db()
    conn.execute("DELETE FROM services WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Layanan berhasil dihapus.", "success")
    return redirect(url_for("dashboard") + "#srv-sec")

# 6. CRUD RIWAYAT PENDIDIKAN (EDUCATION)
@app.route("/dashboard/educations/add", methods=["POST"])
@login_required
def add_education():
    period = request.form.get("period", "").strip()
    institution = request.form.get("institution", "").strip()
    description = request.form.get("description", "").strip()

    if not all([period, institution, description]):
        flash("Periode, nama institusi/sekolah, dan deskripsi wajib diisi.", "error")
        return redirect(url_for("dashboard") + "#edu-sec")

    conn = get_db()
    conn.execute(
        "INSERT INTO educations (period, institution, description) VALUES (?, ?, ?)",
        (period, institution, description)
    )
    conn.commit()
    conn.close()
    flash("Riwayat pendidikan berhasil ditambahkan.", "success")
    return redirect(url_for("dashboard") + "#edu-sec")


@app.route("/dashboard/educations/edit/<int:id>", methods=["POST"])
@login_required
def edit_education(id):
    period = request.form.get("period", "").strip()
    institution = request.form.get("institution", "").strip()
    description = request.form.get("description", "").strip()

    if not all([period, institution, description]):
        flash("Semua kolom riwayat pendidikan wajib diisi.", "error")
        return redirect(url_for("dashboard") + "#edu-sec")

    conn = get_db()
    conn.execute(
        "UPDATE educations SET period = ?, institution = ?, description = ? WHERE id = ?",
        (period, institution, description, id)
    )
    conn.commit()
    conn.close()
    flash("Riwayat pendidikan berhasil diperbarui.", "success")
    return redirect(url_for("dashboard") + "#edu-sec")


@app.route("/dashboard/educations/delete/<int:id>", methods=["POST"])
@login_required
def delete_education(id):
    conn = get_db()
    conn.execute("DELETE FROM educations WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Riwayat pendidikan berhasil dihapus.", "success")
    return redirect(url_for("dashboard") + "#edu-sec")

if __name__ == "__main__":
    app.run(debug=True)
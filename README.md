# Proyek Akhir: Menyelesaikan Permasalahan Institusi Pendidikan

## Business Understanding

Jaya Jaya Institut menghadapi jumlah mahasiswa yang tidak menyelesaikan pendidikan. Dropout yang tinggi berpotensi memengaruhi reputasi, kepercayaan calon mahasiswa, pendapatan, efisiensi layanan akademik, dan evaluasi mutu institusi. Pemantauan indikator akademik dan administratif dapat membantu pembimbing menawarkan dukungan lebih dini. Dashboard merangkum pola historis; prototype ML membantu menyusun prioritas tindak lanjut yang tetap ditinjau manusia.

### Permasalahan Bisnis

1. Bagaimana komposisi status mahasiswa dan faktor yang berkaitan dengan dropout?
2. Indikator akademik dan administratif mana yang perlu dipantau untuk menawarkan dukungan?
3. Dapatkah model membantu mengurutkan mahasiswa yang perlu ditinjau tanpa menjadikan skor sebagai keputusan otomatis?

### Cakupan Proyek

- Audit kualitas, pemahaman, dan eksplorasi data.
- Dashboard interaktif Metabase dengan filter kategori.
- Model klasifikasi biner Dropout (1) vs Graduate (0); Enrolled dipisahkan untuk scoring demonstrasi.
- Prototype form Streamlit menggunakan delapan fitur terpilih yang sama dengan model.
- Kesimpulan, action items, dan keterbatasan.

### Persiapan

Sumber data: [Dicoding Academy — students_performance](https://github.com/dicodingacademy/dicoding_dataset/tree/main/students_performance), dataset historis berisi 4.424 baris dan 36 fitur, pemisah titik koma. Asal data: institusi di Portugal, UCI dataset 697; bukan data operasional Jaya Jaya Institut. Status sumber: 1.421 Dropout (32,1%), 794 Enrolled (17,9%), 2.209 Graduate (49,9%). Notebook menginspeksi tipe, statistik, missing, duplikat, serta distribusi target. Fitur kode seperti program, jalur penerimaan, dan kategori latar belakang diperlakukan sebagai kategori.

#### Menyiapkan environment

Proyek dijalankan dengan Python 3.14.4. Dari direktori proyek:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

Notebook disusun mengikuti template: Persiapan, Menyiapkan library, Menyiapkan data, Data Understanding, Data Preparation / Preprocessing, Modeling, Evaluation. Di dalamnya terdapat EDA serta narasi angka, interpretasi, dan implikasi.

## Business Dashboard

Dashboard interaktif Metabase *Jaya Jaya Institut - Monitoring Mahasiswa* memuat KPI jumlah mahasiswa, dropout, enrolled dan graduate; grafik komposisi status, capaian unit semester 2, biaya, usia, serta beasiswa. Filter global program studi, gender, pembayaran, dan beasiswa menggunakan label mudah dibaca. Screenshot: `dreams_dicoding-dashboard.png`.

Database Metabase yang diekspor ada pada `metabase.db.mv.db`; direktori `metabase-data/` dan `postgres-data/` ikut disertakan karena digunakan sebagai volume pada Compose. Untuk menjalankan stack lokal, Docker Desktop harus aktif:

```bash
docker compose up -d
```

Buka `http://localhost:3000/dashboard/1` setelah layanan siap. Kredensial instance yang disertakan: `root@mail.com` / `root123`. Jangan hapus direktori volume bila ingin mempertahankan isi instance. Untuk mengekspor ulang database Metabase: `docker cp metabase:/metabase-data/metabase.db/metabase.db.mv.db ./metabase.db.mv.db`.

## Menjalankan Sistem Machine Learning

Prototype Streamlit berfokus pada **prediksi individual melalui form**, bukan dashboard. Form memuat delapan fitur `MODEL_FEATURES` yang sama dengan pipeline: program studi, jalur penerimaan, gender, usia masuk, status tunggakan, pembayaran biaya, beasiswa, dan unit kurikulum semester 2 yang lulus. Pilihan kategori menampilkan label; app memeriksa daftar/urutan fitur melalui `feature_names_in_`. Pipeline menyertakan preprocessing, sehingga input satu baris dikirim dengan kolom dan urutan yang sesuai.

Jalankan lokal:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Isi form dan tekan **Prediksi risiko dropout** untuk melihat probabilitas. Artefak tersimpan di `model/dropout_pipeline.joblib`. Latih ulang dari root proyek dengan `python student_model.py`.

Evaluasi split stratified 80:20 dari 3.630 record berstatus final (2.904 train, 726 test; random state 42), threshold 0,35: accuracy 0,855; macro-F1 0,853; precision Dropout 0,749; recall Dropout 0,947; F1 Dropout 0,837; ROC-AUC 0,957. Enrolled tidak dilabeli sebagai Dropout/Graduate saat training. Model menggunakan fitur hingga semester 2 dan bukan prediksi saat pendaftaran.

Prototype Cloud yang saat ini ditautkan: [https://monitoring-dashboard-dicoding.streamlit.app/](https://monitoring-dashboard-dicoding.streamlit.app/). Kode form terbaru ada pada `app.py` dan `streamlit_cloud_bundle/`; deployment publik harus diperbarui dari bundle tersebut agar tautan menjalankan form individual terbaru.

## Conclusion

Data sumber menunjukkan dropout 32,1%, tetapi angka itu tidak mewakili baseline Jaya Jaya Institut. Dropout berkaitan dengan tidak adanya unit lulus semester 2, tunggakan, dan kelompok tanpa beasiswa. Model ringkas delapan fitur memperoleh recall 0,947 dan precision 0,749 pada split uji threshold 0,35. Artinya banyak kasus Dropout terdeteksi dalam evaluasi, tetapi prediksi positif juga perlu diverifikasi. Dataset eksternal, fitur semester 2, dan evaluasi non-prospektif membatasi penggunaan. Validasi dengan data lokal dan tindak lanjut manusia diperlukan.

### Rekomendasi Action Items

1. **Capaian semester 2:** 83,6% mahasiswa dengan 0 unit lulus (n=870) berstatus Dropout, dibanding 9,9% pada kelompok 5+ unit. Dosen wali dan koordinator akademik menghubungi mahasiswa tanpa unit lulus paling lambat awal semester berikutnya, memeriksa hambatan studi, lalu menyepakati rencana belajar. **Indikator:** proporsi mahasiswa yang berhasil menyelesaikan minimal satu unit, kehadiran check-in, dan retensi cohort berikutnya.
2. **Tunggakan biaya:** dropout historis 86,6% pada mahasiswa menunggak (n=528), dibanding 24,7% pada yang tepat waktu. Bagian keuangan bersama kemahasiswaan melakukan outreach privat, menjelaskan opsi cicilan/bantuan, dan merujuk mahasiswa yang setuju. **Indikator:** proporsi kasus yang memperoleh konsultasi, penyelesaian rencana pembayaran, serta retensi semester berikutnya; jangan menahan layanan akademik.
3. **Prioritas dukungan finansial:** kombinasi menunggak dan bukan penerima beasiswa menunjukkan dropout 89,0% (n=482); penerima beasiswa memiliki dropout 12,2% dibanding 38,7% pada bukan penerima. Kemahasiswaan/keuangan menawarkan asesmen kebutuhan beasiswa kepada mahasiswa pada kelompok pertama. **Indikator:** jumlah asesmen selesai, bantuan yang tersalurkan, dan perubahan retensi cohort sasaran.
4. **Dukungan per program:** dropout historis 55,3% pada Equinculture, 54,1% pada Informatics Engineering, dan 50,7% pada Management (evening attendance). Dekan/prodi meninjau mata kuliah dengan kegagalan tinggi dan menambah konsultasi/tutoring untuk cohort aktif; interpretasikan angka bersama ukuran sampel (Biofuel 66,7% hanya n=12). **Indikator:** partisipasi tutoring, capaian unit semester, serta retensi per prodi.
5. **Antrean model Enrolled:** pada threshold 0,35, model memberi skor di atas threshold kepada 526 dari 794 mahasiswa Enrolled pada data historis. Pembimbing meninjau antrean secara berkala, memvalidasi konteks sebelum outreach, dan mencatat tindak lanjut. **Indikator:** waktu dari sinyal ke kontak, proporsi mahasiswa terhubung ke dukungan, dan status akademik semester berikutnya; skor bukan label outcome aktual.

Semua angka di atas berasal dari data historis institusi lain dan bukan estimasi dampak intervensi di Jaya Jaya Institut. Mulai dengan pilot lokal, ukur baseline dan hasil cohort, serta perlakukan asosiasi sebagai sinyal untuk menawarkan bantuan, bukan hubungan sebab-akibat.

## Berkas Submission

- `notebook.ipynb`: notebook sesuai struktur template dan sudah dijalankan.
- `app.py`, `student_model.py`, `model/dropout_pipeline.joblib`: prototype form dan model.
- `requirements.txt`, `student_data.csv`: dependensi dan data.
- `docker-compose.yml`, SQL, `metabase-data/`, `postgres-data/`, `metabase.db.mv.db`: dashboard dan volume Metabase/PostgreSQL.
- `dreams_dicoding-dashboard.png`: tangkapan layar dashboard.
- `dreams_dicoding-video.mp4`: video presentasi.
- `streamlit_cloud_bundle/`: bundle aplikasi minimum untuk deployment.


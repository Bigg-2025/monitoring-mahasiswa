import joblib
import pandas as pd
import streamlit as st
from student_model import MODEL_FEATURES, MODEL_PATH

st.set_page_config(page_title="Prediksi Risiko Dropout | Jaya Jaya Institut", page_icon="🎓", layout="centered")
st.title("🎓 Skrining Dukungan Mahasiswa")
st.write("Masukkan data seorang mahasiswa untuk melihat estimasi risiko dropout. Hasil ini membantu pembimbing menawarkan dukungan dan bukan keputusan otomatis.")

APPLICATION_LABELS={1:"Fase pertama - kuota umum",2:"Ordinansi 612/93",5:"Fase pertama - kuota khusus Azores",7:"Pemegang pendidikan tinggi lain",10:"Ordinansi 854-B/99",15:"Mahasiswa internasional (sarjana)",16:"Fase pertama - kuota khusus Madeira",17:"Fase kedua - kuota umum",18:"Fase ketiga - kuota umum",26:"Ordinansi 533-A/99 - skema b2",27:"Ordinansi 533-A/99 - skema b3",39:"Pendaftar berusia di atas 23 tahun",42:"Transfer",43:"Perubahan program studi",44:"Pemegang diploma spesialisasi teknologi",51:"Perubahan institusi/program",53:"Pemegang diploma siklus pendek",57:"Perubahan institusi/program (internasional)"}
COURSES={33:"Biofuel Production Technologies",171:"Animation and Multimedia Design",8014:"Social Service (evening attendance)",9003:"Agronomy",9070:"Communication Design",9085:"Veterinary Nursing",9119:"Informatics Engineering",9130:"Equinculture",9147:"Management",9238:"Social Service",9254:"Tourism",9500:"Nursing",9556:"Oral Hygiene",9670:"Advertising and Marketing Management",9773:"Journalism and Communication",9853:"Basic Education",9991:"Management (evening attendance)"}

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)

bundle=load_model()
model=bundle["pipeline"]
expected=list(getattr(model,"feature_names_in_",[]))
if expected != MODEL_FEATURES or bundle.get("features") != MODEL_FEATURES:
    st.error("Konfigurasi fitur pada form tidak sama dengan fitur model. Periksa MODEL_FEATURES dan latih ulang model.")
    st.stop()

with st.form("student_risk_form"):
    st.subheader("Data mahasiswa")
    c1,c2=st.columns(2)
    with c1:
        course_label=st.selectbox("Program studi",[COURSES[k] for k in sorted(COURSES)])
        application_values=sorted(bundle["category_values"]["Application_mode"])
        application=st.selectbox("Jalur penerimaan",application_values,format_func=lambda x:APPLICATION_LABELS.get(int(x),"Jalur lainnya"))
        gender_label=st.selectbox("Gender",["Perempuan","Laki-laki"])
        age=st.number_input("Usia saat masuk",min_value=17,max_value=80,value=20,step=1)
    with c2:
        debtor_label=st.selectbox("Status tunggakan",["Tidak menunggak","Menunggak"])
        tuition_label=st.selectbox("Pembayaran biaya kuliah",["Tepat waktu","Belum lunas"])
        scholarship_label=st.selectbox("Beasiswa",["Penerima","Bukan penerima"])
        approved=st.number_input("Unit kurikulum lulus pada semester 2",min_value=0,max_value=30,value=5,step=1)
    submitted=st.form_submit_button("Prediksi risiko dropout",type="primary",use_container_width=True)

if submitted:
    course_code=next(k for k,v in COURSES.items() if v==course_label)
    values={
        "Course":course_code,
        "Application_mode":application,
        "Gender":0 if gender_label=="Perempuan" else 1,
        "Age_at_enrollment":age,
        "Debtor":1 if debtor_label=="Menunggak" else 0,
        "Tuition_fees_up_to_date":1 if tuition_label=="Tepat waktu" else 0,
        "Scholarship_holder":1 if scholarship_label=="Penerima" else 0,
        "Curricular_units_2nd_sem_approved":approved,
    }
    input_df=pd.DataFrame([{name:values[name] for name in MODEL_FEATURES}],columns=MODEL_FEATURES)
    probability=float(model.predict_proba(input_df)[0,bundle["dropout_index"]])
    threshold=float(bundle["threshold"])
    st.divider()
    st.subheader("Hasil skrining")
    st.metric("Estimasi probabilitas dropout",f"{probability:.1%}")
    if probability>=threshold:
        st.warning("Prioritas ditinjau pembimbing. Lakukan percakapan untuk memahami kebutuhan mahasiswa.")
    else:
        st.success("Di bawah ambang prioritas saat ini. Tetap pantau kemajuan akademik secara berkala.")
    st.caption(f"Ambang prioritas model: {threshold:.0%}. Model dilatih untuk membedakan Dropout dan Graduate; evaluasi dan tindak lanjut manusia tetap diperlukan.")

with st.expander("Tentang model dan batas penggunaan"):
    st.write("Model Logistic Regression menggunakan 8 fitur terpilih, dengan pipeline preprocessing yang sama seperti saat pelatihan. Model tidak ditujukan untuk prediksi saat pendaftaran: beberapa fiturnya tersedia setelah semester 2. Dataset berasal dari institusi lain dan hasilnya harus divalidasi sebelum digunakan pada mahasiswa Jaya Jaya Institut.")

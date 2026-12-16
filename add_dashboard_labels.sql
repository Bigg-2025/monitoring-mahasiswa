ALTER TABLE students
  ADD COLUMN IF NOT EXISTS "Program_Studi" text,
  ADD COLUMN IF NOT EXISTS "Gender_Label" text,
  ADD COLUMN IF NOT EXISTS "Pembayaran_Label" text,
  ADD COLUMN IF NOT EXISTS "Beasiswa_Label" text;

UPDATE students SET
  "Program_Studi" = CASE "Course"
    WHEN 33 THEN 'Biofuel Production Technologies'
    WHEN 171 THEN 'Animation and Multimedia Design'
    WHEN 8014 THEN 'Social Service (evening attendance)'
    WHEN 9003 THEN 'Agronomy'
    WHEN 9070 THEN 'Communication Design'
    WHEN 9085 THEN 'Veterinary Nursing'
    WHEN 9119 THEN 'Informatics Engineering'
    WHEN 9130 THEN 'Equinculture'
    WHEN 9147 THEN 'Management'
    WHEN 9238 THEN 'Social Service'
    WHEN 9254 THEN 'Tourism'
    WHEN 9500 THEN 'Nursing'
    WHEN 9556 THEN 'Oral Hygiene'
    WHEN 9670 THEN 'Advertising and Marketing Management'
    WHEN 9773 THEN 'Journalism and Communication'
    WHEN 9853 THEN 'Basic Education'
    WHEN 9991 THEN 'Management (evening attendance)'
    ELSE 'Other program'
  END,
  "Gender_Label" = CASE "Gender"
    WHEN 1 THEN 'Laki-laki'
    WHEN 0 THEN 'Perempuan'
    ELSE 'Tidak diketahui'
  END,
  "Pembayaran_Label" = CASE "Tuition_fees_up_to_date"
    WHEN 1 THEN 'Tepat waktu'
    WHEN 0 THEN 'Menunggak'
    ELSE 'Tidak diketahui'
  END,
  "Beasiswa_Label" = CASE "Scholarship_holder"
    WHEN 1 THEN 'Penerima beasiswa'
    WHEN 0 THEN 'Bukan penerima beasiswa'
    ELSE 'Tidak diketahui'
  END;

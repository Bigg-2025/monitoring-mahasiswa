CREATE TABLE students (
  "Marital_status" integer, "Application_mode" integer, "Application_order" integer,
  "Course" integer, "Daytime_evening_attendance" integer, "Previous_qualification" integer,
  "Previous_qualification_grade" numeric, "Nacionality" integer,
  "Mothers_qualification" integer, "Fathers_qualification" integer,
  "Mothers_occupation" integer, "Fathers_occupation" integer,
  "Admission_grade" numeric, "Displaced" integer, "Educational_special_needs" integer,
  "Debtor" integer, "Tuition_fees_up_to_date" integer, "Gender" integer,
  "Scholarship_holder" integer, "Age_at_enrollment" integer, "International" integer,
  "Curricular_units_1st_sem_credited" integer, "Curricular_units_1st_sem_enrolled" integer,
  "Curricular_units_1st_sem_evaluations" integer, "Curricular_units_1st_sem_approved" integer,
  "Curricular_units_1st_sem_grade" numeric, "Curricular_units_1st_sem_without_evaluations" integer,
  "Curricular_units_2nd_sem_credited" integer, "Curricular_units_2nd_sem_enrolled" integer,
  "Curricular_units_2nd_sem_evaluations" integer, "Curricular_units_2nd_sem_approved" integer,
  "Curricular_units_2nd_sem_grade" numeric, "Curricular_units_2nd_sem_without_evaluations" integer,
  "Unemployment_rate" numeric, "Inflation_rate" numeric, "GDP" numeric, "Status" text
);
COPY students FROM '/data/student_data.csv' WITH (FORMAT csv, DELIMITER ';', HEADER true);

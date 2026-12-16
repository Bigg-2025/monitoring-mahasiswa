import json
import time
from pathlib import Path
import requests

BASE = "http://localhost:3000"
EMAIL = "root@mail.com"
PASSWORD = "root123"


def request(method, path, session=None, **kwargs):
    headers = kwargs.pop("headers", {})
    if session:
        headers["X-Metabase-Session"] = session
    response = requests.request(method, BASE + path, headers=headers, timeout=30, **kwargs)
    if not response.ok:
        raise RuntimeError(f"{method} {path}: {response.status_code} {response.text}")
    return response.json() if response.content else None


def main():
    print("Menunggu Metabase siap…")
    for _ in range(120):
        try:
            if request("GET", "/api/health").get("status") == "ok":
                break
        except Exception:
            time.sleep(5)
    else:
        raise RuntimeError("Metabase belum siap di http://localhost:3000")

    props = request("GET", "/api/session/properties")
    if props.get("has-user-setup"):
        session = request("POST", "/api/session", json={"username": EMAIL, "password": PASSWORD})["id"]
    else:
        session = request("POST", "/api/setup", json={
            "token": props["setup-token"],
            "user": {"first_name": "Admin", "last_name": "Jaya Jaya", "email": EMAIL, "password": PASSWORD},
            "prefs": {"site_name": "Jaya Jaya Institut — Student Success", "site_locale": "id"},
        })["id"]

    dbs = request("GET", "/api/database", session=session)
    existing = next((d for d in dbs.get("data", []) if d.get("name") == "Jaya Jaya Institut - Students"), None)
    if existing:
        db_id = existing["id"]
    else:
        db = request("POST", "/api/database", session=session, json={
            "name": "Jaya Jaya Institut - Students", "engine": "postgres",
            "details": {"host": "db", "port": 5432, "dbname": "student_success", "user": "root", "password": "root123"},
        })
        db_id = db["id"]

    queries = [
      ("Total mahasiswa", "SELECT COUNT(*) AS total_mahasiswa FROM students", "scalar", 6, 3),
      ("Dropout historis (%)", "SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE \"Status\" = 'Dropout') / COUNT(*), 1) AS dropout_pct FROM students", "scalar", 6, 3),
      ("Masih terdaftar", "SELECT COUNT(*) AS masih_terdaftar FROM students WHERE \"Status\"='Enrolled'", "scalar", 6, 3),
      ("Lulus", "SELECT COUNT(*) AS lulus FROM students WHERE \"Status\"='Graduate'", "scalar", 6, 3),
      ("Komposisi status mahasiswa", "SELECT \"Status\", COUNT(*) AS jumlah FROM students GROUP BY 1 ORDER BY jumlah DESC", "pie", 12, 7),
      ("Dropout menurut unit lulus semester 2", "SELECT CASE WHEN \"Curricular_units_2nd_sem_approved\"=0 THEN '0 unit' WHEN \"Curricular_units_2nd_sem_approved\" BETWEEN 1 AND 2 THEN '1-2 unit' WHEN \"Curricular_units_2nd_sem_approved\" BETWEEN 3 AND 4 THEN '3-4 unit' ELSE '5+ unit' END AS kelompok_unit, ROUND(100.0*COUNT(*) FILTER (WHERE \"Status\"='Dropout')/COUNT(*),1) AS dropout_pct, COUNT(*) AS jumlah FROM students GROUP BY 1 ORDER BY MIN(\"Curricular_units_2nd_sem_approved\")", "bar", 12, 7),
      ("Dropout menurut status pembayaran", "SELECT CASE WHEN \"Tuition_fees_up_to_date\"=1 THEN 'Biaya tepat waktu' ELSE 'Tunggakan biaya' END AS status_pembayaran, ROUND(100.0*COUNT(*) FILTER (WHERE \"Status\"='Dropout')/COUNT(*),1) AS dropout_pct, COUNT(*) AS jumlah FROM students GROUP BY 1 ORDER BY MIN(\"Tuition_fees_up_to_date\")", "bar", 12, 7),
      ("Dropout menurut kelompok usia masuk", "SELECT CASE WHEN \"Age_at_enrollment\"<=20 THEN '≤20 tahun' WHEN \"Age_at_enrollment\"<=25 THEN '21-25 tahun' WHEN \"Age_at_enrollment\"<=30 THEN '26-30 tahun' ELSE '31+ tahun' END AS kelompok_usia, ROUND(100.0*COUNT(*) FILTER (WHERE \"Status\"='Dropout')/COUNT(*),1) AS dropout_pct, COUNT(*) AS jumlah FROM students GROUP BY 1 ORDER BY MIN(\"Age_at_enrollment\")", "bar", 12, 7),
      ("Dropout menurut status beasiswa", "SELECT CASE WHEN \"Scholarship_holder\"=1 THEN 'Penerima beasiswa' ELSE 'Bukan penerima beasiswa' END AS status_beasiswa, ROUND(100.0*COUNT(*) FILTER (WHERE \"Status\"='Dropout')/COUNT(*),1) AS dropout_pct, COUNT(*) AS jumlah FROM students GROUP BY 1 ORDER BY MIN(\"Scholarship_holder\")", "bar", 12, 7),
    ]
    cards=[]
    for index,(name,sql,display,size_x,size_y) in enumerate(queries,1):
        saved=request("POST","/api/card",session=session,json={
            "name":name,"description":"Analisis deskriptif dari dataset mahasiswa historis; bukan sebab-akibat.","type":"question","display":display,"visualization_settings":{},
            "dataset_query":{"database":db_id,"type":"native","native":{"query":sql}},
        })
        positions=[(0,0,6,3),(0,6,6,3),(0,12,6,3),(0,18,6,3),(4,0,12,7),(4,12,12,7),(11,0,12,7),(11,12,12,7),(18,0,12,7)]
        row,col,size_x,size_y=positions[index-1]
        cards.append({"id":-index,"card_id":saved["id"],"row":row,"col":col,"size_x":size_x,"size_y":size_y})
        # Confirm the saved SQL card can execute and return rows before adding it to the dashboard.
        result=request("POST","/api/dataset",session=session,json={"database":db_id,"type":"native","native":{"query":sql}})
        if not result.get("data",{}).get("rows"):
            raise RuntimeError(f"Query dashboard tidak mengembalikan baris: {name}")
    dashboards=request("GET","/api/dashboard",session=session)
    existing_dash=next((d for d in dashboards if d.get("name")=="Jaya Jaya Institut - Monitoring Mahasiswa"),None)
    if existing_dash:
        dashboard_id=existing_dash["id"]
        current=request("GET",f"/api/dashboard/{dashboard_id}",session=session)
        cards=[{**c,"id":c.get("id",-i)} for i,c in enumerate(cards,1)]
        # Rebuild cleanly by retaining dashboard fields and replacing its full dashcard set.
        body={k:v for k,v in current.items() if k not in ("dashcards", "ordered_cards", "cards")}
        body["dashcards"]=cards
        dashboard=request("PUT",f"/api/dashboard/{dashboard_id}",session=session,json=body)
    else:
        dashboard=request("POST","/api/dashboard",session=session,json={
          "name":"Jaya Jaya Institut - Monitoring Mahasiswa",
          "description":"KPI dan faktor akademik/administratif yang berasosiasi dengan status akhir mahasiswa. Data historis UCI, bukan baseline kampus saat ini.",
          "parameters":[],"width":"full"
        })
        dashboard_id=dashboard["id"]
        dashboard=request("PUT",f"/api/dashboard/{dashboard_id}",session=session,json={"dashcards":cards})

    print(json.dumps({"database_id":db_id,"dashboard_id":dashboard_id,"dashboard_url":f"{BASE}/dashboard/{dashboard_id}","cards":len(cards),"email":EMAIL},indent=2))

if __name__=="__main__":
    main()

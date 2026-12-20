import os, time
import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)

def get_conn():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )

def init_db():
    for _ in range(30):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS items (id SERIAL PRIMARY KEY, name TEXT);")
            cur.execute("SELECT COUNT(*) FROM items;")
            if cur.fetchone()[0] == 0:
                cur.execute("INSERT INTO items (name) VALUES ('alpha'), ('beta'), ('gamma');")
            conn.commit()
            conn.close()
            return
        except Exception as e:
            print("DB not ready:", e)
            time.sleep(2)
    raise RuntimeError("DB never became ready")

@app.route("/health")
def health():
    return jsonify(status="ok")

@app.route("/api/data")
def data():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM items;")
    n = cur.fetchone()[0]
    conn.close()
    return jsonify(rows=n)

@app.route("/api/items/count")
def items_count():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM items;")
    n = cur.fetchone()[0]
    conn.close()
    return jsonify(count=n)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("APP_PORT", "3000")))

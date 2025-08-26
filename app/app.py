import os, time
from flask import Flask, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor

DB_HOSTS = os.environ.get('DB_HOSTS', 'pg-0,pg-1').split(',')
DB_PORT = int(os.environ.get('DB_PORT', 5432))
DB_NAME = os.environ.get('DB_NAME', 'appdb')
DB_USER = os.environ.get('DB_USER', 'app')
DB_PASS = os.environ.get('DB_PASS', 'app_pass')

app = Flask(__name__)

def find_primary():
    """Try each host and return the first that is NOT in recovery (i.e. primary).
       This is a simple client-side primary discovery useful for labs & demos."""
    for host in DB_HOSTS:
        try:
            conn = psycopg2.connect(host=host, port=DB_PORT, dbname=DB_NAME,
                                    user=DB_USER, password=DB_PASS, connect_timeout=3)
            cur = conn.cursor()
            cur.execute("SELECT pg_is_in_recovery();")
            in_recovery = cur.fetchone()[0]
            cur.close()
            conn.close()
            if not in_recovery:
                return host
        except Exception:
            continue
    return None

def get_conn():
    host = find_primary()
    if not host:
        raise RuntimeError('No primary found (all hosts down or still initializing)')
    return psycopg2.connect(host=host, port=DB_PORT, dbname=DB_NAME,
                            user=DB_USER, password=DB_PASS)

@app.route('/')
def index():
    return jsonify({'ok': True, 'detected_primary': find_primary()})

@app.route('/write')
def write():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS events (id SERIAL PRIMARY KEY, msg TEXT, created_at TIMESTAMP DEFAULT now())")
    cur.execute("INSERT INTO events (msg) VALUES (%s) RETURNING id", (f'insert from app at {time.time()}',))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'status':'ok'})

@app.route('/read')
def read():
    conn = get_conn()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM events ORDER BY id DESC LIMIT 20")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)

@app.route('/health')
def health():
    try:
        host = find_primary()
        return jsonify({'ok': bool(host), 'primary': host})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

import csv, io, sqlite3
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, Response, redirect, url_for
from detector import analyze_domain
app=Flask(__name__)
DB_PATH=Path(__file__).parent/'history.db'
def db():
 c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c
def init_db():
 with db() as c: c.execute("CREATE TABLE IF NOT EXISTS scans (id INTEGER PRIMARY KEY, domain TEXT NOT NULL, status TEXT NOT NULL, risk_score INTEGER NOT NULL, checked_at TEXT NOT NULL)")
def save(result):
 with db() as c: c.execute('INSERT INTO scans(domain,status,risk_score,checked_at) VALUES(?,?,?,?)',(result['domain'],result['status'],result['risk_score'],datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
def dashboard():
 with db() as c:
  total=c.execute('SELECT COUNT(*) FROM scans').fetchone()[0]
  suspicious=c.execute("SELECT COUNT(*) FROM scans WHERE status='suspicious'").fetchone()[0]
  recent=c.execute('SELECT * FROM scans ORDER BY id DESC LIMIT 8').fetchall()
 return {'total':total,'suspicious':suspicious,'clean':total-suspicious,'recent':recent}
@app.route('/',methods=['GET','POST'])
def index():
 result=None; submitted=''; error=None
 if request.method=='POST':
  submitted=request.form.get('domain','').strip()
  try: result=analyze_domain(submitted); save(result)
  except ValueError as exc: error=str(exc)
 return render_template('index.html',result=result,submitted=submitted,error=error,dashboard=dashboard())
@app.route('/export')
def export_history():
 with db() as c: rows=c.execute('SELECT domain,status,risk_score,checked_at FROM scans ORDER BY id DESC').fetchall()
 out=io.StringIO(); writer=csv.writer(out); writer.writerow(['Domain','Result','Risk score','Checked at']); writer.writerows([tuple(r) for r in rows])
 return Response(out.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=domain-scan-history.csv'})
@app.route('/history/clear',methods=['POST'])
def clear_history():
 with db() as c: c.execute('DELETE FROM scans')
 return redirect(url_for('index'))
init_db()
if __name__=='__main__': app.run(debug=True)

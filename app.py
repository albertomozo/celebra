import os, sqlite3, json, secrets, hmac
from flask import Flask, request, jsonify, send_from_directory, abort
app=Flask(__name__)
DB=os.getenv('DATABASE_PATH','celebra.db')
KEY=os.getenv('ADMIN_KEY')
if not KEY: raise RuntimeError('Define ADMIN_KEY antes de iniciar la aplicación')
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
with db() as c:
 c.execute('CREATE TABLE IF NOT EXISTS event (id INTEGER PRIMARY KEY CHECK(id=1), title TEXT, dates TEXT, chosen TEXT)')
 c.execute('INSERT OR IGNORE INTO event VALUES (1,?,?,NULL)',('Comida entre amigos',json.dumps(['2027-01-09','2027-01-10','2027-01-16','2027-01-17'])))
 c.execute('CREATE TABLE IF NOT EXISTS votes (id TEXT PRIMARY KEY, name TEXT, adults INTEGER, kids INTEGER, dates TEXT, category TEXT, food TEXT, quantity TEXT, confirmed INTEGER DEFAULT 0, token TEXT)')
def admin():
 if not hmac.compare_digest(request.headers.get('X-Admin-Key',''),KEY): abort(401)
@app.get('/')
def index(): return send_from_directory(app.root_path,'index.html')
@app.get('/api/state')
def state():
 with db() as c:
  e=dict(c.execute('SELECT * FROM event').fetchone()); e['dates']=json.loads(e['dates']); rows=[dict(r) for r in c.execute('SELECT id,name,adults,kids,dates,category,food,quantity,confirmed FROM votes')]
  for r in rows:r['dates']=json.loads(r['dates'])
  counts=[{'date':d,'groups':sum(d in r['dates'] for r in rows),'people':sum(r['adults']+r['kids'] for r in rows if d in r['dates'])} for d in e['dates']]
  return jsonify(event=e,counts=counts,contributions=[{k:r[k] for k in ('name','category','food','quantity','confirmed')} for r in rows if not e['chosen'] or r['confirmed']],responses=len(rows),confirmed_people=sum(r['adults']+r['kids'] for r in rows if r['confirmed']))
@app.get('/api/admin')
def details():
 admin()
 with db() as c:
  rows=[dict(r) for r in c.execute('SELECT id,name,adults,kids,dates,category,food,quantity,confirmed FROM votes')]
  for r in rows:r['dates']=json.loads(r['dates'])
  return jsonify(rows)
@app.post('/api/event')
def event():
 admin(); p=request.get_json(); dates=p.get('dates',[]); title=str(p.get('title','')).strip(); chosen=p.get('chosen') or None
 from datetime import date
 try:
  if not title or len(title)>120 or not isinstance(dates,list) or not 1<=len(dates)<=30 or len(set(dates))!=len(dates) or any(date.fromisoformat(d).isoformat()!=d for d in dates) or chosen and chosen not in dates: raise ValueError()
 except (ValueError,TypeError): abort(400)
 with db() as c:
  old=c.execute('SELECT chosen FROM event').fetchone()[0]
  c.execute('UPDATE event SET title=?,dates=?,chosen=? WHERE id=1',(title,json.dumps(dates),chosen))
  if old!=chosen:c.execute('UPDATE votes SET confirmed=0')
 return jsonify(ok=True)
@app.post('/api/vote')
def vote():
 p=request.get_json(); categories=['Entrantes','Plato principal','Postres','Bebidas','Material','Por decidir']
 try:
  name=str(p['name']).strip(); a=int(p['adults']); k=int(p['kids']); dates=p['dates']; cat=p['category']; food=str(p.get('food','')).strip(); qty=str(p.get('quantity','')).strip()
  if not name or len(name)>80 or not 0<=a<=30 or not 0<=k<=30 or a+k<1 or not isinstance(dates,list) or cat not in categories or len(food)>200 or len(qty)>100:raise ValueError()
 except (KeyError,ValueError,TypeError):abort(400)
 with db() as c:
  e=c.execute('SELECT * FROM event').fetchone(); allowed=json.loads(e['dates']); dates=list(dict.fromkeys(dates)) if all(isinstance(d,str) for d in dates) else []
  if any(d not in allowed for d in dates):abort(400)
  confirmed=int(bool(p.get('confirmed')) and bool(e['chosen']) and e['chosen'] in dates)
  ident=p.get('id'); token=p.get('token')
  if ident:
   old=c.execute('SELECT token FROM votes WHERE id=?',(ident,)).fetchone()
   if not old or not isinstance(token,str) or not hmac.compare_digest(old['token'],token):abort(403)
  else:ident=secrets.token_urlsafe(12);token=secrets.token_urlsafe(32)
  c.execute('INSERT OR REPLACE INTO votes VALUES (?,?,?,?,?,?,?,?,?,?)',(ident,name,a,k,json.dumps(dates),cat,food,qty,confirmed,token))
 return jsonify(id=ident,token=token)
if __name__=='__main__':app.run(host='0.0.0.0',port=int(os.getenv('PORT','8000')))

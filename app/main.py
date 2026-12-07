from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from pathlib import Path
import sqlite3, json, csv, io, math
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'network.db'
app=FastAPI(title='AeroNetwork API',version='2.0')
ROUTES=[('MIA','Miami','Norteamérica',1857,21,160,3550,240,18500),('JFK','Nueva York','Norteamérica',3550,14,166,2480,420,32500),('LAX','Los Ángeles','Norteamérica',4840,7,166,1300,510,42000),('MEX','Ciudad de México','Centroamérica y México',2410,14,160,2150,260,22000),('SJO','San José','Centroamérica y México',540,21,160,3100,125,9000),('GUA','Guatemala','Centroamérica y México',1360,14,160,2050,180,13500),('BOG','Bogotá','Sudamérica',755,28,160,4780,155,10500),('LIM','Lima','Sudamérica',2350,14,160,2300,270,21000),('GRU','São Paulo','Sudamérica',5100,14,166,2420,520,43000),('EZE','Buenos Aires','Sudamérica',5350,7,166,1240,550,45000),('SCL','Santiago','Sudamérica',4800,7,166,980,490,41000),('PUJ','Punta Cana','Caribe',1590,14,160,2350,220,16000)]
@contextmanager
def connect():
 c=sqlite3.connect(DB);c.row_factory=sqlite3.Row
 try:
  with c: yield c
 finally: c.close()
def init():
 with connect() as c:
  c.executescript('CREATE TABLE IF NOT EXISTS routes(month INTEGER,code TEXT,city TEXT,region TEXT,km REAL,flights INTEGER,seats INTEGER,demand INTEGER,fare REAL,cost REAL,PRIMARY KEY(month,code)); CREATE TABLE IF NOT EXISTS scenarios(id INTEGER PRIMARY KEY, name TEXT, payload TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);')
  c.executemany('INSERT OR IGNORE INTO routes VALUES(?,?,?,?,?,?,?,?,?,?)',[(m,*r[:6],round(r[6]*[1.12,1.02,.97,.98,.89,.97,1.1,1.04,.85,.92,1.01,1.18][m-1]),*r[7:]) for m in range(1,13) for r in ROUTES])
init()
def metrics(r, flights=None,demand=None,fare=None,cost=None,seats=None):
 f=r['flights'] if flights is None else flights; d=r['demand'] if demand is None else demand;t=r['fare'] if fare is None else fare;c=r['cost'] if cost is None else cost;s=r['seats'] if seats is None else seats
 cap=f*s;p=min(cap,round(d));ask=cap*r['km'];rpk=p*r['km'];rev=p*t
 return dict(flights=f,capacity=cap,passengers=p,ask=ask,rpk=rpk,lf=rpk/ask if ask else 0,revenue=rev,contribution=rev-f*c,unserved=max(0,round(d)-p),yield_usd=rev/rpk if rpk else 0,prask=rev/ask if ask else 0)
def routes(month,region='Todas'):
 with connect() as c:return [dict(r) for r in c.execute('SELECT * FROM routes WHERE month=? AND (?=\'Todas\' OR region=?) ORDER BY code',(month,region,region))]
def aggregate(rs):
 ms=[metrics(r) for r in rs]; t={k:sum(m[k] for m in ms) for k in ('flights','capacity','passengers','ask','rpk','revenue','contribution','unserved')};t['lf']=t['rpk']/t['ask'] if t['ask'] else 0;t['destinations']=len(rs);return t
@app.get('/api/dashboard')
def dashboard(month:int=12,region:str='Todas'):
 rs=routes(month,region);return {'summary':aggregate(rs),'routes':[{**r,**metrics(r)} for r in rs],'trend':[{'month':m,**aggregate(routes(m,region))} for m in range(1,13)]}
class Scenario(BaseModel):
 name:str=Field(default='Escenario',max_length=100);month:int=Field(ge=1,le=12);code:str;flights:int=Field(ge=0,le=100);demand_change:float=Field(ge=-100,le=300);fare_change:float=Field(ge=-100,le=300);seats:int=Field(ge=1,le=500);cost:float=Field(ge=0,le=1000000)
def simulate(s):
 r=next((r for r in routes(s.month) if r['code']==s.code),None)
 if not r:raise HTTPException(404,'Ruta no encontrada')
 a=metrics(r);b=metrics(r,s.flights,r['demand']*(1+s.demand_change/100),r['fare']*(1+s.fare_change/100),s.cost,s.seats)
 return {'base':a,'scenario':b,'delta':{k:b[k]-a[k] for k in a}}
@app.post('/api/simulate')
def simulation(s:Scenario):return simulate(s)
@app.post('/api/scenarios')
def save(s:Scenario):
 result=simulate(s)
 with connect() as c:i=c.execute('INSERT INTO scenarios(name,payload) VALUES(?,?)',(s.name,json.dumps({'input':s.model_dump() if hasattr(s,'model_dump') else s.dict(),'result':result}))).lastrowid
 return {'id':i}
@app.get('/api/scenarios')
def saved():
 with connect() as c:return [dict(id=r['id'],name=r['name'],created=r['created'],**json.loads(r['payload'])) for r in c.execute('SELECT * FROM scenarios ORDER BY id DESC')]
@app.delete('/api/scenarios/{id}')
def delete(id:int):
 with connect() as c:
  if not c.execute('DELETE FROM scenarios WHERE id=?',(id,)).rowcount:raise HTTPException(404,'No existe')
 return {'deleted':id}
class Budget(BaseModel):
 month:int=Field(ge=1,le=12);region:str='Todas';flights:int=Field(ge=0,le=36);hours:int=Field(ge=0,le=300);max_per_route:int=Field(default=3,ge=0,le=5)
@app.post('/api/optimize')
def optimize(b:Budget):
 # Sparse dynamic programming, exact for integer half-hour block estimates.
 dp={(0,0):(0,[])}
 for r in routes(b.month,b.region):
  nxt={};h=math.ceil((r['km']/780+.5)*2)
  for (f,t),(v,choices) in dp.items():
   for k in range(b.max_per_route+1):
    key=(f+k,t+h*k)
    if key[0]>b.flights or key[1]>b.hours*2:continue
    gain=metrics(r,r['flights']+k)['contribution']-metrics(r)['contribution'];val=v+gain
    if key not in nxt or val>nxt[key][0]:nxt[key]=(val,choices+([dict(code=r['code'],base=r['flights'],proposed=r['flights']+k,additional=k,hours=h*k/2,gain=gain)] if k else []))
  dp=nxt
 key,(gain,choices)=max(dp.items(),key=lambda item:(item[1][0],-item[0][0],-item[0][1]));return {'gain':gain,'flights':key[0],'hours':key[1]/2,'allocation':choices}
@app.get('/api/export')
def export(month:int=12,region:str='Todas'):
 rs=dashboard(month,region)['routes'];out=io.StringIO()
 if rs:w=csv.DictWriter(out,fieldnames=rs[0].keys());w.writeheader();w.writerows(rs)
 return StreamingResponse(iter([out.getvalue()]),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=network.csv'})
app.mount('/',StaticFiles(directory=ROOT/'frontend',html=True),name='frontend')

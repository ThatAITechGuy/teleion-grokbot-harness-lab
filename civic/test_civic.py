import civic,unittest,json,sqlite3,csv,collections,hashlib
from pathlib import Path
def rows(p):
 with p.open() as f:return list(csv.DictReader(f))

class Checks(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.db=civic.ROOT
  cls.ev=json.loads((civic.HERE/'evidence.json').read_text())
  cls.book={r['id']:r for r in cls.ev['rows']}
 def test_schema(self):
  cards=json.loads((civic.HERE/'cards.json').read_text())
  self.assertEqual(cards,[civic.card(r,self.db) for r in self.ev['rows']])
  self.assertEqual(len(cards),25)
  self.assertEqual(len({x['title'] for x in cards}),len(cards))
  self.assertEqual(len(self.book),len(civic.cases))
  for c in cards:
   self.assertEqual(set(c),set('title text source verify mutation metric'.split()))
   self.assertTrue(Path(c['source']).is_file())
 def test_sealed_source(self):
  baseline={n:d for d,n in [x.split('  ',1) for x in (self.db/'SHA256SUMS.txt').read_text().splitlines()]}
  for k,path in civic.sources.items():self.assertEqual(baseline[path],self.ev['sha256'][k])
 def test_readonly(self):
  c=civic.read_only(civic.dbfile(self.db,'v'))
  self.assertEqual(c.execute('PRAGMA query_only').fetchone()[0],1)
  c.close()
 def test_counting_controls(self):
  c=sqlite3.connect(':memory:')
  c.execute('create table permits(city text,issued text,status text,kind text,local_key text)')
  c.executemany('insert into permits values(?,?,?,?,?)',[('Chicago','x','','PERMIT - SIGNS','A'),('Chicago','x',None,'PERMIT – EXPRESS PERMIT PROGRAM','B'),('Chicago','x','COMPLETE','PERMIT - NEW CONSTRUCTION','C'),('New York','x','','','X'),('New York','x','','','X'),('New York',None,'','','Y')])
  for key,pair in [('status',(3,1)),('spelling',(2,3)),('job',(2,1))]:
   self.assertEqual(c.execute(self.book[key]['sql']).fetchone(),pair)
  c.close()
 def test_link_export(self):
  data=rows(self.db/'Municipal/nyc-warehouse-permit-links.csv')
  r=self.book['join']; self.assertEqual((len(data),len({x['bbl'] for x in data})),(r['base_count'],r['variant_count']))
  self.assertEqual(sum(x['issued']>='2020-01-01' for x in data),self.book['recentjoin']['variant_count'])
 def test_aggregate_regrade(self):
  d=rows(self.db/'Municipal/permit-types.csv')
  self.assertEqual(sum(int(x['rows']) for x in d if x['city']=='Chicago'),self.book['status']['base_count'])
  for k,f in [('signs','SIGNS'),('elevator','ELEVATOR EQUIPMENT'),('demolition','WRECKING/DEMOLITION'),('construction','NEW CONSTRUCTION')]:
   self.assertEqual(sum(int(x['rows']) for x in d if x['city']=='Chicago' and x['kind'].endswith(f)),self.book[k]['base_count'])
 def test_numeric_deltas(self):
  for r in self.book.values():self.assertEqual(r['difference'],r['variant_count']-r['base_count'])
if __name__=='__main__':unittest.main()

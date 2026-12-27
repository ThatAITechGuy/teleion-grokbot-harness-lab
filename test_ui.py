from pathlib import Path
import subprocess,tempfile
chrome=next((Path.home()/'Library/Caches/ms-playwright').glob('chromium_headless_shell-1255/*/chrome-headless-shell'))
tests="""
try {
let n=0;function ok(v){n++;if(!v)throw Error('check '+n)}
ok($('list').children.length===157);
for(let g of groups.slice(0,-1)){tab(g);ok($('list').children.length>0);for(let r of (g==='Intel leads'?data.leads:data.cards.filter(t=>t.group===g)))show(r)}
tab('Swarm');let w=$('bench').querySelector('input');w.value='6';w.oninput();ok($('bench').innerText.includes('0 / 102'));
tab('Kits');let t=$('bench').querySelector('input');t.value=5;t.oninput();ok($('bench').innerText.includes('0.82'));
tab('All cards');$('stage').value='Measured';render(true);ok($('list').children.length===37);
tab('Civic data');$('search').value='elevator';render(true);ok($('list').children.length>0);
let base=get(active),title=base.title;fork(base);$('f-title').value='My assertion';$('edit').requestSubmit();ok(group==='My forks'&&work.forks.length===1);ok(base.title===title);let f=get(active);ok(f.title==='My assertion'&&f.parent===base.id&&f.status==='Draft');fork(f);$('f-metric').value='New metric';$('edit').requestSubmit();ok(work.forks.length===2);
let rev=$('detail').querySelector('select');rev.value='Keep';rev.onchange();let backup=JSON.stringify(work);loadWork(JSON.parse(backup));ok(work.reviews[active]==='Keep');ok(get(active).metric==='New metric');let bad=false;try{loadWork({version:1,forks:[{parent:'bad'}],reviews:{}})}catch{bad=true}ok(bad);
tab('Generation');ok($('list').children.length===65);let id=get(active).related;$('content .prompt')?.click();document.querySelector('#content .prompt button').click();ok(active===id);tab('Intel leads');ok($('list').children.length===312);ok($('detail').querySelector('a').href.startsWith('https://intel.teleionlabs.com/'));
tab('Creative');$('search').value='_______no-match';render(true);ok($('detail').innerText.includes('No matches'));document.title='PASS '+n;
}catch(e){document.title='FAIL '+e.message}document.body.replaceChildren()
"""
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'test.html';f.write_text(Path('Open.html').read_text().replace('</script>',tests+'</script>'))
 r=subprocess.run([str(chrome),'--disable-background-networking','--disable-extensions','--disable-gpu','--user-data-dir='+tmp+'/user','--dump-dom',f.as_uri()],capture_output=True,timeout=50)
 print(r.stdout.split(b'<title>')[1][:55]);assert b'<title>PASS ' in r.stdout

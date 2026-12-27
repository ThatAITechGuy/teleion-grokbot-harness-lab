from pathlib import Path as P
import tempfile,subprocess,re
chrome=next((P.home()/'Library/Caches/ms-playwright').glob('chromium_headless_shell-1255/*/chrome-headless-shell'))
tests="""
if(window.redraw){
function sample(){redraw();let p=new Uint8Array(4*c.width*c.height);gl.readPixels(0,0,c.width,c.height,gl.RGBA,gl.UNSIGNED_BYTE,p);if(gl.getError())throw Error('GL error');return p}
let a=sample();$('dry').click();let b=sample();$('both').click();$('mask').checked=true;let d=sample();
let xs=[],left=0,right=0;for(let i=0;i<b.length;i+=4){if(b[i]!==d[i]||b[i+1]!==d[i+1]||b[i+2]!==d[i+2]){if(i/4%c.width<c.width/2){left++;if(xs.length<6)xs.push([i/4%c.width,Math.floor(i/4/c.width),b[i],d[i]])}else right++}}
$('mask').checked=false;$('mode').selectedIndex=2;let v=sample();$('interaction').checked=false;let u=sample();
let delta=0;for(let i=0;i<v.length;i+=4)delta+=u[i]-v[i];
$('mode').selectedIndex=0;$('interaction').checked=true;$('w').value=55;$('h').value=95;redraw();
document.title=(left===0&&right>5000&&delta>0?'PASS ':'FAIL ')+JSON.stringify({left,right,delta,xs,width:c.width})}
"""
with tempfile.TemporaryDirectory() as tmp:
 p=P(tmp)/'test.html';p.write_text(P('Open.html').read_text().replace('</script>',tests+'</script>'))
 t=subprocess.run([str(chrome),'--disable-background-networking','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-first-run','--user-data-dir='+tmp+'/user','--window-size=1210,920','--virtual-time-budget=1500','--dump-dom','--screenshot='+str(P('preview.png').resolve()),p.as_uri()],capture_output=True,timeout=65)
 print(re.search(b'<title>(.*?)</title>',t.stdout,re.S)[1][:420]);assert b'<title>PASS ' in t.stdout

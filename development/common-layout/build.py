from pathlib import Path
import subprocess,tempfile,sys
if len(sys.argv)!=3:raise SystemExit("Usage: build.py V1.8.1.html OUTPUT.html")
here=Path(__file__).resolve().parent
source=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
with tempfile.TemporaryDirectory() as root:
 tmp=Path(root)
 for i,name in enumerate(('patch_settings.py','patch_start.py','scan_patch.py','roster_patch.py')):
  dest=tmp/f'{i}.html'
  subprocess.run([sys.executable,here/name,source,dest],check=True)
  if i==1:
   s=dest.read_text()
   key='indexedDB.open("FruitHarvest",1)'
   assert s.count(key)==1
   dest.write_text(s.replace(key,'indexedDB.open("FruitHarvestPreview-new",1)'))
  source=dest
 out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(source.read_bytes())

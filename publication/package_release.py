"""Create a source-and-frozen-input archive, then verify every included byte."""
from pathlib import Path
import subprocess,zipfile,hashlib,json,sys
root=Path(__file__).resolve().parents[1]; repo=root.parent
target=Path(sys.argv[1]).resolve(); target.parent.mkdir(parents=True,exist_ok=True)
listed=subprocess.check_output(['git','-c',f'safe.directory={repo.as_posix()}','ls-files','--cached','--others','--exclude-standard','-z'],cwd=repo).decode().split('\0')
files=sorted(set(p for p in listed if p and (repo/p).is_file()))
manifest={p:hashlib.sha256((repo/p).read_bytes()).hexdigest() for p in files}
required=['TBBP/src/expansion/run.py','TBBP/processed/demand.gpkg','TBBP/processed/candidates.gpkg','TBBP/processed/facilities.gpkg','TBBP/processed/study_area.gpkg','TBBP/expansion/routing_v2.npz','TBBP/tests/test_expansion_pipeline.py','TBBP/requirements-person-a.txt','TBBP/reports/SOURCES.md']
assert all(p in manifest for p in required)
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for path in files:z.write(repo/path,path)
    z.writestr('ARCHIVE_SHA256.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    for path,digest in manifest.items():assert hashlib.sha256(z.read(path)).hexdigest()==digest,path
print(json.dumps(dict(archive=str(target),files=len(files),bytes=target.stat().st_size,all_file_hashes_verified=True)))

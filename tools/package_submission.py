"""Create and verify a portable ZIP without actual local DB configuration or .git."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import shutil, subprocess

ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'submission/PHPLab04_Source.zip'
target.parent.mkdir(exist_ok=True)
with ZipFile(target,'w',ZIP_DEFLATED) as z:
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file(): continue
        rel=path.relative_to(ROOT)
        if any(p in {'.git','.playwright-cli','__pycache__','tmp','source-text'} for p in rel.parts): continue
        if path.name=='config.php' or path.suffix=='.log': continue
        if rel.parts[0]=='submission' and path.suffix!='.pdf': continue
        # Ship seed illustrations, not random images produced during HTTP tests.
        if 'uploads' in rel.parts and path.suffix.lower() in {'.jpg','.png','.webp'}:
            if not (ROOT/rel.parts[0]/'sample-images'/path.name).is_file(): continue
        z.write(path,Path('PHPLab04')/rel)
with ZipFile(target) as z:
    assert z.testzip() is None
    names=z.namelist()
    assert not any(n.endswith('/config.php') or '/.git/' in n for n in names)
    required=['setup.cmd','run-clubhub.cmd','run-minishop.cmd','tools/setup.php','docs/REPORT.md','submission/PHP-Lab04_Report.pdf']
    required += [f'{app}/{file}' for app in ['clubhub','minishop-mvc'] for file in ['.htaccess','public/.htaccess','public/index.php','public/uploads/.htaccess','config/config.example.php','database/schema.sql']]
    required += ['clubhub/public/assets/fonts/Manrope.ttf','clubhub/sample-images/hackathon.jpg','minishop-mvc/sample-images/mouse.jpg']
    assert all('PHPLab04/'+p in names for p in required)
    extracted=ROOT/'tmp/package-check'
    extracted.mkdir(parents=True,exist_ok=True)
    z.extractall(extracted)
# Setup from a different folder: ensures config generation and relative paths work.
php=shutil.which('php') or 'C:/xampp/php/php.exe'
subprocess.run([php,str(extracted/'PHPLab04/tools/setup.php')],check=True)
subprocess.run([php,str(extracted/'PHPLab04/tests/entity_check.php')],check=True,stdout=subprocess.DEVNULL)
print(f'ZIP verified: {len(names)} files, {target.stat().st_size:,} bytes; setup and entity checks work after extraction.')

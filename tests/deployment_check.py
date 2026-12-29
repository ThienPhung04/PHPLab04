"""Verify public document roots with PHP built-in and Apache subdirectory deployment."""
import json, urllib.request, urllib.error
from pathlib import Path
rows=[]
for base in ['http://127.0.0.1:8041','http://127.0.0.1:8042','http://localhost/PHPLab04/clubhub','http://localhost/PHPLab04/minishop-mvc']:
    detail='/events/1' if '8041' in base or 'clubhub' in base else '/products/1'
    for path in ['/',detail,'/config/config.php','/database/schema.sql','/app/core/Database.php']:
        try:
            r=urllib.request.urlopen(base+path); code=r.code; body=r.read().decode('utf-8')
        except urllib.error.HTTPError as e: code=e.code; body=e.read().decode('utf-8')
        passed=code==200 if path in ['/',detail] else code in [403,404] and '<?php' not in body and 'CREATE DATABASE' not in body
        assert passed,(base,path,code)
        rows.append(dict(url=base+path,status=code,result='PASS'))
Path(__file__).resolve().parents[1].joinpath('docs/deployment-results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{len(rows)} deployment checks passed.')

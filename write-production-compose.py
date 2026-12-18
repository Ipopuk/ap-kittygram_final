"""Prepare published-image Compose without embedding credentials."""
from pathlib import Path
import sys

import yaml

root = Path(__file__).parent
username = sys.argv[1]
compose = yaml.safe_load((root / 'docker-compose.yml').read_text(encoding='utf-8'))
for name in ('backend', 'frontend', 'gateway'):
    service = compose['services'][name]
    service.pop('build', None)
    service['image'] = f'{username}/kittygram_{name}:latest'
(root / 'docker-compose.production.yml').write_text(yaml.safe_dump(compose, sort_keys=False), encoding='utf-8')
(root / 'kittygram_workflow.yml').write_bytes((root / '.github/workflows/main.yml').read_bytes())
(root / 'tests.yml').write_text(yaml.safe_dump({'repo_owner': 'Ipopuk', 'kittygram_domain': 'http://localhost:8001/', 'taski_domain': 'http://localhost:8000/', 'dockerhub_username': username}, sort_keys=False), encoding='utf-8')

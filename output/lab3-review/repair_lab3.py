#!/usr/bin/env python3
"""Repair the reviewed server checkout. Does not deploy, commit, or run Ansible."""
import datetime
import os
from pathlib import Path
import shutil
import sys

try:
    import yaml
except ImportError:
    sys.exit('PyYAML is unavailable. Run this with the Python interpreter used by Ansible; no files were changed.')

root = Path.cwd()
if not (root / 'manifests/db-deployment.yaml').is_file():
    sys.exit('Run from /home/burok006/inet4031-team-3. No files changed.')

def read(name):
    return yaml.safe_load((root / name).read_text())

def encode(value):
    return yaml.safe_dump(value, sort_keys=False)

changes = {}
compose = read('week-2/docker-compose.yml')
for name, port in [('db', '5432'), ('flask', '5000')]:
    compose['services'][name]['expose'] = [port]
changes['week-2/docker-compose.yml'] = encode(compose)

# Check references before editing anything; never print secret contents.
for filename, expected in [('db-secret.yaml', 'db-credentials'),
                           ('flask-secret.yaml', 'flask-credentials')]:
    secret = read('manifests/' + filename)
    if secret.get('kind') != 'Secret' or secret.get('metadata', {}).get('name') != expected:
        sys.exit(f'{filename}: expected Secret named {expected}. No files changed.')
    keys = set(secret.get('data', {})) | set(secret.get('stringData', {}))
    required = {'POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD'} if filename.startswith('db') else {'DATABASE_URL'}
    if not required <= keys:
        sys.exit(f'{filename}: missing required keys {sorted(required - keys)}. No files changed.')

db = read('manifests/db-deployment.yaml')
container = next(c for c in db['spec']['template']['spec']['containers'] if c['name'] == 'db')
env = [e for e in container.get('env', [])
       if e['name'] not in {'POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD', 'DATABASE_URL'}]
if env:
    container['env'] = env
else:
    container.pop('env', None)
sources = container.setdefault('envFrom', [])
if not any(s.get('secretRef', {}).get('name') == 'db-credentials' for s in sources):
    sources.append({'secretRef': {'name': 'db-credentials'}})
# Explicit shell expands the existing Secret-backed environment variables.
container['livenessProbe']['exec']['command'] = [
    'sh', '-c', 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
]
# Matches the assignment; see review notes about single-instance PostgreSQL.
db['spec']['strategy'] = {'type': 'RollingUpdate', 'rollingUpdate': {'maxSurge': 1, 'maxUnavailable': 0}}
changes['manifests/db-deployment.yaml'] = encode(db)

nginx = read('manifests/nginx-service.yaml')
nginx['spec']['type'] = 'LoadBalancer'
nginx['spec']['ports'] = [{'name': 'http', 'port': 80, 'targetPort': 80, 'protocol': 'TCP'}]
changes['manifests/nginx-service.yaml'] = encode(nginx)

site = (root / 'ansible/site.yml').read_text()
marker = '- name: Deploy application stack'
if marker in site:
    start = site.index(marker)
    end = site.find('\n- name:', start + len(marker))
    if end < 0:
        end = len(site)
    site = site[:start] + '\n'.join('# ' + line if line else '#' for line in site[start:end].splitlines()) + '\n' + site[end:]
if '\n- name: Set up k3d cluster\n' not in site:
    site += '''
# Lab 3, page 13: write this play, but do not run it on the university VM.
- name: Set up k3d cluster
  hosts: localhost
  connection: local
  become: yes
  environment:
    PATH: "/usr/local/bin:{{ ansible_env.PATH }}"
  vars:
    k3d_host_port: 8093
    # Set to the exact Step 7 subnet before this role is considered complete.
    k3d_subnet: ""
  roles:
    - k3d-setup
'''
changes['ansible/site.yml'] = site
changes['ansible/roles/k3d-setup/tasks/main.yml'] = '''---
- name: Check if k3d is installed
  ansible.builtin.command: which k3d
  register: k3d_check
  failed_when: false
  changed_when: false

- name: Install k3d if absent
  ansible.builtin.shell: |
    set -o pipefail
    curl -fsSL https://raw.githubusercontent.com/k3d-io/k3d/main/install.sh | bash
  args:
    executable: /bin/bash
  when: k3d_check.rc != 0

- name: Check existing k3d clusters
  ansible.builtin.command: k3d cluster list --output json
  register: cluster_list
  changed_when: false

- name: Create the missing lab cluster
  when: "'myapp' not in (cluster_list.stdout | from_json | map(attribute='name') | list)"
  block:
    - name: Require the actual subnet from Step 7
      ansible.builtin.assert:
        that:
          - k3d_subnet | default('') | length > 0
        fail_msg: Set k3d_subnet to your actual Step 7 subnet; do not guess it.

    - name: Create myapp with two agents and Team 3 port
      ansible.builtin.command:
        argv:
          - k3d
          - cluster
          - create
          - myapp
          - --agents
          - "2"
          - --port
          - "{{ k3d_host_port }}:80@loadbalancer"
          - --k3s-arg
          - "--disable=traefik@server:0"
          - --subnet
          - "{{ k3d_subnet }}"
'''

# Avoid silently replacing a role that was added since the captured output.
role = root / 'ansible/roles/k3d-setup/tasks/main.yml'
if role.exists() and role.read_text() != changes['ansible/roles/k3d-setup/tasks/main.yml']:
    sys.exit('A different k3d-setup role already exists; review it before proceeding. No files changed.')

for name, value in changes.items():
    yaml.safe_load(value)

backup = root.parent / ('lab3-backup-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
backup.mkdir(mode=0o700)
for name in changes:
    source = root / name
    if source.exists():
        dest = backup / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)

for name, value in changes.items():
    dest = root / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(value)
    print('Updated:', name)

print('Backup:', backup)
print('Secrets were preserved. No cluster actions or Git commits were performed.')
print('Use week-2/docker-compose.yml; the broken root Compose file was left untouched.')
print('Still required: confirm k3d_subnet and verify the running cluster. Do not run Ansible on the lab VM.')

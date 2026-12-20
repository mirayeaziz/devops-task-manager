#!/usr/bin/env bash
# Creates the Ansible Vault (encrypted secrets) and checks the playbook. Run inside WSL Ubuntu:
#   bash scripts/ansible-setup.sh
set -euo pipefail
cd "$(dirname "$0")/../ansible"
export ANSIBLE_CONFIG="$PWD/ansible.cfg"   # needed because /mnt/d is world-writable

ansible-galaxy collection install -r requirements.yml >/dev/null

# Vault password lives in the WSL home folder (outside the repo, never committed)
export ANSIBLE_VAULT_PASSWORD_FILE="$HOME/.taskmanager_vault_pass"
if [ ! -f "$ANSIBLE_VAULT_PASSWORD_FILE" ]; then
  openssl rand -hex 24 > "$ANSIBLE_VAULT_PASSWORD_FILE"; chmod 600 "$ANSIBLE_VAULT_PASSWORD_FILE"
  echo "Created vault password file in WSL home"
fi

if [ ! -f inventory/group_vars/all/vault.yml ]; then
  printf 'vault_db_password: "%s"\nvault_jwt_secret: "%s"\n' "$(openssl rand -hex 16)" "$(openssl rand -hex 32)" \
    | ansible-vault encrypt --output inventory/group_vars/all/vault.yml -
  echo "Created encrypted inventory/group_vars/all/vault.yml"
fi
head -1 inventory/group_vars/all/vault.yml

INV=inventory/hosts.ini
[ -f "$INV" ] || INV=inventory/hosts.ini.example
ansible-playbook -i "$INV" playbooks/site.yml --syntax-check
ansible-inventory -i "$INV" --graph

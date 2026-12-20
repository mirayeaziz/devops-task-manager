#!/usr/bin/env bash
# Runs Ansible from WSL against the EC2 server created by Terraform.
#   bash scripts/ansible-run.sh ping      -> connectivity test
#   bash scripts/ansible-run.sh           -> full playbook (configure server + deploy app)
set -euo pipefail
cd "$(dirname "$0")/../ansible"
export ANSIBLE_CONFIG="$PWD/ansible.cfg"
export ANSIBLE_VAULT_PASSWORD_FILE="$HOME/.taskmanager_vault_pass"

# Windows drives give every file 777 permissions; SSH refuses such keys, so use a private copy.
mkdir -p ~/.ssh
cp ../terraform/taskmanager-key.pem ~/.ssh/taskmanager-key.pem
chmod 600 ~/.ssh/taskmanager-key.pem
EXTRA=(-e ansible_ssh_private_key_file="$HOME/.ssh/taskmanager-key.pem")

if [ "${1:-}" = "ping" ]; then
  ansible all "${EXTRA[@]}" -m ansible.builtin.ping
else
  ansible-playbook playbooks/site.yml "${EXTRA[@]}"
fi

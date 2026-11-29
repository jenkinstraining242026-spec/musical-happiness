#!/usr/bin/env bash
# Provisionnement de la machine de développement (exécuté par « vagrant up » ou « vagrant provision »)
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q python3 python3-venv python3-pip git
cd /vagrant
python3 -m venv /home/vagrant/venv
/home/vagrant/venv/bin/pip install -q -r requirements.txt pytest
chown -R vagrant:vagrant /home/vagrant/venv
echo "Machine prête : vagrant ssh, puis cd /vagrant && ~/venv/bin/pytest"

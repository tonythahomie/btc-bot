#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip git
mkdir -p "$HOME/btc15"
cd "$HOME/btc15"
git clone https://github.com/tonythahomie/btc-bot.git .
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
sudo tee /etc/systemd/system/btc15-web.service >/dev/null <<EOF
[Unit]
Description=BTC15 PRO Streamlit website
After=network.target
[Service]
User=$USER
WorkingDirectory=$HOME/btc15
Environment=PATH=$HOME/btc15/.venv/bin
ExecStart=$HOME/btc15/.venv/bin/streamlit run app.py --server.address 0.0.0.0 --server.port 8501
Restart=always
RestartSec=5
[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable --now btc15-web
echo "Open port 8501 in your cloud firewall, then visit http://YOUR_VM_PUBLIC_IP:8501"

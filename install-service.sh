#!/usr/bin/env bash
# Instala o thermo_display.py como servico do systemd (inicia no boot)
# Uso: ./install-service.sh
set -e

SERVICE=thermo-display
# Pasta onde este script esta (a pasta do projeto)
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Usuario que vai rodar o servico (o usuario atual, mesmo se rodar com sudo)
RUN_USER="${SUDO_USER:-$USER}"

echo "==> Criando /etc/systemd/system/$SERVICE.service"
echo "    usuario: $RUN_USER"
echo "    pasta:   $DIR"

sudo tee /etc/systemd/system/$SERVICE.service > /dev/null <<EOF
[Unit]
Description=Thermo display (DHT11 + OLED)
After=multi-user.target

[Service]
Type=simple
User=$RUN_USER
WorkingDirectory=$DIR
ExecStart=/usr/bin/python3 -u $DIR/thermo_display.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

echo "==> Ativando e iniciando o servico"
sudo systemctl daemon-reload
sudo systemctl enable $SERVICE
sudo systemctl restart $SERVICE

sleep 2
sudo systemctl --no-pager status $SERVICE || true

echo
echo "Pronto! Comandos uteis:"
echo "  journalctl -u $SERVICE -f          # ver as leituras"
echo "  sudo systemctl restart $SERVICE    # reiniciar (ex: depois de git pull)"
echo "  sudo systemctl stop $SERVICE       # parar"
echo "  sudo systemctl disable $SERVICE    # nao iniciar mais no boot"

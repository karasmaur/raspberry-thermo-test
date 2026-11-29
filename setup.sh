#!/usr/bin/env bash
# Configura o Raspberry Pi para rodar display.py e thermo_display.py
# Uso: ./setup.sh   (depois: source ~/thermo-env/bin/activate)
set -e

VENV="$HOME/thermo-env"

echo "==> Instalando pacotes do sistema"
sudo apt update
sudo apt install -y python3-pip python3-venv python3-pil i2c-tools
sudo apt install -y libgpiod2 || sudo apt install -y python3-libgpiod

echo "==> Criando ambiente virtual em $VENV"
rm -rf "$VENV"
python3 -m venv --system-site-packages "$VENV"
source "$VENV/bin/activate"

echo "==> Instalando bibliotecas Python"
python -m pip install --upgrade pip
python -m pip install adafruit-blinka adafruit-circuitpython-ssd1306 adafruit-circuitpython-dht

echo "==> Verificando instalacao"
python -c "import board, adafruit_ssd1306, adafruit_dht; print('ok')"

echo "==> Habilitando I2C"
sudo raspi-config nonint do_i2c 0 || echo "Nao foi possivel habilitar o I2C automaticamente; use: sudo raspi-config"

echo
echo "Pronto! Para rodar:"
echo "  source $VENV/bin/activate"
echo "  python thermo_display.py"

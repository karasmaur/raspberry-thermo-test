#!/usr/bin/env bash
# Configura o Raspberry Pi (Raspbian Stretch) para rodar display.py e thermo_display.py
# Uso: ./setup.sh
set -e

# O Stretch saiu dos servidores normais; aponta o apt para o arquivo legado
if grep -q stretch /etc/os-release; then
    echo "==> Raspbian Stretch detectado, usando legacy.raspbian.org"
    sudo cp -n /etc/apt/sources.list /etc/apt/sources.list.bak || true
    echo "deb http://legacy.raspbian.org/raspbian/ stretch main contrib non-free rpi" \
        | sudo tee /etc/apt/sources.list > /dev/null
fi

APT_UPDATE="sudo apt-get -o Acquire::Check-Valid-Until=false update"

echo "==> Atualizando lista de pacotes"
if ! $APT_UPDATE; then
    # Se o repositorio da Raspberry Pi Foundation falhar, desativa e tenta de novo
    if [ -f /etc/apt/sources.list.d/raspi.list ]; then
        echo "==> Desativando raspi.list e tentando novamente"
        sudo mv /etc/apt/sources.list.d/raspi.list /etc/apt/sources.list.d/raspi.list.disabled
        $APT_UPDATE
    else
        exit 1
    fi
fi

echo "==> Instalando pacotes do sistema"
sudo apt-get install -y python3-smbus python3-pil python3-pip python3-dev python3-setuptools build-essential i2c-tools fonts-dejavu-core python3-rpi.gpio

echo "==> Instalando Adafruit_DHT"
sudo python3 -m pip install Adafruit_DHT

echo "==> Verificando instalacao"
python3 -c "import smbus, PIL, Adafruit_DHT; print('ok')"

echo "==> Habilitando I2C"
sudo raspi-config nonint do_i2c 0 || echo "Nao foi possivel habilitar o I2C automaticamente; use: sudo raspi-config"

echo
echo "Pronto! Para rodar:"
echo "  python3 display.py"
echo "  python3 thermo_display.py"

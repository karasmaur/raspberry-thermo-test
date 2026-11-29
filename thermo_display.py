#Bibliotecas utilizadas
import time
import Adafruit_DHT
from PIL import Image, ImageDraw, ImageFont
from oled import SSD1306

# Configuracoes do sensor DHT11 (pino de dados no GPIO 17)
pin = 17
sensor = Adafruit_DHT.DHT11

# Configuracoes do display
WIDTH = 128
HEIGHT = 64

#Inicializacao do display OLED (barramento I2C 1, endereco 0x3C)
oled = SSD1306(WIDTH, HEIGHT, bus=1, addr=0x3C)

# Limpar display
oled.fill(0)
oled.show()

# Cria uma imagem em modo 1-bit (preto e branco)
image = Image.new("1", (oled.width, oled.height))
draw = ImageDraw.Draw(image)

# Carrega uma fonte maior (DejaVu Sans); se nao existir, usa a fonte padrao
TAMANHO_FONTE = 16
try:
    fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", TAMANHO_FONTE)
except IOError:
    print("fonte DejaVu nao encontrada, usando a fonte padrao")
    fonte = ImageFont.load_default()


def mostrar(linhas):
    # Apaga o conteudo anterior da imagem (retangulo preto na tela toda)
    draw.rectangle((0, 0, oled.width, oled.height), outline=0, fill=0)

    # Desenha cada linha de texto, uma abaixo da outra
    y = 8  # margem no topo para o texto nao ficar cortado
    for linha in linhas:
        draw.text((0, y), linha, font=fonte, fill=255)
        y += 24  # espaco entre as linhas (fonte de 16 px + folga)

    # Mostra a imagem no display
    oled.image(image)
    oled.show()


try:
    while True:
        hum, temp = Adafruit_DHT.read_retry(sensor, pin)

        if hum is not None and temp is not None:
            print(temp)
            print(hum)
            mostrar([
                "Temp: {:.1f} C".format(temp),
                "Umid: {:.1f} %".format(hum),
            ])
        else:
            print("veio vazio, algum erro")
            mostrar(["Erro na leitura", "do sensor"])

        # O DHT11 nao deve ser lido mais de uma vez a cada ~1-2 segundos
        time.sleep(2)
except KeyboardInterrupt:
    print("---STOP----")
finally:
    # Limpa o display ao sair
    oled.fill(0)
    oled.show()

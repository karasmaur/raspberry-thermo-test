#Bibliotecas utilizadas
import time
import board
import busio
import adafruit_dht
from PIL import Image, ImageDraw, ImageFont
import adafruit_ssd1306

# Configuracoes do sensor DHT11 (pino de dados no GPIO 17)
sensor = adafruit_dht.DHT11(board.D17)

# Configuracoes do display
WIDTH = 128
HEIGHT = 64

#Configuracao do I2C
i2c = busio.I2C(board.SCL, board.SDA)

#Inicializacao do display OLED
oled = adafruit_ssd1306.SSD1306_I2C(WIDTH, HEIGHT, i2c, addr=0x3C)

# Limpar display
oled.fill(0)
oled.show()

# Cria uma imagem em modo 1-bit (preto e branco)
image = Image.new("1", (oled.width, oled.height))
draw = ImageDraw.Draw(image)

# Carrega a fonte padrao
fonte = ImageFont.load_default()


def mostrar(linhas):
    # Apaga o conteudo anterior da imagem (retangulo preto na tela toda)
    draw.rectangle((0, 0, oled.width, oled.height), outline=0, fill=0)

    # Desenha cada linha de texto, uma abaixo da outra
    y = 0
    for linha in linhas:
        draw.text((0, y), linha, font=fonte, fill=255)
        y += 16

    # Mostra a imagem no display
    oled.image(image)
    oled.show()


try:
    while True:
        try:
            temp = sensor.temperature
            hum = sensor.humidity
        except RuntimeError as erro:
            # O DHT11 falha leituras com frequencia; e normal, so tentar de novo
            print("erro na leitura:", erro)
            temp, hum = None, None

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
    # Limpa o display e libera o sensor ao sair
    oled.fill(0)
    oled.show()
    sensor.exit()

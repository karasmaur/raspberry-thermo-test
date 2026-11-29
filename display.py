#Bibliotecas utilizadas
import board
import busio
from PIL import Image, ImageDraw, ImageFont
import adafruit_ssd1306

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

# Texto a ser exibido 
texto = "AI DELICIA PAPAI"

# Desenha o texto na imagem
draw.text((0,0), texto, font=fonte, fill=255) 

# Mostra a imagem no display
oled.image(image)
oled.show()
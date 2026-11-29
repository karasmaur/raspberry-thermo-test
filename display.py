#Bibliotecas utilizadas
from PIL import Image, ImageDraw, ImageFont
from oled import SSD1306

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

# Carrega a fonte padrao
fonte = ImageFont.load_default()


def mostrar(linhas):
    # Apaga o conteudo anterior da imagem (retangulo preto na tela toda)
    draw.rectangle((0, 0, oled.width, oled.height), outline=0, fill=0)

    # Desenha cada linha de texto, uma abaixo da outra
    y = 4  # margem no topo para o texto nao ficar cortado
    for linha in linhas:
        draw.text((0, y), linha, font=fonte, fill=255)
        y += 16

    # Mostra a imagem no display
    oled.image(image)
    oled.show()


# Texto a ser exibido (teste do display)
mostrar([
    "AI DELICIA PAPAI",
    "Display OK",
])

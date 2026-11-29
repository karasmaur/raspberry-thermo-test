# Driver simples para display OLED SSD1306 via I2C
# Usa apenas python3-smbus e python3-pil (funciona no Raspbian Stretch / Python 3.5)
import smbus

# Byte de controle: 0x00 = comando, 0x40 = dados
_CMD = 0x00
_DATA = 0x40

# Tamanho de cada bloco enviado (limite do SMBus e 32 bytes)
_CHUNK = 16


class SSD1306:
    def __init__(self, width=128, height=64, bus=1, addr=0x3C):
        self.width = width
        self.height = height
        self.pages = height // 8
        self.addr = addr
        self.bus = smbus.SMBus(bus)
        self.buffer = [0] * (width * self.pages)
        self._init_display()

    def _cmd(self, *cmds):
        for c in cmds:
            self.bus.write_byte_data(self.addr, _CMD, c)

    def _init_display(self):
        self._cmd(
            0xAE,                       # display desligado
            0xD5, 0x80,                 # clock
            0xA8, self.height - 1,      # multiplex
            0xD3, 0x00,                 # offset
            0x40,                       # linha inicial 0
            0x8D, 0x14,                 # charge pump ligado
            0x20, 0x00,                 # enderecamento horizontal
            0xA1,                       # espelha colunas
            0xC8,                       # espelha linhas
            0xDA, 0x12 if self.height == 64 else 0x02,  # configuracao dos pinos COM
            0x81, 0xCF,                 # contraste
            0xD9, 0xF1,                 # pre-charge
            0xDB, 0x40,                 # VCOM
            0xA4,                       # mostra o conteudo da RAM
            0xA6,                       # modo normal (nao invertido)
            0xAF,                       # display ligado
        )

    def fill(self, color):
        # 0 = tudo apagado, 1 = tudo aceso
        value = 0xFF if color else 0x00
        self.buffer = [value] * (self.width * self.pages)

    def image(self, img):
        # Copia uma imagem PIL (modo "1") para o buffer
        if img.mode != "1":
            img = img.convert("1")
        if img.size != (self.width, self.height):
            raise ValueError("A imagem deve ter {}x{}".format(self.width, self.height))

        pix = img.load()
        for page in range(self.pages):
            for x in range(self.width):
                byte = 0
                for bit in range(8):
                    if pix[x, page * 8 + bit]:
                        byte |= 1 << bit
                self.buffer[page * self.width + x] = byte

    def show(self):
        # Define a area de escrita como a tela inteira e envia o buffer
        self._cmd(0x21, 0, self.width - 1)   # colunas
        self._cmd(0x22, 0, self.pages - 1)   # paginas
        for i in range(0, len(self.buffer), _CHUNK):
            self.bus.write_i2c_block_data(self.addr, _DATA, self.buffer[i:i + _CHUNK])

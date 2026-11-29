#Bibliotecas utilizadas
import signal
import threading
import time
import Adafruit_DHT
import RPi.GPIO as gpio
from PIL import Image, ImageDraw, ImageFont
from oled import SSD1306

# Configuracoes do sensor DHT11 (pino de dados no GPIO 17)
pin = 17
sensor = Adafruit_DHT.DHT11

# Configuracoes do buzzer (numeracao BCM: GPIO 13 = pino fisico 33)
BUZZER_PIN = 13
# False = buzzer ativo (apita so com energia); True = buzzer passivo (precisa de frequencia)
BUZZER_PASSIVO = False
TOM_PASSIVO_HZ = 2000   # tom usado se o buzzer for passivo
DURACAO_BIP = 0.1       # duracao de cada bip, em segundos

# Botao que liga/desliga o buzzer (GPIO 26 = pino fisico 37)
# Ligacao: um lado no GPIO 26, o outro no GND (usa o pull-up interno)
BOTAO_PIN = 26

# Faixas de temperatura: (minimo, maximo, intervalo entre bips em segundos)
# Abaixo de 20 C nao apita; a partir de 40 C apita sem parar
FAIXAS = [
    (20, 25, 2.0),
    (25, 30, 1.0),
    (30, 35, 0.5),
    (35, 40, 0.2),
]
TEMP_CONTINUO = 40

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

#Inicializacao do buzzer
gpio.setmode(gpio.BCM)
gpio.setwarnings(False)
gpio.setup(BUZZER_PIN, gpio.OUT, initial=gpio.LOW)
if BUZZER_PASSIVO:
    pwm = gpio.PWM(BUZZER_PIN, TOM_PASSIVO_HZ)
    pwm.start(0)


def buzzer(ligado):
    if BUZZER_PASSIVO:
        pwm.ChangeDutyCycle(50 if ligado else 0)
    else:
        gpio.output(BUZZER_PIN, gpio.HIGH if ligado else gpio.LOW)


def intervalo_para(temp):
    # Retorna o intervalo entre bips para a temperatura,
    # 0 para apito continuo, ou None para silencio
    if temp >= TEMP_CONTINUO:
        return 0
    for minimo, maximo, intervalo in FAIXAS:
        if minimo <= temp < maximo:
            return intervalo
    return None


# Intervalo atual, atualizado pelo loop principal e lido pela thread do buzzer
intervalo_atual = None
parar = threading.Event()

# Buzzer comeca ligado; o botao alterna entre ligado e desligado
buzzer_ativo = True


def botao_pressionado(canal):
    global buzzer_ativo
    buzzer_ativo = not buzzer_ativo
    print("buzzer", "ligado" if buzzer_ativo else "desligado")


#Inicializacao do botao (bouncetime evita contar um aperto varias vezes)
gpio.setup(BOTAO_PIN, gpio.IN, pull_up_down=gpio.PUD_UP)
gpio.add_event_detect(BOTAO_PIN, gpio.FALLING, callback=botao_pressionado, bouncetime=300)


def loop_buzzer():
    # Roda em paralelo para o ritmo dos bips nao depender da leitura do sensor
    while not parar.is_set():
        intervalo = intervalo_atual
        if intervalo is None or not buzzer_ativo:
            buzzer(False)
            parar.wait(0.2)
        elif intervalo == 0:
            buzzer(True)
            parar.wait(0.2)
        else:
            buzzer(True)
            parar.wait(DURACAO_BIP)
            buzzer(False)
            parar.wait(intervalo)
    buzzer(False)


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


def ao_terminar(signum, frame):
    # O systemd para o servico com SIGTERM; trata igual ao Ctrl+C
    # para o buzzer nao ficar ligado
    raise KeyboardInterrupt


signal.signal(signal.SIGTERM, ao_terminar)

thread_buzzer = threading.Thread(target=loop_buzzer, daemon=True)
thread_buzzer.start()

try:
    while True:
        hum, temp = Adafruit_DHT.read_retry(sensor, pin)

        if hum is not None and temp is not None:
            print(temp)
            print(hum)
            intervalo_atual = intervalo_para(temp)
            mostrar([
                "Temp: {:.1f} C".format(temp),
                "Umid: {:.1f} %".format(hum),
            ])
        else:
            # Mantem o ritmo do buzzer da ultima leitura valida
            print("veio vazio, algum erro")
            mostrar(["Erro na leitura", "do sensor"])

        # O DHT11 nao deve ser lido mais de uma vez a cada ~1-2 segundos
        time.sleep(2)
except KeyboardInterrupt:
    print("---STOP----")
finally:
    # Desliga o buzzer, limpa o display e libera os pinos ao sair
    parar.set()
    thread_buzzer.join(timeout=1)
    buzzer(False)
    if BUZZER_PASSIVO:
        pwm.stop()
    gpio.cleanup([BUZZER_PIN, BOTAO_PIN])
    oled.fill(0)
    oled.show()

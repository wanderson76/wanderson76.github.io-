import os
import django
import serial
import time
import json

# Configuração do Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
from fazenda.models import DadosSensor, ComandoAtuador

# Tente identificar a porta. No Linux/Codespaces geralmente é /dev/ttyACM0 ou /dev/ttyUSB0
PORTA = '/dev/ttyACM0' 
BAUD = 115200 

def enviar_comando_lego(ser, comando_python):
    """Envia uma linha de comando MicroPython para o Hub LEGO"""
    full_command = f"{comando_python}\r\n"
    ser.write(full_command.encode())
    time.sleep(0.1)

try:
    ser = serial.Serial(PORTA, BAUD, timeout=1)
    print("🧱 Hub LEGO detectado! Inicializando sistema da Fazenda...")
    
    # Limpa o console do LEGO e prepara para comandos diretos
    ser.write(b'\x03') # Ctrl+C (Interrompe qualquer programa rodando no Hub)
    time.sleep(0.5)
    enviar_comando_lego(ser, "import hub, motor, sensor")

    while True:
        # --- 1. LER SENSORES DO LEGO (Simulando a Estação Meteorológica) ---
        # Vamos pedir ao LEGO para imprimir os valores e nós lemos aqui
        enviar_comando_lego(ser, "print(json.dumps({'dist': hub.port.C.device.get(), 'cor': hub.port.D.device.get()}))")
        
        linha = ser.readline().decode('utf-8').strip()
        if linha.startswith('{'):
            try:
                dados_lego = json.loads(linha)
                # Exemplo: Usando Sensor de Distância (Porta C) como Nível de Reservatório
                distancia = dados_lego.get('dist', [999])[0]
                # Exemplo: Usando Sensor de Cor (Porta D) para detectar Noite/Dia
                cor = dados_lego.get('cor', [0])[0]
                
                print(f"📊 LEGO -> Distância: {distancia}mm | Cor: {cor}")
            except: pass

        # --- 2. ATUAR NOS MOTORES (Comandos do Dashboard) ---
        comando = ComandoAtuador.objects.filter(executado=False).first()
        if comando:
            if comando.equipamento == 'MOTOR':
                # Motor Grande na Porta A (Ex: Moenda ou Roda d'água)
                vel = 50 if comando.valor else 0
                enviar_comando_lego(ser, f"hub.port.A.motor.run_at_speed({vel})")
            
            elif comando.equipamento == 'BOMBA':
                # Motor Médio na Porta B (Ex: Irrigação)
                vel = 100 if comando.valor else 0
                enviar_comando_lego(ser, f"hub.port.B.motor.run_at_speed({vel})")

            comando.executado = True
            comando.save()
            print(f"🚀 Comando LEGO executado: {comando.equipamento} -> {comando.valor}")

        time.sleep(1)

except Exception as e:
    print(f"❌ Erro: {e}. Verifique se o Hub está ligado e na porta correta.")
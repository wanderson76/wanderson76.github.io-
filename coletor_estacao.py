import os
import django
import serial
import time
import json
import random

# 1. Configuração do ambiente Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from fazenda.models import DadosSensor, ComandoAtuador

# 2. Configurações de Conexão
PORTA = '/dev/ttyACM0'  # Padrão para LEGO Hub no Linux/Ubuntu
BAUD = 115200          # Velocidade padrão do MicroPython no LEGO Hub
MODO_SIMULADO = False

def enviar_comando_lego(ser, comando_python):
    """Envia uma string MicroPython para o Hub LEGO"""
    if ser:
        full_command = f"{comando_python}\r\n"
        ser.write(full_command.encode())
        time.sleep(0.1)

# 3. Tentativa de Conexão com o Hardware
try:
    ser = serial.Serial(PORTA, BAUD, timeout=1)
    print(f"🧱 CONECTADO: Hub LEGO detectado em {PORTA}!")
    # Limpa o console do LEGO (Ctrl+C) e importa bibliotecas internas
    ser.write(b'\x03') 
    time.sleep(0.5)
    enviar_comando_lego(ser, "import hub, motor, sensor, json")
except Exception:
    ser = None
    MODO_SIMULADO = True
    print("🧪 MODO SIMULAÇÃO: Hub físico não detectado. Gerando telemetria virtual...")

# 4. Loop Principal (Worker)
try:
    while True:
        # --- PARTE A: LEITURA DE DADOS (LEGO -> DJANGO) ---
        if MODO_SIMULADO:
            # Simula valores baseados nos seus sensores (Força, Distância, Cor)
            distancia_silo = random.randint(50, 250) # mm
            pressao_sensor = random.uniform(0, 10)   # Força N
            cor_detectada = random.choice([1, 3, 5]) # ID de cores LEGO
            
            # Mapeia para o modelo de dados da Fazenda
            DadosSensor.objects.create(
                temperatura=random.uniform(22, 28),
                umidade_ar=random.uniform(50, 70),
                pressao=1013.0,
                umidade_solo=float(distancia_silo / 3), # Distância simulando umidade
                luminosidade=int(cor_detectada * 100),   # Cor simulando luz
                uv_index=random.uniform(0, 5),
                velocidade_vento=0,
                chuva_acumulada=0,
                tensao_solar=5.0
            )
            print(f"📡 [Simulado] Lendo LEGO: Distância {distancia_silo}mm | Cor {cor_detectada}")
        
        else:
            # Solicita telemetria real do Hub LEGO via JSON
            enviar_comando_lego(ser, "print(json.dumps({'d': hub.port.C.device.get(), 'f': hub.port.E.device.get()}))")
            linha = ser.readline().decode('utf-8').strip()
            
            if linha.startswith('{'):
                try:
                    dados = json.loads(linha)
                    # Salva no banco os dados reais do Hub
                    DadosSensor.objects.create(
                        temperatura=25.0, # Valor fixo ou vindo de outro sensor
                        umidade_ar=60.0,
                        pressao=1013.0,
                        umidade_solo=float(dados.get('d', [0])[0]), # Sensor de Distância
                        luminosidade=int(dados.get('f', [0])[0]),    # Sensor de Força
                        uv_index=0, velocidade_vento=0, chuva_acumulada=0, tensao_solar=5.0
                    )
                    print("✅ Dados reais do LEGO salvos!")
                except:
                    pass

        # --- PARTE B: ENVIO DE COMANDOS (DJANGO -> LEGO) ---
        # Busca o comando mais antigo que ainda não foi executado
        comando = ComandoAtuador.objects.filter(executado=False).first()
        
        if comando:
            msg_lego = ""
            if comando.equipamento == 'MOTOR':
                # Motor Grande na Porta A
                vel = 50 if comando.valor else 0
                msg_lego = f"hub.port.A.motor.run_at_speed({vel})"
            
            elif comando.equipamento == 'BOMBA':
                # Motor Médio na Porta B
                vel = 100 if comando.valor else 0
                msg_lego = f"hub.port.B.motor.run_at_speed({vel})"

            # Executa a ação
            if not MODO_SIMULADO:
                enviar_comando_lego(ser, msg_lego)
            
            print(f"🚀 Ação: {comando.equipamento} -> {'LIGAR' if comando.valor else 'DESLIGAR'}")
            
            # Marca como executado no Django
            comando.executado = True
            comando.save()

        # Intervalo de atualização (ajustável para a aula)
        time.sleep(2 if MODO_SIMULADO else 0.5)

except KeyboardInterrupt:
    print("\n🛑 Worker LEGO encerrado pelo professor.")
finally:
    if ser:
        ser.close()
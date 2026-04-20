import os
import django
import serial
import time

# --- 1. CONFIGURAÇÃO DO AMBIENTE DJANGO ---
# Isso permite que o script salve dados diretamente no seu banco de dados
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from fazenda.models import DadosSensor, ComandoAtuador

# --- 2. CONFIGURAÇÃO DO HARDWARE ---
PORTA_LEGO = '/dev/ttyACM0'  # Porta que validamos no seu Linux
BAUD_RATE = 115200

def inicializar_hub(conexao):
    """Prepara o Hub com as bibliotecas necessárias do SPIKE 3"""
    print("🧹 Resetando console do Hub...")
    conexao.write(b'\x03') # Ctrl+C para parar qualquer programa rodando
    time.sleep(1)
    conexao.write(b'\x03')
    time.sleep(0.5)
    
    print("📦 Carregando módulos (motor, port, color_sensor, light_matrix)...")
    conexao.write(b"import motor, port, color_sensor, hub\r\n")
    time.sleep(0.5)
    conexao.write(b"from hub import light_matrix\r\n")
    time.sleep(0.5)
    print("✅ Hub pronto para a ação!")

def rodar_coletor():
    try:
        ser = serial.Serial(PORTA_LEGO, BAUD_RATE, timeout=1)
        inicializar_hub(ser)
        
        print("\n🚀 Iniciando loop de monitoramento (Pressione Ctrl+C para parar)")
        
        while True:
            # --- A. LEITURA DE SENSORES (Telemetria) ---
            # Vamos ler a Cor/Reflexão na Porta D (Luminosidade da Fazenda)
            ser.write(b"print(color_sensor.reflection(port.D))\r\n")
            linha = ser.readline().decode('utf-8').strip()
            
            if linha.isdigit():
                valor_luz = int(linha)
                # Salva no Banco de Dados para aparecer no Dashboard
                DadosSensor.objects.create(
                    luminosidade=valor_luz,
                    temperatura=24.5, # Exemplo fixo enquanto a estação está off
                    umidade_ar=55.0
                )
                print(f"☀️ Sensor de Luz: {valor_luz}%")

            # --- B. EXECUÇÃO DE COMANDOS (Atuadores) ---
            # Busca comandos pendentes enviados pelo site (Dashboard)
            comando = ComandoAtuador.objects.filter(executado=False).first()
            
            if comando:
                if comando.equipamento == 'PORTOES':
                    if comando.valor == 'ABRIR':
                        print("🔓 Abrindo Portões (Motores F e B)...")
                        ser.write(b"motor.run(port.F, -500)\r\n")
                        ser.write(b"motor.run(port.B, 500)\r\n")
                        ser.write(b"light_matrix.write('OPEN')\r\n")
                    else:
                        print("🔒 Fechando Portões...")
                        ser.write(b"motor.stop(port.F)\r\n")
                        ser.write(b"motor.stop(port.B)\r\n")
                        ser.write(b"light_matrix.write('SAFE')\r\n")
                
                # Marca como executado para não repetir o comando
                comando.executado = True
                comando.save()

            time.sleep(1) # Espera 1 segundo para a próxima leitura

    except serial.SerialException:
        print("❌ ERRO: Hub desconectado ou porta ocupada. Verifique o cabo USB.")
    except KeyboardInterrupt:
        print("\n👋 Script encerrado pelo professor.")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()

if __name__ == "__main__":
    rodar_coletor()
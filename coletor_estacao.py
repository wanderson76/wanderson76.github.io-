import serial
import time

def iniciar_leitura():
    try:
        # Tenta conectar na USB que vimos no lsusb
        ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
        print("🛰️  Conectado à Estação da Fazenda...")
        
        while True:
            if ser.in_waiting > 0:
                linha = ser.readline().decode('utf-8').strip()
                # Exemplo de processamento: "T25.5|U60|P1013"
                print(f"📊 Dados Recebidos: {linha}")
                
                # Aqui futuramente enviaremos para o Django via API
            time.sleep(1)
    except Exception as e:
        print(f"❌ Erro: {e}. Verifique a conexão USB.")

if __name__ == "__main__":
    iniciar_leitura()
import serial
import time

PORTA = '/dev/ttyACM0' 

try:
    ser = serial.Serial(PORTA, 115200, timeout=1)
    print("🔌 Tentando comando de linha única...")
    
    # 1. Reset (Ctrl+C duas vezes para garantir)
    ser.write(b'\x03') 
    time.sleep(0.5)
    ser.write(b'\x03')
    time.sleep(0.5)
    
    # 2. Importa a biblioteca
    ser.write(b"from hub import light_matrix\r\n")
    time.sleep(0.2)
    
    # 3. Comando direto (sem async para testar a comunicação)
    # Algumas versões do firmware 3 permitem o write direto no REPL
    print("💡 Enviando sinal para o visor...")
    ser.write(b"light_matrix.write('OK')\r\n")
    
    time.sleep(1)
    ser.close()
    print("✅ Comando enviado. Olhe para o Hub.")

except Exception as e:
    print(f"❌ Erro: {e}")
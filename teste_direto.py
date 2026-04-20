import serial
import time

PORTA = '/dev/ttyACM1' 

try:
    ser = serial.Serial(PORTA, 115200, timeout=1)
    print("⚡ Enviando comando para Firmware SPIKE 3...")
    
    # 1. Interrompe qualquer loop atual
    ser.write(b'\x03') 
    time.sleep(0.5)
    
    # 2. Comando direto para girar sem precisar de um arquivo 'async'
    # Vamos usar o modo de potência direta que costuma ignorar o runloop
    print("⚙️ Girando Motor Grande na Porta A...")
    
    # Comando para o firmware 3: importar e executar
    comandos = [
        b"import motor\r\n",
        b"motor.run_for_degrees('A', 360, 500)\r\n" # Porta, Graus, Velocidade
    ]
    
    for cmd in comandos:
        ser.write(cmd)
        time.sleep(0.2)
    
    time.sleep(2)
    ser.close()
    print("✅ Se o motor estiver na porta A, ele deve ter girado!")

except Exception as e:
    print(f"❌ Erro: {e}")
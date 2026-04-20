import serial
import time

# Tente trocar para /dev/ttyACM1 se o 0 não responder
PORTA = '/dev/ttyACM0' 

try:
    ser = serial.Serial(PORTA, 115200, timeout=1)
    print(f"✅ Porta {PORTA} aberta!")
    
    # Comando para o LEGO Hub girar o motor na Porta A por 2 segundos
    print("🚀 Enviando comando para o motor...")
    ser.write(b'\x03') # Para qualquer script rodando
    time.sleep(0.5)
    ser.write(b"import hub\r\n")
    ser.write(b"hub.port.A.motor.run_for_degrees(360, 50)\r\n")
    
    time.sleep(2)
    ser.close()
    print("👍 Teste concluído!")
except Exception as e:
    print(f"❌ Falha no teste: {e}")
import serial
import time

PORTA = '/dev/ttyACM1' # Se não funcionar, tente /dev/ttyACM1

try:
    # 1. Abrir conexão
    ser = serial.Serial(PORTA, 115200, timeout=1)
    print(f"✅ Conectado na porta {PORTA}")

    # 2. "Acordar" o Hub (Envia Ctrl+C e depois Enter)
    print("redefinindo console do Hub...")
    ser.write(b'\x03') 
    time.sleep(0.5)
    ser.write(b'\r\n')
    time.sleep(0.5)

    # 3. Importar bibliotecas
    print("Importando bibliotecas no Hub...")
    ser.write(b"import hub\r\n")
    time.sleep(0.5)

    # 4. Testar Motores em loop
    # Vamos tentar girar qualquer motor nas portas A, B ou E
    portas = ['A', 'B', 'E']
    for p in portas:
        print(f" tentando girar motor na Porta {p}...")
        comando = f"hub.port.{p}.motor.run_for_degrees(360, 50)\r\n"
        ser.write(comando.encode())
        time.sleep(1) # Espera o motor agir

    ser.close()
    print("🏁 Fim do teste de diagnóstico.")

except Exception as e:
    print(f"❌ Erro físico: {e}")
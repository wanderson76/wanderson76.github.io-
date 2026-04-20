import serial
import time

PORTA = '/dev/ttyACM0' # Tente /dev/ttyACM1 se este falhar

try:
    ser = serial.Serial(PORTA, 115200, timeout=1)
    print(f"✅ Abrindo comunicação com o Hub em {PORTA}...")
    
    # 1. Limpa o ambiente
    ser.write(b'\x03') 
    time.sleep(0.5)
    ser.write(b'import hub, utime\r\n')
    time.sleep(0.5)

    # 2. Teste de SOM (Se o Python estiver falando com o LEGO, ele vai apitar)
    print("🔔 Testando Som...")
    ser.write(b'hub.speaker.beep(600, 200)\r\n')
    time.sleep(0.5)

    # 3. Teste de MATRIZ DE LED (Vai mostrar um coração)
    print("❤️ Mostrando ícone no Hub...")
    ser.write(b"hub.display.show(hub.Image.HEART)\r\n")
    time.sleep(1)

    # 4. Teste de MOTOR (Girar o Motor Grande na Porta A)
    # Nota: Em algumas versões o comando é hub.port.A.motor.run_for_degrees
    print("⚙️ Girando Motor Grande (Porta A)...")
    ser.write(b"hub.port.A.motor.run_for_degrees(360, 50)\r\n")
    
    time.sleep(2)
    ser.close()
    print("🏁 Teste finalizado.")

except Exception as e:
    print(f"❌ Erro: {e}")
import os
import django
import random
import time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
from fazenda.models import DadosSensor

print("🧪 Iniciando Simulação de Dados da Fazenda...")

while True:
    dado = DadosSensor.objects.create(
        temperatura=random.uniform(20, 35),
        umidade_ar=random.uniform(40, 80),
        pressao=1013.0,
        umidade_solo=random.uniform(10, 90),
        luminosidade=random.randint(100, 900),
        uv_index=random.uniform(0, 11),
        velocidade_vento=random.uniform(0, 50),
        chuva_acumulada=random.uniform(0, 5),
        tensao_solar=random.uniform(4.5, 5.5)
    )
    print(f"💾 Simulação salva: {dado.temperatura:.1f}°C na Estufa")
    time.sleep(5)
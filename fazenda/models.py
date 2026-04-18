from django.db import models

class DadosSensor(models.Model):
    # Clima e Ambiente
    temperatura = models.FloatField(verbose_name="Temperatura ºC")
    umidade_ar = models.FloatField(verbose_name="Umidade do Ar %")
    pressao = models.FloatField(verbose_name="Pressão Atm")
    
    # Solo e Plantação
    umidade_solo = models.FloatField(verbose_name="Umidade do Solo %")
    luminosidade = models.IntegerField(verbose_name="Luminosidade (LDR)")
    uv_index = models.FloatField(verbose_name="Índice UV")
    
    # Vento e Chuva (Anemômetro e Pluviômetro)
    velocidade_vento = models.FloatField(default=0.0)
    chuva_acumulada = models.FloatField(default=0.0)
    
    # Energia Renovável (Placas Solares)
    tensao_solar = models.FloatField(verbose_name="Tensão Placa (V)")
    
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Leitura {self.timestamp.strftime('%d/%m %H:%M')}"

class Alerta(models.Model):
    NIVEL = [('INFO', 'Info'), ('WARN', 'Aviso'), ('CRIT', 'Crítico')]
    mensagem = models.CharField(max_length=200)
    nivel = models.CharField(max_length=4, choices=NIVEL)
    data = models.DateTimeField(auto_now_add=True)


class ComandoAtuador(models.Model):
    EQUIPAMENTO_CHOICES = [
        ('MOTOR', 'Motor da Placa Solar'),
        ('BOMBA', 'Bomba de Irrigação'),
        ('ALERTA', 'Sirene de Alerta'),
    ]
    equipamento = models.CharField(max_length=10, choices=EQUIPAMENTO_CHOICES)
    valor = models.BooleanField(default=False) # True = Ligar, False = Desligar
    executado = models.BooleanField(default=False) # O Script USB marcará como True ao enviar
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        status = "Ligar" if self.valor else "Desligar"
        return f"{status} {self.equipamento} em {self.timestamp}"
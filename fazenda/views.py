import json
from django.shortcuts import render
from .models import DadosSensor, Alerta
from django.http import JsonResponse

def dashboard_fazenda(request):
    # Pegamos as últimas 20 leituras para o gráfico
    historico = DadosSensor.objects.all().order_by('-timestamp')[:20][::-1]
    ultima_leitura = historico[-1] if historico else None
    
    # Preparando dados para o JavaScript (JSON)
    labels = [leitura.timestamp.strftime('%H:%M') for leitura in historico]
    temperaturas = [leitura.temperatura for leitura in historico]
    umidades_solo = [leitura.umidade_solo for leitura in historico]

    context = {
        'leitura': ultima_leitura,
        'labels': json.dumps(labels),
        'temperaturas': json.dumps(temperaturas),
        'umidades_solo': json.dumps(umidades_solo),
        'status': "Operação Normal", # Você pode manter sua lógica de alertas aqui
        'cor': "success",
    }
    return render(request, 'fazenda/dashboard.html', context)


def disparar_alerta(request):
    # Aqui criamos um registro de Alerta no Banco
    Alerta.objects.create(mensagem="Alerta sonoro acionado manualmente!", nivel="WARN")
    
    # Se o coletor_dados.py estiver rodando, ele pode ler este último alerta
    # e enviar o comando 'A' via USB para o ESP32.
    return JsonResponse({'status': 'Alerta disparado!'})


def controle_atuador(request, equipamento, valor):
    bool_valor = True if valor.lower() == 'true' else False
    ComandoAtuador.objects.create(equipamento=equipamento, valor=bool_valor)
    return JsonResponse({'status': 'OK'})
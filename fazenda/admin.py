from django.contrib import admin
from .models import DadosSensor, Alerta

@admin.register(DadosSensor)
class DadosSensorAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'temperatura', 'umidade_solo', 'tensao_solar')
    list_filter = ('timestamp',)

admin.site.register(Alerta)
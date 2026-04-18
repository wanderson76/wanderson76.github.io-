#!/bin/bash
echo "🚀 Iniciando instalação da Smart Farm..."
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
echo "✅ Ambiente configurado com sucesso!"
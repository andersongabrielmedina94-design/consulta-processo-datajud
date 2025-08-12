from flask import Flask, request, render_template_string
import requests
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("DATAJUD_API_KEY")

app = Flask(__name__)

HTML_FORM = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Consulta de Processo - TRF2</title>
</head>
<body>
    <h1>Consulta de Processo na Justiça Federal - TRF2</h1>
    <form method="get" action="/consulta">
        <label>Número do processo:</label>
        <input type="text" name="numeroProcesso" placeholder="5081282-29.2025.4.02.5101" required>
        <button type="submit">Consultar</button>
    </form>
    {% if processo %}
        <h2>Resultado</h2>
        <p><b>Número:</b> {{ processo.get('numeroProcesso') }}</p>
        <p><b>Tribunal:</b> {{ processo.get('tribunal') }}</p>
        <p><b>Classe:</b> {{ processo.get('classe', {}).get('nome') }}</p>
        <p><b>Órgão Julgador:</b> {{ processo.get('orgaoJulgador', {}).get('nome') }}</p>
        <p><b>Data de Ajuizamento:</b> {{ processo.get('dataAjuizamento') }}</p>
        <h3>Movimentações</h3>
        <ul>
        {% for mov in processo.get('movimentos', []) %}
            <li>{{ mov.get('dataHora') }} - {{ mov.get('nome') }}</li>
        {% endfor %}
        </ul>
    {% elif erro %}
        <p style="color:red;">{{ erro }}</p>
    {% endif %}
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_FORM)

@app.route("/consulta")
def consulta():
    numero = request.args.get("numeroProcesso", "").strip()
    if not numero:
        return render_template_string(HTML_FORM, erro="Informe o número do processo.")

    numero_limpo = ''.join([c for c in numero if c.isdigit()])

    url = "https://api-publica.datajud.cnj.jus.br/api_publica_trf2/_search"
    headers = {
        "Authorization": f"APIKey {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "query": {
            "match": {
                "numeroProcesso": numero_limpo
            }
        }
    }

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        hits = data.get("hits", {}).get("hits", [])
        if not hits:
            return render_template_string(HTML_FORM, erro="Processo não encontrado.")

        processo = hits[0].get("_source", {})
        return render_template_string(HTML_FORM, processo=processo)
    except Exception as e:
        return render_template_string(HTML_FORM, erro=f"Erro ao consultar: {e}")

if __name__ == "__main__":
    app.run(debug=True)
import streamlit as st
import requests
import json

# Título do aplicativo
st.title("Entrevista SBMN Mediadas por Gemini")

# Prompt principal para orientar o Gemini
PROMPT_SBMN = """
Você é um Analista de Processos SBMN que conduz entrevistas objetivas para capturar dependências e restrições entre tarefas.
Você deve formular perguntas objetivas e só pedir esclarecimento (pergunta discursiva) se houver contradição ou conflito nas respostas.
"""

# Chave da API Gemini (configure via Streamlit Secrets)
API_KEY = st.secrets["GOOGLE_GEMINI_API_KEY"]
API_URL = "https://generativelanguage.googleapis.com/v1beta1/models/gemini-pro:generateContent"

# Função para chamar o Gemini
def perguntar_ao_gemini(mensagem, contexto):
    headers = {
        "Content-Type": "application/json",
        # Gemini usa a chave diretamente como parâmetro na URL, não como "Authorization"
    }

    # Gemini espera um campo "contents" como lista de mensagens
    body = {
        "contents": [
            {"role": "user", "parts": [{"text": contexto}]},
            {"role": "user", "parts": [{"text": mensagem}]}
        ]
    }

    url_com_chave = f"{API_URL}?key={API_KEY}"
    response = requests.post(url_com_chave, headers=headers, data=json.dumps(body))
    if response.status_code == 200:
        resposta_json = response.json()
        try:
            return resposta_json["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            return "A resposta do Gemini veio em formato inesperado."
    else:
        return f"Erro na chamada API Gemini: {response.status_code} {response.text}"

# --- Interface de perguntas objetivas ---
st.header("Responda às perguntas objetivas:")

resposta_a = st.radio("A tarefa A ocorre antes da tarefa B?", ["Sim", "Não"])
resposta_b = st.radio("A tarefa B depende estritamente da tarefa A?", ["Sim", "Não"])
resposta_c = st.radio("As tarefas A e B são mutuamente exclusivas?", ["Sim", "Não"])
resposta_d = st.radio("Pode ocorrer apenas A, apenas B, ou ambos?", ["Apenas A", "Apenas B", "Ambos"])

# Exibe as respostas dadas
st.subheader("Suas respostas:")
st.write(f"1. Tarefa A antes da B: {resposta_a}")
st.write(f"2. Dependência estrita B->A: {resposta_b}")
st.write(f"3. A e B são exclusivas: {resposta_c}")
st.write(f"4. Ocorrência: {resposta_d}")

# Detecção de conflito simples para exemplo
conflito_detectado = False
motivo_conflito = ""

if resposta_a == "Não" and resposta_b == "Sim":
    conflito_detectado = True
    motivo_conflito = ("Há uma contradição: você marcou que A NÃO ocorre antes de B, "
                       "mas que B depende estritamente de A.")

if resposta_c == "Sim" and resposta_d == "Ambos":
    conflito_detectado = True
    motivo_conflito = ("Há uma contradição: marcou que A e B são mutuamente exclusivos, "
                       "mas também que ambos podem ocorrer juntos.")

# Se há conflito, peça esclarecimento ao Gemini
if conflito_detectado:
    st.warning(f"Conflito detectado: {motivo_conflito}")
    pergunta_llm = f"Explique brevemente o conflito: {motivo_conflito}. Que pergunta de esclarecimento objetiva eu devo fazer ao especialista?"
    btn = st.button("Gerar pergunta de esclarecimento com Gemini")
    if btn:
        resposta_llm = perguntar_ao_gemini(pergunta_llm, PROMPT_SBMN)
        st.write("Pergunta de esclarecimento sugerida pelo Gemini:")
        st.write(resposta_llm)
else:
    st.success("Nenhum conflito detectado nas respostas.")

# Finalização
st.markdown("---")
st.caption("App SBMN + Gemini para entrevistas de processos de negócio. Versão inicial.")

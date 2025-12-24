import sounddevice as sd
import numpy as np
import queue
import tempfile
import os
import json
from datetime import datetime
from scipy.io.wavfile import write
from faster_whisper import WhisperModel

# =============================
# CONFIGURAÇÕES
# =============================
SAMPLE_RATE = 16000        # Whisper espera 16kHz
CHANNELS = 1               # mono
CHUNK_DURATION = 3         # segundos (latência ~3s)
JSON_PATH = "transcricao.json"  # Arquivo de saída
MAX_HISTORICO = 50         # Número máximo de entradas no histórico
USAR_GPU = True            # True para usar GPU (CUDA), False para CPU

# =============================
# MODELO WHISPER
# =============================
model = WhisperModel(
    "medium",
    device="cuda" if USAR_GPU else "cpu",
    compute_type="int8_float16" if USAR_GPU else "int8"
)

audio_queue = queue.Queue()

# =============================
# CALLBACK DO MICROFONE
# =============================
def audio_callback(indata, frames, time, status):
    if status:
        print(status)
    audio_queue.put(indata.copy())

# =============================
# SELEÇÃO DE MICROFONE
# =============================
def selecionar_microfone():
    print("\nDispositivos de áudio disponíveis:")
    print(sd.query_devices())
    
    while True:
        try:
            device_id = input("\nDigite o ID do microfone desejado (ou Enter para usar o padrão): ").strip()
            if device_id == "":
                return None  # Usa o dispositivo padrão
            device_id = int(device_id)
            # Verifica se o ID é válido
            device_info = sd.query_devices(device_id)
            if device_info['max_input_channels'] > 0:
                print(f"Microfone selecionado: {device_info['name']}")
                return device_id
            else:
                print("Este dispositivo não possui entrada de áudio. Tente outro.")
        except (ValueError, IndexError):
            print("ID inválido. Tente novamente.")
        except Exception as e:
            print(f"Erro: {e}")


# =============================
# CAMADA 1: TRANSCRIÇÃO
# =============================
def transcrever_audio(wav_path: str) -> str:
    segments, info = model.transcribe(wav_path, language="pt")
    texto_completo = ""
    for segment in segments:
        texto_completo += segment.text.strip() + " "
    return texto_completo.strip()

# =============================
# CAMADA 2: PIPELINE DE PÓS-PROCESSAMENTO
# =============================
def etapa_limpeza_basica(texto: str) -> str:
    texto = " ".join(texto.split())
    return texto

def etapa_normalizacao_libras(texto: str) -> str:
    # Placeholder para futuras regras de normalização
    # Exemplo: converter termos técnicos, simplificar estruturas, etc.
    return texto


def processar_texto(texto: str) -> str:
    texto = etapa_limpeza_basica(texto)
    texto = etapa_normalizacao_libras(texto)    
    return texto

# =============================
# CAMADA 3: SERIALIZAÇÃO JSON
# =============================
def atualizar_json(texto_processado: str, caminho_json: str):
    timestamp_atual = datetime.now().isoformat()
    
    # Carrega JSON existente ou cria estrutura inicial
    if os.path.exists(caminho_json):
        try:
            with open(caminho_json, 'r', encoding='utf-8') as f:
                dados = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            dados = {"ultimo_texto": "", "timestamp": "", "historico": []}
    else:
        dados = {"ultimo_texto": "", "timestamp": "", "historico": []}
    
    # Evita duplicação de texto idêntico consecutivo
    ultimo = dados.get("ultimo_texto", "").strip().lower()
    if texto_processado.strip().lower() == ultimo:
        return  # Ignora texto repetido
    
    # Atualiza campos
    dados["ultimo_texto"] = texto_processado
    dados["timestamp"] = timestamp_atual
    
    # Adiciona ao histórico
    dados["historico"].append({
        "texto": texto_processado,
        "timestamp": timestamp_atual
    })
    
    # Limita tamanho do histórico
    dados["historico"] = dados["historico"][-MAX_HISTORICO:]
    
    # Escrita segura (sobrescreve o arquivo)
    with open(caminho_json, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

def main():
    device_id = selecionar_microfone()
    print("\nIniciando captura de áudio (Ctrl+C para parar)...")
    print(f"JSON será salvo em: {os.path.abspath(JSON_PATH)}\n")

    with sd.InputStream(
        device=device_id,
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        callback=audio_callback
    ):
        buffer = np.empty((0, CHANNELS), dtype=np.float32)

        while True:
            data = audio_queue.get()
            buffer = np.vstack((buffer, data))

            if len(buffer) >= SAMPLE_RATE * CHUNK_DURATION:
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                    write(tmp.name, SAMPLE_RATE, buffer)
                    wav_path = tmp.name

                buffer = np.empty((0, CHANNELS), dtype=np.float32)
                texto_bruto = transcrever_audio(wav_path)
                
                if texto_bruto:
                    texto_processado = processar_texto(texto_bruto)
                    atualizar_json(texto_processado, JSON_PATH)
                    print(f"{texto_processado}")

                os.remove(wav_path)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nEncerrado pelo usuário.")
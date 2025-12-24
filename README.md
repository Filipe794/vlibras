## Tecnologias Utilizadas

- **Python 3.10+**: por conta da compatibilidade com CUDA
- **faster-whisper**: Transcrição via Whisper otimizado
- **sounddevice**: Captura de áudio do microfone
- **numpy**: Processamento de arrays de áudio
- **scipy**: Escrita de arquivos WAV
- **VLibras**: Widget de tradução para Libras (JavaScript)

## Componentes Modulares

### Camada de Transcrição

**Função:** `transcrever_audio(wav_path: str) -> str`

- **Responsabilidade:** Converter áudio em texto bruto via faster-whisper
- **Entrada:** Arquivo WAV temporário
- **Saída:** String com texto transcrito

### Pipeline de Pós-Processamento

**Função principal:** `processar_texto(texto: str) -> str`

**Etapas modulares:**

#### `etapa_limpeza_basica(texto: str) -> str`
- Remove espaços múltiplos
- Normaliza pontuação básica

#### `etapa_normalizacao_libras(texto: str) -> str`
- Placeholder para futuras implementações

### Camada de Serialização

**Função:** `atualizar_json(texto_processado: str, caminho_json: str)`

- **Responsabilidade:** Persistir transcrições em formato JSON
- **Estratégia:** Sobrescrita completa do arquivo a cada atualização
- **Estrutura do JSON:**

```json
{
  "ultimo_texto": "Texto mais recente processado",
  "timestamp": "2025-12-23T10:30:45.123456",
  "historico": [
    {
      "texto": "Transcrição anterior 1",
      "timestamp": "2025-12-23T10:30:42.000000"
    },
    {
      "texto": "Transcrição anterior 2",
      "timestamp": "2025-12-23T10:30:45.123456"
    }
  ]
}
```

## Como Usar

### Passo 1: Executar o Backend

```bash
python main.py
```

1. Escolha o microfone desejado (lista aparecerá no terminal)
2. O script começará a transcrever continuamente
3. O arquivo `transcricao.json` será atualizado automaticamente

### Passo 2: Abrir a Interface Web

1. Abrir `exemplo_vlibras.html` com o Live Server
2. A transcrição aparecerá em tempo real
3. O histórico das últimas 10 transcrições será exibido
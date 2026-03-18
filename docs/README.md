# piper-reader v2

Lettore di file di testo con sintesi vocale locale via **piper-tts**, **pygame** e **PySide6**.

## Requisiti

| Dipendenza     | Versione minima |
|----------------|----------------|
| Python         | 3.11+           |
| piper-tts      | 1.2.0+          |
| pygame         | 2.5.0+          |
| PySide6        | 6.6.0+          |

## Installazione

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -e .
```

## Utilizzo

```bash
python main.py
python main.py -i articolo.txt -m /modelli/it_IT-riccardo-x_low.onnx -d
```

| Flag | Default | Descrizione |
|------|---------|-------------|
| `-i` | `testo.txt` | File di testo da leggere |
| `-m` | `it_IT-riccardo-x_low.onnx` | Percorso modello `.onnx` |
| `-d` | off | Log verbosi |

## Struttura

```
piper_reader/
├── src/piper_reader/
│   ├── __init__.py
│   ├── utils.py       ← @log_call, @threaded, setup_logging
│   ├── tts.py         ← TTSEngine
│   ├── player.py      ← AudioPlayer
│   └── gui.py         ← LettoreGUI (PySide6)
├── tests/
├── docs/README.md
├── main.py
└── pyproject.toml
```

## Test

```bash
pip install pytest
pytest -v
```

## Bug corretti

**`AudioChunk` / `Bad WAV file`** — entrambi risolti usando l'API corretta di piper:
`voice.synthesize(text, wav_file)` invece di iterare i chunk manualmente.

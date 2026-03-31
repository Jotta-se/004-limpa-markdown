import os
from pathlib import Path

# Definições de Caminhos/Pastas
BASE_TARGET_DIR = Path(r"C:\Users\Jotta\Documents\000 - Acervo de Livros\Markdown\Preparados para RAG")
CONFLICTS_DIR = Path(r"C:\Users\Jotta\Documents\000 - Acervo de Livros\Markdown\Conflitos")

# Garantir que as pastas de destino existam
BASE_TARGET_DIR.mkdir(parents=True, exist_ok=True)
CONFLICTS_DIR.mkdir(parents=True, exist_ok=True)

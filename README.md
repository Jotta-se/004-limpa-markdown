# 📚 Limpa Markdown Orchestrator

Ferramenta inteligente para inventário, deduplicação e higienização de arquivos Markdown, otimizada para acervos de livros e pipelines de RAG (Retrieval-Augmented Generation).

## ✨ Funcionalidades

- **Inventário Inteligente:** Identifica arquivos duplicados por nome e tamanho exato.
- **Resolução de Conflitos:** Versões diferentes com o mesmo nome são movidas para uma pasta de quarentena para revisão manual.
- **Higienização RAG (Best Practices):**
  - Conversão universal para **UTF-8**.
  - Remoção de caracteres invisíveis (Nulos, Zero-Width).
  - Limpeza de tags HTML residuais.
  - Normalização de quebras de linha e redução de espaços em branco excessivos.
- **Filtro de Livros (AI):** Usa um método híbrido (Heurísticas + LLM `qwen2.5:14b` via Ollama) para garantir que apenas livros entrem no acervo final.

## 🚀 Como Usar

### Pré-requisitos
- [UV](https://github.com/astral-sh/uv) instalado.
- [Ollama](https://ollama.ai/) rodando com o modelo `qwen2.5:14b` (apenas se for usar o filtro de IA).

### Execução
Para iniciar o pipeline no modo interativo:
```bash
uv run busca_acervo_limpo.py
```

Para rodar via linha de comando especificando a origem e o filtro de IA:
```bash
uv run busca_acervo_limpo.py --origem "C:\Caminho\Dos\Livros" --filter
```

## 📂 Estrutura do Projeto

- `busca_acervo_limpo.py`: Orquestrador principal e CLI.
- `core/`: Lógica de inventário e configurações de caminhos.
- `plugins/`: Processadores de texto e classificadores de conteúdo.

## 🛠️ Tecnologias
- Python 3.12+
- [UV](https://github.com/astral-sh/uv) para gestão de pacotes.
- [Rich](https://github.com/Textualize/rich) para interface de terminal.
- [Ollama](https://ollama.ai/) para inteligência artificial local.

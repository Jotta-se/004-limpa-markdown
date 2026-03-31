import re
import ollama
from pathlib import Path
from rich.console import Console

console = Console()

class BookClassifier:
    """
    Classificador híbrido para identificar se um arquivo Markdown é um livro.
    Usa Heurísticas (rápido) e LLM (preciso) via Ollama.
    """
    
    def __init__(self, model="qwen2.5:14b"):
        self.model = model
        # Marcadores comuns de livros (case-insensitive)
        self.markers = [
            r'^#+\s+(Sumário|Índice|Conteúdo)',
            r'^#+\s+Capítulo\s+\d+',
            r'^#+\s+Prefácio',
            r'^#+\s+Introdução',
            r'^#+\s+Posfácio',
            r'^#+\s+Bibliografia',
            r'^#+\s+Glossário',
            r'ISBN\s*:\s*[\d-]{10,}',
            r'Copyright\s*©',
            r'^---\s*$.*?author\s*:\s*.*?---' # YAML Frontmatter com author
        ]

    def _heuristic_check(self, text: str) -> bool:
        """
        Primeira camada: Verifica se o texto possui marcadores estruturais óbvios de livro.
        """
        found_markers = 0
        for pattern in self.markers:
            if re.search(pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL):
                found_markers += 1
        
        # Se encontrar 2 ou mais marcadores fortes, consideramos um livro
        return found_markers >= 2

    def is_book(self, file_path: Path) -> bool:
        """
        Determina se o arquivo é um livro usando o método híbrido.
        """
        try:
            # Lemos os primeiros 50KB para análise (suficiente para sumário/prefácio)
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                head_text = f.read(50000)
            
            # 1. Heurística
            if self._heuristic_check(head_text):
                return True
            
            # 2. LLM (Fallback)
            # Se a heurística falhou, pedimos ao LLM para analisar uma amostra menor (2000 chars)
            sample = head_text[:4000]
            
            prompt = (
                "Você é um bibliotecário especialista em classificação de acervos digitais. "
                "Analise o fragmento de texto abaixo e determine se ele faz parte de um LIVRO "
                "(ficção, não-ficção, técnico ou didático) ou se é apenas um DOCUMENTO avulso "
                "(artigo de blog, documentação técnica solta, readme de projeto ou rascunho).\n\n"
                f"TEXTO: \"\"\"\n{sample}\n\"\"\"\n\n"
                "Responda apenas com 'LIVRO' ou 'OUTRO'."
            )
            
            response = ollama.generate(model=self.model, prompt=prompt)
            result = response['response'].strip().upper()
            
            return "LIVRO" in result
            
        except Exception as e:
            # Em caso de erro (ex: Ollama indisponível), falhamos para True para não perder dados importantes
            console.print(f"[bold red]Erro na classificação do arquivo {file_path.name}: {e}[/bold red]")
            return True

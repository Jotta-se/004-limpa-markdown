import re
from pathlib import Path
from .base_processor import BaseProcessor

class MarkdownProcessor(BaseProcessor):
    def process(self, source_path: Path, target_dir: Path) -> Path:
        """
        Executa a sequência de melhores práticas de mercado para higienização 
        de Markdown focado em vetorização RAG em pipelines de NLP avançado.
        """
        # 1. ENCODING DEFAULT UTF-8 FORÇADO
        # Tenta ler forçando utf-8. Se der erro (ex: Windows Latin-1), substitui graciosamente.
        try:
            content = source_path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            content = source_path.read_bytes().decode("utf-8", errors="ignore")

        # RAG Best Practices Clean-up

        # 2. REMOÇÃO DE CARACTERES NULOS/INVISÍVEIS (Zero-Width e Controle)
        # O LLM tende a gerar Embeddings erráticos gerando "alucinações" pela presença desses tokens embutidos invisíveis
        content = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b\u200c\u200d\u200e\u200f]', '', content)

        # 3. LIMPEZA DE TAGS HTML SOLTAS (Opcional, focado em artefatos deixados por scrapers)
        # Scripts ou css style soltos num .md causam grande ruído semântico.
        content = re.sub(r'<(script|style|iframe|object|embed)[^>]*>.*?</\1>', '', content, flags=re.DOTALL | re.IGNORECASE)
        # Limpar layout visual puramente ruído HTML que às vezes sobrevivem à conversão para markdown
        content = re.sub(r'</?(div|span|br|hr|table|tbody|thead|tr|td|th)[^>]*>', '', content, flags=re.IGNORECASE)

        # 4. NORMALIZAÇÃO DE QUEBRA DE LINHA DE S.O.
        # RAG parsers preferem o padrão absoluto do `LF` (Line Feed) \n, desfazendo retornos de Windows CRLF \r\n.
        content = content.replace('\r\n', '\n').replace('\r', '\n')

        # 5. REMOÇÃO DE BLOCOS OCOS (Espaços Vazios Prolongados)
        # Seq. de linhas em branco reduzem a densidade de informação dos text chunkers (LangChain/LLamaIndex).
        # Normalizamos limite de até 2 pulos contíguos no máximo.
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        # 6. TRIMMING TRAILING WHITESPACES
        # Expurgo final de tabs/espaços estúpidos no final de sentenças isoladas.
        content = re.sub(r'[ \t]+$', '', content, flags=re.MULTILINE)
        
        # --- DESTINO GRAVADO! ---
        target_path = target_dir / source_path.name
        
        # Sempre regravar EXPLICITAMENTE EM UTF-8
        target_path.write_text(content, encoding="utf-8")
        
        return target_path

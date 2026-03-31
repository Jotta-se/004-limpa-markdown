from abc import ABC, abstractmethod
from pathlib import Path

class BaseProcessor(ABC):
    """
    Classe Abstrata Base para processadores de arquivos.
    Permite futuras extensões para lidar com formatos além de .md (como .txt, .pdf, etc).
    """
    
    @abstractmethod
    def process(self, source_path: Path, target_dir: Path) -> Path:
        """
        Processa um único arquivo e salva a versão limpa no diretório alvo.
        Retorna o caminho `Path` gerado para o arquivo de saída.
        """
        pass

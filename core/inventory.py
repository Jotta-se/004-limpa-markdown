import shutil
from pathlib import Path
from collections import defaultdict
from core.config import CONFLICTS_DIR
import uuid

def inventory_and_deduplicate(source_dir: Path):
    """
    Varre o diretório de origem em busca de arquivos .md.
    Avalia duplicidades por Nome e Tamanho.
    Retorna uma lista de caminhos válidos (Path) a serem processados e
    dicionários contendo as estatísticas da execução.
    """
    file_registry = defaultdict(list)
    stats = {
        "total_encontrado": 0,
        "ignorados_duplicatas_exatas": 0,
        "conflitos_enviados_quarentena": 0,
        "validos_para_processar": 0
    }
    
    # Coletar todos os arquivos .md recursivamente
    for filepath in source_dir.rglob("*.md"):
        if filepath.is_file():
            size = filepath.stat().st_size
            file_registry[filepath.name].append({'path': filepath, 'size': size})
            stats["total_encontrado"] += 1
            
    valid_files_to_process = []
    
    for filename, entries in file_registry.items():
        if len(entries) == 1:
            valid_files_to_process.append(entries[0]['path'])
        else:
            # Temos o mesmo nome do arquivo em dois ou mais caminhos diferentes.
            # Agrupamos por tamanho exato em bytes.
            size_map = defaultdict(list)
            for entry in entries:
                size_map[entry['size']].append(entry['path'])
                
            if len(size_map) == 1:
                # Mesmo nome e mesmo tamanho exato em todos os arquivos!
                # Desprezamos as cópias e processamos apenas a primeira ocorrência.
                first_path = list(size_map.values())[0][0]
                valid_files_to_process.append(first_path)
                stats["ignorados_duplicatas_exatas"] += len(entries) - 1
            else:
                # Mesmo nome, mas tamanhos DIFERENTES.
                # Conflito detectado: Exige ação/revisão manual.
                # Movemos TODOS esses para a pasta de "Conflitos", abortando o seu processamento final.
                for size, paths in size_map.items():
                    for path in paths:
                        # Proteção UID curta no sufixo para caso dois conflitos venham do mesmo size (muito difícil mas possível)
                        # ou para agrupar diferentes em um só repositório plano.
                        uid = uuid.uuid4().hex[:6]
                        conflict_dest = CONFLICTS_DIR / f"{path.stem}_{size}bytes_{uid}{path.suffix}"
                        shutil.copy2(path, conflict_dest)
                        stats["conflitos_enviados_quarentena"] += 1
                
    stats["validos_para_processar"] = len(valid_files_to_process)
    return valid_files_to_process, stats

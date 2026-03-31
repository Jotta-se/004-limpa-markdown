import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
import questionary
import argparse

from core.inventory import inventory_and_deduplicate
from core.config import BASE_TARGET_DIR, CONFLICTS_DIR
from plugins.md_processor import MarkdownProcessor
from plugins.book_classifier import BookClassifier

console = Console()

def run_pipeline(source_dir: Path, filter_books: bool = False):
    console.print(Panel(f"[bold cyan]Iniciando Pipeline Limpa Markdown[/bold cyan]\nOrigem: [yellow]{source_dir}[/yellow]\nDestino RAG: [green]{BASE_TARGET_DIR}[/green]\nFiltro de Livros (AI): [magenta]{'Ativado' if filter_books else 'Desativado'}[/magenta]", expand=False))
    
    # Etapa 1: Inventário e Deduplicação
    with console.status("[bold yellow]Inventariando diretório e avaliando duplicidades...[/bold yellow]", spinner="dots"):
        valid_files, stats = inventory_and_deduplicate(source_dir)
        
    # Exibir Resumo do Inventário
    table = Table(title="📊 Resultados do Inventário (.md)", show_header=True, header_style="bold magenta")
    table.add_column("Métrica", style="cyan")
    table.add_column("Quantidade", justify="right", style="green")
    
    table.add_row("Total Encontrado", str(stats["total_encontrado"]))
    table.add_row("Duplicatas Exatas (Ignoradas)", str(stats["ignorados_duplicatas_exatas"]))
    table.add_row("Conflitos (Mesmo Nome, Tamanho != quarentena)", str(stats["conflitos_enviados_quarentena"]))
    table.add_row("Válidos para Processamento RAG", str(stats["validos_para_processar"]))
    
    console.print(table)
    
    if stats["conflitos_enviados_quarentena"] > 0:
         console.print(f"[bold yellow]Aviso: Há novos conflitos encaminhados para a pasta: {CONFLICTS_DIR}[/bold yellow]")
    
    if not valid_files:
        console.print("[bold red]Nenhum arquivo válido para processar. Encerrando.[/bold red]")
        sys.exit(0)
    
    # Etapa 1.5: Filtragem de Livros (Se solicitado)
    if filter_books:
        classifier = BookClassifier()
        books_only = []
        
        console.print("\n[bold magenta]Classificando arquivos (Híbrido Heurística + LLM qwen2.5:14b)...[/bold magenta]")
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("[magenta]Analisando conteúdo...", total=len(valid_files))
            for filepath in valid_files:
                if classifier.is_book(filepath):
                    books_only.append(filepath)
                progress.advance(task)
        
        console.print(f"[bold green]Concluído![/bold green] Mantidos [bold]{len(books_only)}[/bold] livros. [bold yellow]{len(valid_files) - len(books_only)}[/bold yellow] arquivos descartados como 'Outros'.")
        valid_files = books_only

    if not valid_files:
        console.print("[bold red]Nenhum livro identificado após a filtragem. Encerrando.[/bold red]")
        sys.exit(0)
        
    # Etapa 2: Processamento e Limpeza (RAG Best Practices)
    processor = MarkdownProcessor()
    
    console.print("\n[bold cyan]Iniciando Higienização (UTF-8, Remoção ZWC, Limpeza tags HTML...)[/bold cyan]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("[green]Limpando arquivos...", total=len(valid_files))
        
        for filepath in valid_files:
            try:
                # O processador cria e salva na pasta target definida pela configuracao
                processor.process(filepath, BASE_TARGET_DIR)
            except Exception as e:
                console.print(f"[bold red]Erro ao processar {filepath.name}: {e}[/bold red]")
            finally:
                progress.advance(task)
                
    console.print(Panel("[bold green]✅ Pipeline concluído com sucesso![/bold green]\nArquivos prontos para RAG foram salvos no acervo principal.", expand=False))

def main():
    parser = argparse.ArgumentParser(description="Pipeline Limpa Markdown - Prepara Acervo para RAG")
    parser.add_argument("--origem", type=str, help="Caminho do diretório de origem contendo arquivos .md")
    parser.add_argument("--filter", action="store_true", help="Ativa a classificação AI para manter apenas livros.")
    args = parser.parse_args()
    
    console.clear()
    console.print("[bold blue]✦ Limpa Markdown Orchestrator ✦[/bold blue]\n")
    
    source_dir_path = None
    
    if args.origem:
        source_dir_path = Path(args.origem)
    else:
        # Modo Interativo Automático (Questionary - Estilo MD Organizer)
        resposta_origem = questionary.path(
            "Digite o caminho do diretório contendo os arquivos Markdown a serem varridos:",
            only_directories=True
        ).ask()
        
        if not resposta_origem:
            console.print("[bold red]Operação cancelada pelo usuário.[/bold red]")
            sys.exit(0)
            
        source_dir_path = Path(resposta_origem)
        
    filter_books = args.filter
    if not args.origem:
        filter_books = questionary.confirm(
            "Deseja ativar a filtragem inteligente para selecionar apenas arquivos que sejam LIVROS? (Requer Ollama ativo)",
            default=False
        ).ask()
        
    if not source_dir_path.exists() or not source_dir_path.is_dir():
        console.print(f"[bold red]Erro: O diretório '{source_dir_path}' não existe ou não é válido.[/bold red]")
        sys.exit(1)
        
    run_pipeline(source_dir_path, filter_books=filter_books)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Log Analyzer CLI - Main application module."""

import click
import sys
from datetime import datetime
from pathlib import Path

from parsers.nginx import NginxLogParser
from report import ReportGenerator


@click.command()
@click.argument('logfile', type=click.Path(exists=True))
@click.option('--output', '-o', default='report.csv',
              help='Caminho do arquivo CSV de saida (padrao: report.csv)')
@click.option('--detailed', '-d', is_flag=True,
              help='Gerar CSV detalhado com todos os logs parseados')
@click.option('--start-date', '-s', type=str,
              help='Data inicial para filtro (formato: YYYY-MM-DD)')
@click.option('--end-date', '-e', type=str,
              help='Data final para filtro (formato: YYYY-MM-DD)')
@click.option('--top', '-t', type=int, default=10,
              help='Numero de itens nos rankings (padrao: 10)')
def main(logfile, output, detailed, start_date, end_date, top):
    """
    Log Analyzer - Analisador de logs Nginx.

    Analisa arquivos de log do Nginx e gera relatorios CSV com estatisticas.

    LOGFILE: Caminho para o arquivo de log do Nginx

    Exemplo de uso:

        analyzer.py /var/log/nginx/access.log -o relatorio.csv

        analyzer.py access.log --start-date 2024-01-01 --end-date 2024-01-31
    """
    click.echo(f"Analisando arquivo de log: {logfile}")

    # Parse start/end dates if provided
    start_dt = None
    end_dt = None

    try:
        if start_date:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            click.echo(f"Filtrando a partir de: {start_date}")

        if end_date:
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            # Set to end of day
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            click.echo(f"Filtrando ate: {end_date}")
    except ValueError as e:
        click.echo(f"Erro: Formato de data invalido. Use YYYY-MM-DD", err=True)
        sys.exit(1)

    # Parse log file
    try:
        parser = NginxLogParser()
        click.echo("Parseando logs...")

        logs = parser.parse_file(logfile)
        click.echo(f"Total de linhas parseadas: {len(logs)}")

        if not logs:
            click.echo("Aviso: Nenhum log foi parseado com sucesso.", err=True)
            sys.exit(1)

    except FileNotFoundError as e:
        click.echo(f"Erro: {str(e)}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Erro ao parsear arquivo: {str(e)}", err=True)
        sys.exit(1)

    # Generate report
    try:
        report_gen = ReportGenerator(logs)

        # Apply date filters if specified
        if start_dt or end_dt:
            click.echo("Aplicando filtros de data...")
            report_gen.filter_by_date_range(start_dt, end_dt)
            click.echo(f"Logs apos filtragem: {len(report_gen.logs)}")

            if not report_gen.logs:
                click.echo("Aviso: Nenhum log encontrado no intervalo especificado.", err=True)
                sys.exit(1)

        # Generate report
        click.echo(f"Gerando relatorio em: {output}")

        if detailed:
            report_gen.generate_detailed_csv(output)
            click.echo("Relatorio detalhado gerado com sucesso!")
        else:
            report_gen.generate_csv_report(output)
            click.echo("Relatorio de estatisticas gerado com sucesso!")

        # Display summary
        stats = report_gen.get_statistics()
        click.echo("\n=== RESUMO ===")
        click.echo(f"Total de requisicoes: {stats['total_requests']}")
        click.echo(f"IPs unicos: {stats['unique_ips']}")
        click.echo(f"Total de bytes transferidos: {stats['total_bytes']:,}")
        click.echo(f"Tamanho medio de resposta: {stats['avg_response_size']:.2f} bytes")

        # Show top status codes
        status_counts = report_gen.count_by_status()
        if status_counts:
            click.echo("\nStatus codes:")
            for status, count in sorted(status_counts.items()):
                click.echo(f"  {status}: {count}")

    except Exception as e:
        click.echo(f"Erro ao gerar relatorio: {str(e)}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    main()

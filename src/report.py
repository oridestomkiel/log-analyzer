"""Report generation module for log analysis."""

import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
from collections import Counter


class ReportGenerator:
    """Generate CSV reports from parsed log data."""

    def __init__(self, logs: List[Dict]):
        """
        Initialize report generator.

        Args:
            logs: List of parsed log entries
        """
        self.logs = logs
        self.df = pd.DataFrame(logs) if logs else pd.DataFrame()

    def filter_by_date_range(self, start_date: Optional[datetime] = None,
                            end_date: Optional[datetime] = None):
        """
        Filter logs by date range.

        Args:
            start_date: Start datetime (inclusive)
            end_date: End datetime (inclusive)
        """
        if self.df.empty:
            return

        if start_date:
            self.df = self.df[self.df['timestamp'] >= start_date]

        if end_date:
            self.df = self.df[self.df['timestamp'] <= end_date]

        self.logs = self.df.to_dict('records')

    def count_by_status(self) -> Dict[int, int]:
        """
        Count requests by HTTP status code.

        Returns:
            Dictionary mapping status codes to counts
        """
        if self.df.empty:
            return {}

        return self.df['status'].value_counts().to_dict()

    def top_ips(self, limit: int = 10) -> List[tuple]:
        """
        Get top IPs by request count.

        Args:
            limit: Maximum number of IPs to return

        Returns:
            List of tuples (ip, count)
        """
        if self.df.empty:
            return []

        return self.df['ip'].value_counts().head(limit).items()

    def top_paths(self, limit: int = 10) -> List[tuple]:
        """
        Get top requested paths.

        Args:
            limit: Maximum number of paths to return

        Returns:
            List of tuples (path, count)
        """
        if self.df.empty:
            return []

        return self.df['path'].value_counts().head(limit).items()

    def get_statistics(self) -> Dict:
        """
        Calculate general statistics.

        Returns:
            Dictionary with statistics
        """
        if self.df.empty:
            return {
                'total_requests': 0,
                'unique_ips': 0,
                'total_bytes': 0,
                'avg_response_size': 0
            }

        return {
            'total_requests': len(self.df),
            'unique_ips': self.df['ip'].nunique(),
            'total_bytes': self.df['size'].sum(),
            'avg_response_size': self.df['size'].mean()
        }

    def generate_csv_report(self, output_path: str):
        """
        Generate comprehensive CSV report.

        Args:
            output_path: Path to save the CSV report
        """
        # Create summary statistics
        stats = self.get_statistics()
        status_counts = self.count_by_status()
        top_ips_data = list(self.top_ips(10))
        top_paths_data = list(self.top_paths(10))

        # Build report data
        report_data = []

        # General statistics section
        report_data.append(['=== ESTATISTICAS GERAIS ===', ''])
        report_data.append(['Total de Requisicoes', stats['total_requests']])
        report_data.append(['IPs Unicos', stats['unique_ips']])
        report_data.append(['Total de Bytes', stats['total_bytes']])
        report_data.append(['Tamanho Medio de Resposta', f"{stats['avg_response_size']:.2f}"])
        report_data.append(['', ''])

        # Status code statistics
        report_data.append(['=== REQUISICOES POR STATUS CODE ===', ''])
        for status, count in sorted(status_counts.items()):
            report_data.append([f'Status {status}', count])
        report_data.append(['', ''])

        # Top IPs
        report_data.append(['=== TOP 10 IPs ===', ''])
        report_data.append(['IP', 'Requisicoes'])
        for ip, count in top_ips_data:
            report_data.append([ip, count])
        report_data.append(['', ''])

        # Top paths
        report_data.append(['=== TOP 10 PATHS ===', ''])
        report_data.append(['Path', 'Requisicoes'])
        for path, count in top_paths_data:
            report_data.append([path, count])

        # Save to CSV
        report_df = pd.DataFrame(report_data)
        report_df.to_csv(output_path, index=False, header=False, encoding='utf-8')

    def generate_detailed_csv(self, output_path: str):
        """
        Generate detailed CSV with all parsed logs.

        Args:
            output_path: Path to save the CSV file
        """
        if self.df.empty:
            # Create empty CSV with headers
            pd.DataFrame(columns=['ip', 'timestamp', 'method', 'path',
                                 'status', 'size', 'user_agent']).to_csv(
                output_path, index=False, encoding='utf-8'
            )
        else:
            self.df.to_csv(output_path, index=False, encoding='utf-8')

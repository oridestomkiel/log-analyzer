"""Nginx log parser module."""

import re
from datetime import datetime
from typing import Dict, Optional


class NginxLogParser:
    """Parser for Nginx access logs in combined format."""

    # Nginx combined log format pattern
    LOG_PATTERN = re.compile(
        r'(?P<ip>[\d\.]+) - - \[(?P<timestamp>[^\]]+)\] '
        r'"(?P<method>\w+) (?P<path>[^\s]+) HTTP/[\d\.]+" '
        r'(?P<status>\d+) (?P<size>\d+) '
        r'"[^"]*" "(?P<user_agent>[^"]*)"'
    )

    def __init__(self):
        """Initialize the parser."""
        self.parsed_logs = []

    def parse_line(self, line: str) -> Optional[Dict]:
        """
        Parse a single line from Nginx access log.

        Args:
            line: A single log line string

        Returns:
            Dictionary with parsed fields or None if parsing fails
        """
        match = self.LOG_PATTERN.match(line.strip())

        if not match:
            return None

        data = match.groupdict()

        try:
            # Parse timestamp to datetime object
            timestamp_str = data['timestamp']
            # Format: 01/Jan/2024:12:00:00 +0000
            dt = datetime.strptime(timestamp_str.split()[0], '%d/%b/%Y:%H:%M:%S')

            return {
                'ip': data['ip'],
                'timestamp': dt,
                'method': data['method'],
                'path': data['path'],
                'status': int(data['status']),
                'size': int(data['size']),
                'user_agent': data['user_agent']
            }
        except (ValueError, KeyError) as e:
            return None

    def parse_file(self, filepath: str) -> list:
        """
        Parse entire log file.

        Args:
            filepath: Path to the log file

        Returns:
            List of parsed log entries
        """
        logs = []

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    parsed = self.parse_line(line)
                    if parsed:
                        logs.append(parsed)
        except FileNotFoundError:
            raise FileNotFoundError(f"Log file not found: {filepath}")
        except Exception as e:
            raise Exception(f"Error reading log file: {str(e)}")

        self.parsed_logs = logs
        return logs

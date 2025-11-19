"""Unit tests for log analyzer."""

import unittest
import tempfile
import os
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from parsers.nginx import NginxLogParser
from report import ReportGenerator


class TestNginxLogParser(unittest.TestCase):
    """Test cases for Nginx log parser."""

    def setUp(self):
        """Set up test fixtures."""
        self.parser = NginxLogParser()
        self.sample_log_line = (
            '192.168.1.1 - - [01/Jan/2024:12:00:00 +0000] '
            '"GET /api/users HTTP/1.1" 200 1234 '
            '"-" "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"'
        )

    def test_parse_valid_line(self):
        """Test parsing a valid log line."""
        result = self.parser.parse_line(self.sample_log_line)

        self.assertIsNotNone(result)
        self.assertEqual(result['ip'], '192.168.1.1')
        self.assertEqual(result['method'], 'GET')
        self.assertEqual(result['path'], '/api/users')
        self.assertEqual(result['status'], 200)
        self.assertEqual(result['size'], 1234)
        self.assertEqual(result['user_agent'], 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)')
        self.assertIsInstance(result['timestamp'], datetime)

    def test_parse_invalid_line(self):
        """Test parsing an invalid log line."""
        invalid_line = "This is not a valid log line"
        result = self.parser.parse_line(invalid_line)

        self.assertIsNone(result)

    def test_parse_file(self):
        """Test parsing a log file."""
        # Create temporary log file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write(self.sample_log_line + '\n')
            f.write(self.sample_log_line.replace('200', '404') + '\n')
            temp_file = f.name

        try:
            logs = self.parser.parse_file(temp_file)

            self.assertEqual(len(logs), 2)
            self.assertEqual(logs[0]['status'], 200)
            self.assertEqual(logs[1]['status'], 404)
        finally:
            os.unlink(temp_file)

    def test_parse_nonexistent_file(self):
        """Test parsing a non-existent file."""
        with self.assertRaises(FileNotFoundError):
            self.parser.parse_file('/nonexistent/file.log')


class TestReportGenerator(unittest.TestCase):
    """Test cases for report generator."""

    def setUp(self):
        """Set up test fixtures."""
        self.sample_logs = [
            {
                'ip': '192.168.1.1',
                'timestamp': datetime(2024, 1, 1, 12, 0, 0),
                'method': 'GET',
                'path': '/api/users',
                'status': 200,
                'size': 1234,
                'user_agent': 'Mozilla/5.0'
            },
            {
                'ip': '192.168.1.2',
                'timestamp': datetime(2024, 1, 1, 13, 0, 0),
                'method': 'POST',
                'path': '/api/login',
                'status': 404,
                'size': 567,
                'user_agent': 'curl/7.68.0'
            },
            {
                'ip': '192.168.1.1',
                'timestamp': datetime(2024, 1, 2, 14, 0, 0),
                'method': 'GET',
                'path': '/api/users',
                'status': 200,
                'size': 890,
                'user_agent': 'Mozilla/5.0'
            }
        ]
        self.report_gen = ReportGenerator(self.sample_logs)

    def test_count_by_status(self):
        """Test counting by status code."""
        status_counts = self.report_gen.count_by_status()

        self.assertEqual(status_counts[200], 2)
        self.assertEqual(status_counts[404], 1)

    def test_top_ips(self):
        """Test getting top IPs."""
        top_ips = list(self.report_gen.top_ips(2))

        self.assertEqual(len(top_ips), 2)
        self.assertEqual(top_ips[0][0], '192.168.1.1')
        self.assertEqual(top_ips[0][1], 2)

    def test_top_paths(self):
        """Test getting top paths."""
        top_paths = list(self.report_gen.top_paths(2))

        self.assertEqual(len(top_paths), 2)
        self.assertEqual(top_paths[0][0], '/api/users')
        self.assertEqual(top_paths[0][1], 2)

    def test_get_statistics(self):
        """Test getting statistics."""
        stats = self.report_gen.get_statistics()

        self.assertEqual(stats['total_requests'], 3)
        self.assertEqual(stats['unique_ips'], 2)
        self.assertEqual(stats['total_bytes'], 2691)

    def test_filter_by_date_range(self):
        """Test filtering by date range."""
        start_date = datetime(2024, 1, 1, 0, 0, 0)
        end_date = datetime(2024, 1, 1, 23, 59, 59)

        self.report_gen.filter_by_date_range(start_date, end_date)

        self.assertEqual(len(self.report_gen.logs), 2)

    def test_generate_csv_report(self):
        """Test generating CSV report."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            temp_file = f.name

        try:
            self.report_gen.generate_csv_report(temp_file)

            # Verify file was created
            self.assertTrue(os.path.exists(temp_file))

            # Verify file has content
            with open(temp_file, 'r') as f:
                content = f.read()
                self.assertIn('ESTATISTICAS GERAIS', content)
                self.assertIn('TOP 10 IPs', content)
        finally:
            os.unlink(temp_file)

    def test_empty_logs(self):
        """Test with empty logs."""
        empty_gen = ReportGenerator([])

        stats = empty_gen.get_statistics()
        self.assertEqual(stats['total_requests'], 0)

        status_counts = empty_gen.count_by_status()
        self.assertEqual(len(status_counts), 0)


if __name__ == '__main__':
    unittest.main()

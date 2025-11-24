"""
Report Generator Utility
Follows Single Responsibility Principle - handles report generation only
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from utils.logger import Logger
from utils.file_utils import FileUtils


class ReportGenerator:
    """
    Test execution report generator.
    Follows Single Responsibility Principle - handles report generation only.
    """
    
    def __init__(self, reports_dir: str = "reports"):
        """
        Initialize report generator.
        
        Args:
            reports_dir: Directory for reports
        """
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(exist_ok=True)
        self.logger = Logger().get_logger()
        self.file_utils = FileUtils()
    
    def generate_test_summary(
        self,
        total_tests: int,
        passed: int,
        failed: int,
        skipped: int,
        duration: float,
        environment: str = "unknown"
    ) -> Dict[str, Any]:
        """
        Generate test execution summary.
        
        Args:
            total_tests: Total number of tests
            passed: Number of passed tests
            failed: Number of failed tests
            skipped: Number of skipped tests
            duration: Test execution duration in seconds
            environment: Test environment
            
        Returns:
            Summary dictionary
        """
        summary = {
            "timestamp": datetime.now().isoformat(),
            "environment": environment,
            "total_tests": total_tests,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "duration_seconds": round(duration, 2),
            "pass_percentage": round((passed / total_tests * 100) if total_tests > 0 else 0, 2),
            "status": "PASSED" if failed == 0 else "FAILED"
        }
        
        return summary
    
    def save_summary(self, summary: Dict[str, Any], filename: Optional[str] = None):
        """
        Save test summary to JSON file.
        
        Args:
            summary: Summary dictionary
            filename: Optional filename (default: test_summary_TIMESTAMP.json)
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_summary_{timestamp}.json"
        
        file_path = self.reports_dir / filename
        self.file_utils.write_json(str(file_path), summary)
        self.logger.info(f"Test summary saved: {file_path}")
    
    def generate_detailed_report(
        self,
        test_results: List[Dict[str, Any]],
        summary: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate detailed test report.
        
        Args:
            test_results: List of individual test results
            summary: Test summary
            
        Returns:
            Detailed report dictionary
        """
        report = {
            "summary": summary,
            "test_results": test_results,
            "failed_tests": [t for t in test_results if t.get("status") == "FAILED"],
            "passed_tests": [t for t in test_results if t.get("status") == "PASSED"],
            "skipped_tests": [t for t in test_results if t.get("status") == "SKIPPED"]
        }
        
        return report
    
    def save_detailed_report(self, report: Dict[str, Any], filename: Optional[str] = None):
        """
        Save detailed report to JSON file.
        
        Args:
            report: Detailed report dictionary
            filename: Optional filename (default: test_report_TIMESTAMP.json)
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_report_{timestamp}.json"
        
        file_path = self.reports_dir / filename
        self.file_utils.write_json(str(file_path), report)
        self.logger.info(f"Detailed test report saved: {file_path}")
    
    def generate_html_summary(self, summary: Dict[str, Any]) -> str:
        """
        Generate HTML summary.
        
        Args:
            summary: Test summary dictionary
            
        Returns:
            HTML string
        """
        status_color = "green" if summary["status"] == "PASSED" else "red"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Execution Summary</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .summary {{ border: 1px solid #ddd; padding: 20px; border-radius: 5px; }}
                .status {{ color: {status_color}; font-weight: bold; }}
                .metric {{ margin: 10px 0; }}
            </style>
        </head>
        <body>
            <h1>Test Execution Summary</h1>
            <div class="summary">
                <div class="metric"><strong>Environment:</strong> {summary["environment"]}</div>
                <div class="metric"><strong>Timestamp:</strong> {summary["timestamp"]}</div>
                <div class="metric"><strong>Total Tests:</strong> {summary["total_tests"]}</div>
                <div class="metric"><strong>Passed:</strong> {summary["passed"]}</div>
                <div class="metric"><strong>Failed:</strong> {summary["failed"]}</div>
                <div class="metric"><strong>Skipped:</strong> {summary["skipped"]}</div>
                <div class="metric"><strong>Duration:</strong> {summary["duration_seconds"]} seconds</div>
                <div class="metric"><strong>Pass Percentage:</strong> {summary["pass_percentage"]}%</div>
                <div class="metric"><strong>Status:</strong> <span class="status">{summary["status"]}</span></div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def save_html_summary(self, summary: Dict[str, Any], filename: Optional[str] = None):
        """
        Save HTML summary to file.
        
        Args:
            summary: Test summary dictionary
            filename: Optional filename (default: test_summary_TIMESTAMP.html)
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_summary_{timestamp}.html"
        
        html_content = self.generate_html_summary(summary)
        file_path = self.reports_dir / filename
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"HTML summary saved: {file_path}")


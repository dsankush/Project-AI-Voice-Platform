"""
Report generation service
"""
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from models.call import Call
from models.agent import Agent
from models.campaign import Campaign
from models.report import ReportType, ReportFormat
import csv
import io
import json
import logging

logger = logging.getLogger(__name__)


class ReportService:
    """
    Service for generating reports
    """
    
    def __init__(self, db: Session, user_id: int):
        self.db = db
        self.user_id = user_id
    
    def generate_calls_report(
        self,
        start_date: datetime,
        end_date: datetime,
        format: ReportFormat,
        agent_id: Optional[int] = None
    ) -> bytes:
        """
        Generate calls report
        """
        query = self.db.query(Call).filter(
            Call.user_id == self.user_id,
            Call.created_at >= start_date,
            Call.created_at <= end_date
        )
        
        if agent_id:
            query = query.filter(Call.agent_id == agent_id)
        
        calls = query.order_by(Call.created_at.desc()).all()
        
        if format == ReportFormat.CSV:
            return self._generate_csv_report(calls)
        elif format == ReportFormat.JSON:
            return self._generate_json_report(calls)
        elif format == ReportFormat.EXCEL:
            return self._generate_excel_report(calls)
        else:  # PDF
            return self._generate_pdf_report(calls)
    
    def _generate_csv_report(self, calls: List[Call]) -> bytes:
        """Generate CSV report"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'Date',
            'Call ID',
            'Agent ID',
            'To Number',
            'From Number',
            'Status',
            'Call Type',
            'Duration (seconds)',
            'Cost',
            'Sentiment',
            'Quality Score'
        ])
        
        # Data
        for call in calls:
            writer.writerow([
                call.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                call.id,
                call.agent_id,
                call.to_number,
                call.from_number,
                call.status.value,
                call.call_type.value,
                call.duration_seconds or 0,
                call.cost or 0,
                call.sentiment or '',
                call.quality_score or ''
            ])
        
        return output.getvalue().encode('utf-8')
    
    def _generate_json_report(self, calls: List[Call]) -> bytes:
        """Generate JSON report"""
        data = {
            "report_generated": datetime.utcnow().isoformat(),
            "total_calls": len(calls),
            "calls": [
                {
                    "date": call.created_at.isoformat(),
                    "call_id": call.id,
                    "agent_id": call.agent_id,
                    "to_number": call.to_number,
                    "from_number": call.from_number,
                    "status": call.status.value,
                    "call_type": call.call_type.value,
                    "duration_seconds": call.duration_seconds or 0,
                    "cost": float(call.cost) if call.cost else 0,
                    "sentiment": call.sentiment,
                    "quality_score": float(call.quality_score) if call.quality_score else None
                }
                for call in calls
            ]
        }
        
        return json.dumps(data, indent=2).encode('utf-8')
    
    def _generate_excel_report(self, calls: List[Call]) -> bytes:
        """Generate Excel report"""
        try:
            import pandas as pd
            
            data = []
            for call in calls:
                data.append({
                    'Date': call.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'Call ID': call.id,
                    'Agent ID': call.agent_id,
                    'To Number': call.to_number,
                    'From Number': call.from_number,
                    'Status': call.status.value,
                    'Call Type': call.call_type.value,
                    'Duration (seconds)': call.duration_seconds or 0,
                    'Cost': call.cost or 0,
                    'Sentiment': call.sentiment or '',
                    'Quality Score': call.quality_score or ''
                })
            
            df = pd.DataFrame(data)
            
            # Write to Excel
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Calls')
            
            output.seek(0)
            return output.read()
        
        except ImportError:
            # Fallback to CSV if pandas not available
            return self._generate_csv_report(calls)
    
    def _generate_pdf_report(self, calls: List[Call]) -> bytes:
        """Generate PDF report"""
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            
            # Container for elements
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title = Paragraph("Calls Report", styles['Title'])
            elements.append(title)
            elements.append(Spacer(1, 12))
            
            # Summary
            summary = Paragraph(
                f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}<br/>"
                f"Total Calls: {len(calls)}",
                styles['Normal']
            )
            elements.append(summary)
            elements.append(Spacer(1, 12))
            
            # Table data
            data = [['Date', 'To Number', 'Status', 'Duration', 'Cost']]
            
            for call in calls[:100]:  # Limit to 100 for PDF
                data.append([
                    call.created_at.strftime('%Y-%m-%d %H:%M'),
                    call.to_number,
                    call.status.value,
                    str(call.duration_seconds or 0),
                    f"${call.cost or 0:.2f}"
                ])
            
            # Create table
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            
            # Build PDF
            doc.build(elements)
            
            buffer.seek(0)
            return buffer.read()
        
        except ImportError:
            # Fallback to CSV if reportlab not available
            return self._generate_csv_report(calls)
"""
Job Card PDF generation with workshop branding.
"""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether
)
from datetime import datetime
from .base_pdf import BrandedPDF


class JobCardPDF(BrandedPDF):
    """Generate branded Job Card PDF."""
    
    def __init__(self, job_card, workshop_settings=None):
        """
        Initialize with job card data.
        
        job_card should contain:
        - job_number: str
        - status: str
        - priority: str
        - created_at: datetime
        - promised_date: datetime (optional)
        - customer: dict with name, phone, email
        - vehicle: dict with make, model, year, license_plate, vin, color, mileage
        - customer_request: str
        - diagnosis: str (optional)
        - service_lines: list of dicts with description, assigned_to, status, hours
        - inspection_findings: str (optional)
        - reception_notes: str (optional)
        - valuables_declaration: str (optional)
        - assigned_technicians: list of names
        - assigned_bay: str (optional)
        """
        super().__init__(workshop_settings)
        self.job = job_card
    
    def generate(self):
        """Generate the job card PDF and return bytes."""
        doc = SimpleDocTemplate(
            self.buffer,
            pagesize=A4,
            rightMargin=15*mm,
            leftMargin=15*mm,
            topMargin=15*mm,
            bottomMargin=25*mm
        )
        
        elements = []
        
        # Header with branding
        elements.extend(self._create_header())
        
        # Job Card Title
        elements.append(Paragraph(
            f"JOB CARD: {self.job.get('job_number', 'N/A')}",
            self.styles['CustomTitle']
        ))
        elements.append(Spacer(1, 3*mm))
        
        # Status and Priority badges
        status = self.job.get('status', 'pending').upper()
        priority = self.job.get('priority', 'medium').upper()
        elements.append(Paragraph(
            f"Status: <b>{status}</b> | Priority: <b>{priority}</b>",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 6*mm))
        
        # Two-column layout for customer and vehicle info
        elements.extend(self._create_customer_vehicle_section())
        
        # Customer Request
        elements.append(Paragraph("Customer Request", self.styles['SectionHeader']))
        elements.append(Paragraph(
            self.job.get('customer_request', 'No request specified'),
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 4*mm))
        
        # Diagnosis (if available)
        if self.job.get('diagnosis'):
            elements.append(Paragraph("Technician Diagnosis", self.styles['SectionHeader']))
            elements.append(Paragraph(self.job['diagnosis'], self.styles['Normal']))
            elements.append(Spacer(1, 4*mm))
        
        # Inspection Findings (if available)
        if self.job.get('inspection_findings'):
            elements.append(Paragraph("Inspection Findings", self.styles['SectionHeader']))
            elements.append(Paragraph(self.job['inspection_findings'], self.styles['Normal']))
            elements.append(Spacer(1, 4*mm))
        
        # Service Lines / Work Items
        elements.extend(self._create_service_lines_section())
        
        # Assignment Info
        elements.extend(self._create_assignment_section())
        
        # Valuables Declaration (if present)
        if self.job.get('valuables_declaration'):
            elements.append(Paragraph("Valuables Declaration", self.styles['SectionHeader']))
            elements.append(Paragraph(self.job['valuables_declaration'], self.styles['Normal']))
            elements.append(Spacer(1, 4*mm))
        
        # Reception Notes
        if self.job.get('reception_notes'):
            elements.append(Paragraph("Reception Notes", self.styles['SectionHeader']))
            elements.append(Paragraph(self.job['reception_notes'], self.styles['Normal']))
            elements.append(Spacer(1, 4*mm))
        
        # Signatures Section
        elements.extend(self._create_signatures_section())
        
        # QR Code with job info
        qr_data = f"JOB:{self.job.get('job_number')}|VEH:{self.job.get('vehicle', {}).get('license_plate', '')}"
        elements.append(Spacer(1, 6*mm))
        elements.append(self._create_qr_code(qr_data, size=25*mm))
        
        # Build PDF
        doc.build(elements, onFirstPage=self._create_footer, onLaterPages=self._create_footer)
        
        self.buffer.seek(0)
        return self.buffer.getvalue()
    
    def _create_customer_vehicle_section(self):
        """Create side-by-side customer and vehicle info tables."""
        elements = []
        
        customer = self.job.get('customer', {})
        vehicle = self.job.get('vehicle', {})
        
        # Customer info
        customer_data = [
            ['Customer', customer.get('name', 'N/A')],
            ['Phone', customer.get('phone', 'N/A')],
            ['Email', customer.get('email', 'N/A')],
        ]
        
        # Vehicle info
        vehicle_data = [
            ['Vehicle', f"{vehicle.get('year', '')} {vehicle.get('make', '')} {vehicle.get('model', '')}"],
            ['License Plate', vehicle.get('license_plate', 'N/A')],
            ['VIN', vehicle.get('vin', 'N/A')],
            ['Color', vehicle.get('color', 'N/A')],
            ['Mileage In', f"{vehicle.get('mileage', 0):,} km"],
        ]
        
        # Create tables
        customer_table = Table(customer_data, colWidths=[30*mm, 55*mm])
        customer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.95, 0.95, 0.95)),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        vehicle_table = Table(vehicle_data, colWidths=[30*mm, 55*mm])
        vehicle_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.95, 0.95, 0.95)),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        # Combine into main table
        main_table = Table(
            [[customer_table, vehicle_table]],
            colWidths=[90*mm, 90*mm]
        )
        main_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(main_table)
        elements.append(Spacer(1, 6*mm))
        
        # Dates row
        dates_data = [
            ['Created', self.job.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M') if isinstance(self.job.get('created_at'), datetime) else str(self.job.get('created_at', 'N/A'))],
            ['Promised Date', self.job.get('promised_date', 'Not set')],
        ]
        
        dates_table = Table(dates_data, colWidths=[40*mm, 140*mm])
        dates_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.95, 0.95, 0.95)),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        elements.append(dates_table)
        elements.append(Spacer(1, 6*mm))
        
        return elements
    
    def _create_service_lines_section(self):
        """Create the service lines / work items table."""
        elements = []
        
        elements.append(Paragraph("Work Items", self.styles['SectionHeader']))
        
        service_lines = self.job.get('service_lines', [])
        
        if service_lines:
            headers = ['#', 'Description', 'Assigned To', 'Status', 'Est. Hours']
            rows = []
            
            for i, line in enumerate(service_lines, 1):
                rows.append([
                    str(i),
                    line.get('description', ''),
                    line.get('assigned_to', 'Unassigned'),
                    line.get('status', 'pending').title(),
                    f"{line.get('estimated_hours', 0):.1f}",
                ])
            
            table = self._create_items_table(
                headers, rows,
                col_widths=[10*mm, 80*mm, 35*mm, 30*mm, 25*mm]
            )
            elements.append(table)
        else:
            elements.append(Paragraph(
                "<i>No work items defined yet</i>",
                self.styles['Normal']
            ))
        
        elements.append(Spacer(1, 6*mm))
        return elements
    
    def _create_assignment_section(self):
        """Create assignment information section."""
        elements = []
        
        elements.append(Paragraph("Assignment", self.styles['SectionHeader']))
        
        assignment_data = []
        
        if self.job.get('assigned_bay'):
            assignment_data.append(['Assigned Bay', self.job['assigned_bay']])
        
        technicians = self.job.get('assigned_technicians', [])
        if technicians:
            assignment_data.append(['Assigned Technicians', ', '.join(technicians)])
        
        if assignment_data:
            table = Table(assignment_data, colWidths=[40*mm, 140*mm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.95, 0.95, 0.95)),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))
            elements.append(table)
        else:
            elements.append(Paragraph(
                "<i>Not yet assigned</i>",
                self.styles['Normal']
            ))
        
        elements.append(Spacer(1, 6*mm))
        return elements
    
    def _create_signatures_section(self):
        """Create signatures section for reception."""
        elements = []
        
        elements.append(Paragraph("Signatures", self.styles['SectionHeader']))
        
        sig_data = [
            ['Customer Signature', '', 'Receptionist Signature', ''],
            ['', '_' * 30, '', '_' * 30],
            ['Date:', '_' * 20, 'Date:', '_' * 20],
        ]
        
        sig_table = Table(sig_data, colWidths=[40*mm, 50*mm, 40*mm, 50*mm])
        sig_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ]))
        
        elements.append(sig_table)
        elements.append(Spacer(1, 6*mm))
        
        return elements


def generate_job_card_pdf(job_card, workshop_settings=None):
    """
    Generate a job card PDF.
    
    Args:
        job_card: Dict containing job card data
        workshop_settings: Dict containing workshop branding settings
    
    Returns:
        bytes: PDF file content
    """
    generator = JobCardPDF(job_card, workshop_settings)
    return generator.generate()

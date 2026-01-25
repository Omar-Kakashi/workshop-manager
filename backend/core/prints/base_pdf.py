"""
Base PDF generation utilities with branding support.
"""
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import qrcode
from datetime import datetime


class BrandedPDF:
    """Base class for branded PDF generation."""
    
    def __init__(self, workshop_settings=None):
        """
        Initialize with workshop branding settings.
        
        workshop_settings should contain:
        - name: Workshop name
        - logo_url: Path to logo image
        - address: Workshop address
        - phone: Contact phone
        - email: Contact email
        - website: Website URL
        - tax_id: Tax registration number
        - primary_color: Hex color code
        - secondary_color: Hex color code
        - footer_text: Custom footer text
        """
        self.settings = workshop_settings or {}
        self.buffer = BytesIO()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        primary_color = self._hex_to_rgb(self.settings.get('primary_color', '#1e40af'))
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            textColor=colors.Color(*primary_color),
            spaceAfter=12,
            alignment=TA_CENTER
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            textColor=colors.Color(*primary_color),
            spaceBefore=12,
            spaceAfter=6,
            borderWidth=1,
            borderColor=colors.Color(*primary_color),
            borderPadding=5
        ))
        
        # Normal right-aligned (for Arabic)
        self.styles.add(ParagraphStyle(
            name='NormalRight',
            parent=self.styles['Normal'],
            alignment=TA_RIGHT
        ))
        
        # Small text
        self.styles.add(ParagraphStyle(
            name='Small',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=colors.grey
        ))
        
        # Bold text
        self.styles.add(ParagraphStyle(
            name='Bold',
            parent=self.styles['Normal'],
            fontName='Helvetica-Bold'
        ))
    
    def _hex_to_rgb(self, hex_color):
        """Convert hex color to RGB tuple (0-1 range)."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    
    def _get_logo(self, width=50*mm):
        """Get logo image or placeholder."""
        logo_path = self.settings.get('logo_url')
        if logo_path:
            try:
                return Image(logo_path, width=width, height=width * 0.6)
            except:
                pass
        return None
    
    def _create_header(self):
        """Create branded header with logo and workshop info."""
        elements = []
        
        # Workshop name
        workshop_name = self.settings.get('name', 'Workshop Manager')
        elements.append(Paragraph(
            f"<b>{workshop_name}</b>",
            self.styles['CustomTitle']
        ))
        
        # Contact info
        contact_parts = []
        if self.settings.get('address'):
            contact_parts.append(self.settings['address'])
        if self.settings.get('phone'):
            contact_parts.append(f"Tel: {self.settings['phone']}")
        if self.settings.get('email'):
            contact_parts.append(f"Email: {self.settings['email']}")
        if self.settings.get('tax_id'):
            contact_parts.append(f"Tax ID: {self.settings['tax_id']}")
        
        if contact_parts:
            elements.append(Paragraph(
                ' | '.join(contact_parts),
                self.styles['Small']
            ))
        
        elements.append(Spacer(1, 6*mm))
        elements.append(HRFlowable(
            width="100%",
            thickness=1,
            color=colors.Color(*self._hex_to_rgb(
                self.settings.get('primary_color', '#1e40af')
            ))
        ))
        elements.append(Spacer(1, 6*mm))
        
        return elements
    
    def _create_footer(self, canvas, doc):
        """Add footer to each page."""
        canvas.saveState()
        
        # Footer line
        primary_color = self._hex_to_rgb(self.settings.get('primary_color', '#1e40af'))
        canvas.setStrokeColor(colors.Color(*primary_color))
        canvas.line(20*mm, 20*mm, A4[0] - 20*mm, 20*mm)
        
        # Footer text
        footer_text = self.settings.get('footer_text', 'Thank you for your business!')
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.grey)
        canvas.drawCentredString(A4[0] / 2, 15*mm, footer_text)
        
        # Page number
        canvas.drawRightString(
            A4[0] - 20*mm, 15*mm,
            f"Page {doc.page}"
        )
        
        # Generation timestamp
        canvas.drawString(
            20*mm, 15*mm,
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        
        canvas.restoreState()
    
    def _create_qr_code(self, data, size=30*mm):
        """Generate QR code image."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=2,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img_buffer = BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        
        return Image(img_buffer, width=size, height=size)
    
    def _create_info_table(self, data, col_widths=None):
        """Create a two-column info table."""
        table_data = [[Paragraph(f"<b>{k}</b>", self.styles['Normal']),
                       Paragraph(str(v), self.styles['Normal'])]
                      for k, v in data.items()]
        
        if not col_widths:
            col_widths = [50*mm, 80*mm]
        
        table = Table(table_data, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.95, 0.95, 0.95)),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        return table
    
    def _create_items_table(self, headers, rows, col_widths=None):
        """Create a table for line items (quotes, parts, etc)."""
        primary_color = self._hex_to_rgb(self.settings.get('primary_color', '#1e40af'))
        
        # Create header row
        header_row = [Paragraph(f"<b>{h}</b>", self.styles['Normal']) for h in headers]
        table_data = [header_row] + rows
        
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            # Header styling
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(*primary_color)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            
            # Body styling
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            
            # Alternating row colors
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(0.97, 0.97, 0.97)]),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            
            # Right align numeric columns (last 3 typically)
            ('ALIGN', (-3, 1), (-1, -1), 'RIGHT'),
        ]))
        
        return table
    
    def generate(self):
        """Override in subclass to generate specific PDF."""
        raise NotImplementedError

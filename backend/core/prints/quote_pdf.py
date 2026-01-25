"""
Quote PDF generation with workshop branding.
"""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from datetime import datetime
from decimal import Decimal
from .base_pdf import BrandedPDF


class QuotePDF(BrandedPDF):
    """Generate branded Quote PDF."""
    
    def __init__(self, quote, workshop_settings=None):
        """
        Initialize with quote data.
        
        quote should contain:
        - quote_number: str
        - status: str
        - created_at: datetime
        - valid_until: datetime
        - customer: dict with name, phone, email, address
        - vehicle: dict with make, model, year, license_plate, vin
        - job_number: str (optional, linked job card)
        - items: list of dicts with type, description, quantity, unit_price, total, is_approved
        - subtotal: Decimal
        - tax_rate: Decimal (percentage)
        - tax_amount: Decimal
        - discount: Decimal
        - discount_reason: str (optional)
        - total: Decimal
        - notes: str (optional)
        - terms: str (optional)
        - revision_number: int (optional)
        - currency: str (default: USD)
        """
        super().__init__(workshop_settings)
        self.quote = quote
        self.currency = quote.get('currency', 'USD')
    
    def _format_currency(self, amount):
        """Format amount with currency."""
        if isinstance(amount, (int, float, Decimal)):
            return f"{self.currency} {amount:,.2f}"
        return f"{self.currency} 0.00"
    
    def generate(self):
        """Generate the quote PDF and return bytes."""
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
        
        # Quote Title
        title = "QUOTATION"
        if self.quote.get('revision_number', 0) > 0:
            title += f" (Revision {self.quote['revision_number']})"
        
        elements.append(Paragraph(title, self.styles['CustomTitle']))
        elements.append(Spacer(1, 3*mm))
        
        # Quote number and status
        quote_number = self.quote.get('quote_number', 'N/A')
        status = self.quote.get('status', 'draft').upper()
        
        status_colors = {
            'DRAFT': colors.grey,
            'SENT': colors.blue,
            'APPROVED': colors.green,
            'REJECTED': colors.red,
            'EXPIRED': colors.orange,
        }
        
        elements.append(Paragraph(
            f"Quote #: <b>{quote_number}</b> | Status: <b>{status}</b>",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 6*mm))
        
        # Customer and Quote Info side by side
        elements.extend(self._create_customer_quote_section())
        
        # Vehicle info (if available)
        if self.quote.get('vehicle'):
            elements.extend(self._create_vehicle_section())
        
        # Quote Items
        elements.extend(self._create_items_section())
        
        # Totals
        elements.extend(self._create_totals_section())
        
        # Notes
        if self.quote.get('notes'):
            elements.append(Spacer(1, 6*mm))
            elements.append(Paragraph("Notes", self.styles['SectionHeader']))
            elements.append(Paragraph(self.quote['notes'], self.styles['Normal']))
        
        # Terms and Conditions
        elements.extend(self._create_terms_section())
        
        # Approval Section
        elements.extend(self._create_approval_section())
        
        # QR Code for online approval
        approval_url = self.quote.get('approval_url', f"quote/{quote_number}")
        elements.append(Spacer(1, 4*mm))
        elements.append(Paragraph(
            "<i>Scan to approve online:</i>",
            self.styles['Small']
        ))
        elements.append(self._create_qr_code(approval_url, size=25*mm))
        
        # Build PDF
        doc.build(elements, onFirstPage=self._create_footer, onLaterPages=self._create_footer)
        
        self.buffer.seek(0)
        return self.buffer.getvalue()
    
    def _create_customer_quote_section(self):
        """Create side-by-side customer and quote info."""
        elements = []
        
        customer = self.quote.get('customer', {})
        
        # Customer info
        customer_data = [
            ['Bill To:', ''],
            ['Name', customer.get('name', 'N/A')],
            ['Phone', customer.get('phone', 'N/A')],
            ['Email', customer.get('email', 'N/A')],
        ]
        if customer.get('address'):
            customer_data.append(['Address', customer['address']])
        
        # Quote info
        created = self.quote.get('created_at', datetime.now())
        if isinstance(created, datetime):
            created = created.strftime('%Y-%m-%d')
        
        valid_until = self.quote.get('valid_until', 'N/A')
        if isinstance(valid_until, datetime):
            valid_until = valid_until.strftime('%Y-%m-%d')
        
        quote_data = [
            ['Quote Details:', ''],
            ['Date', str(created)],
            ['Valid Until', str(valid_until)],
        ]
        
        if self.quote.get('job_number'):
            quote_data.append(['Job Card', self.quote['job_number']])
        
        # Create tables
        customer_table = Table(customer_data, colWidths=[25*mm, 60*mm])
        customer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.9, 0.9, 0.9)),
            ('SPAN', (0, 0), (-1, 0)),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.grey),
            ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.lightgrey),
        ]))
        
        quote_table = Table(quote_data, colWidths=[25*mm, 60*mm])
        quote_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.9, 0.9, 0.9)),
            ('SPAN', (0, 0), (-1, 0)),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.grey),
            ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.lightgrey),
        ]))
        
        # Combine
        main_table = Table(
            [[customer_table, quote_table]],
            colWidths=[90*mm, 90*mm]
        )
        main_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(main_table)
        elements.append(Spacer(1, 6*mm))
        
        return elements
    
    def _create_vehicle_section(self):
        """Create vehicle information section."""
        elements = []
        
        vehicle = self.quote.get('vehicle', {})
        
        vehicle_info = f"{vehicle.get('year', '')} {vehicle.get('make', '')} {vehicle.get('model', '')}"
        vehicle_info += f" | Plate: {vehicle.get('license_plate', 'N/A')}"
        if vehicle.get('vin'):
            vehicle_info += f" | VIN: {vehicle['vin']}"
        
        elements.append(Paragraph(
            f"<b>Vehicle:</b> {vehicle_info}",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 6*mm))
        
        return elements
    
    def _create_items_section(self):
        """Create quote items table."""
        elements = []
        
        elements.append(Paragraph("Quote Items", self.styles['SectionHeader']))
        
        items = self.quote.get('items', [])
        
        if items:
            headers = ['#', 'Type', 'Description', 'Qty', 'Unit Price', 'Total']
            rows = []
            
            type_labels = {
                'labor': 'Labor',
                'part': 'Parts',
                'sublet': 'Sublet',
            }
            
            for i, item in enumerate(items, 1):
                item_type = type_labels.get(item.get('type', 'labor'), item.get('type', ''))
                
                # Show approval status for partial approvals
                desc = item.get('description', '')
                if item.get('is_approved') is False:
                    desc += ' [DECLINED]'
                elif item.get('is_approved') is True:
                    desc += ' [APPROVED]'
                
                rows.append([
                    str(i),
                    item_type,
                    desc,
                    str(item.get('quantity', 1)),
                    self._format_currency(item.get('unit_price', 0)),
                    self._format_currency(item.get('total', 0)),
                ])
            
            table = self._create_items_table(
                headers, rows,
                col_widths=[10*mm, 20*mm, 70*mm, 15*mm, 30*mm, 35*mm]
            )
            elements.append(table)
        else:
            elements.append(Paragraph(
                "<i>No items added</i>",
                self.styles['Normal']
            ))
        
        return elements
    
    def _create_totals_section(self):
        """Create totals section."""
        elements = []
        
        elements.append(Spacer(1, 4*mm))
        
        # Right-aligned totals table
        totals_data = [
            ['Subtotal:', self._format_currency(self.quote.get('subtotal', 0))],
        ]
        
        if self.quote.get('discount', 0) > 0:
            discount_text = f"Discount"
            if self.quote.get('discount_reason'):
                discount_text += f" ({self.quote['discount_reason']})"
            totals_data.append([
                f"{discount_text}:",
                f"-{self._format_currency(self.quote.get('discount', 0))}"
            ])
        
        if self.quote.get('tax_amount', 0) > 0:
            tax_rate = self.quote.get('tax_rate', 0)
            totals_data.append([
                f"Tax ({tax_rate}%):",
                self._format_currency(self.quote.get('tax_amount', 0))
            ])
        
        totals_data.append([
            'TOTAL:',
            self._format_currency(self.quote.get('total', 0))
        ])
        
        totals_table = Table(totals_data, colWidths=[40*mm, 40*mm])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -2), 10),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('LINEABOVE', (0, -1), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, -1), (-1, -1), colors.Color(0.95, 0.95, 0.95)),
        ]))
        
        # Wrap in outer table for right alignment
        wrapper = Table([[totals_table]], colWidths=[180*mm])
        wrapper.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
        ]))
        
        elements.append(wrapper)
        
        return elements
    
    def _create_terms_section(self):
        """Create terms and conditions section."""
        elements = []
        
        elements.append(Spacer(1, 8*mm))
        elements.append(Paragraph("Terms & Conditions", self.styles['SectionHeader']))
        
        terms = self.quote.get('terms') or """
        1. This quotation is valid for the period specified above.
        2. Prices are subject to change based on actual parts availability.
        3. Additional work discovered during repairs will be quoted separately.
        4. Payment is due upon completion of work.
        5. Parts warranty as per manufacturer terms.
        """
        
        elements.append(Paragraph(terms, self.styles['Small']))
        
        return elements
    
    def _create_approval_section(self):
        """Create approval signature section."""
        elements = []
        
        elements.append(Spacer(1, 8*mm))
        elements.append(Paragraph("Approval", self.styles['SectionHeader']))
        
        elements.append(Paragraph(
            "I hereby approve this quotation and authorize the work to proceed.",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 6*mm))
        
        sig_data = [
            ['Customer Name:', '_' * 40, 'Date:', '_' * 20],
            ['', '', '', ''],
            ['Signature:', '_' * 40, '', ''],
        ]
        
        sig_table = Table(sig_data, colWidths=[30*mm, 60*mm, 20*mm, 70*mm])
        sig_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ]))
        
        elements.append(sig_table)
        
        return elements


def generate_quote_pdf(quote, workshop_settings=None):
    """
    Generate a quote PDF.
    
    Args:
        quote: Dict containing quote data
        workshop_settings: Dict containing workshop branding settings
    
    Returns:
        bytes: PDF file content
    """
    generator = QuotePDF(quote, workshop_settings)
    return generator.generate()

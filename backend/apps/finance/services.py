"""
Finance Services - Invoice and Payment Processing

Handles invoice creation from quotes, payment processing, etc.
"""
from django.utils import timezone
from decimal import Decimal
from datetime import timedelta
from .models import Invoice, InvoiceItem, Payment


def generate_invoice_number():
    """Generate unique invoice number in format INV-YYYYMMDD-XXXX."""
    from django.db.models import Max
    import re
    
    today = timezone.now().date()
    prefix = f"INV-{today.strftime('%Y%m%d')}"
    
    # Find the last invoice number for today
    last_invoice = Invoice.objects.filter(
        invoice_number__startswith=prefix
    ).aggregate(Max('invoice_number'))
    
    last_number = last_invoice['invoice_number__max']
    
    if last_number:
        # Extract sequence number
        match = re.search(r'-(\d{4})$', last_number)
        if match:
            sequence = int(match.group(1)) + 1
        else:
            sequence = 1
    else:
        sequence = 1
    
    return f"{prefix}-{sequence:04d}"


def create_invoice_from_quote(quote, deposit_percentage=30):
    """
    Create invoice from approved quote.
    
    Args:
        quote: Quote instance (must be approved or partially_approved)
        deposit_percentage: Percentage of total required as deposit (default 30%)
    
    Returns:
        Invoice instance
    """
    if quote.status not in ['approved', 'partially_approved']:
        raise ValueError(f"Cannot create invoice from {quote.status} quote")
    
    # Check if invoice already exists
    if quote.invoices.exists():
        return quote.invoices.first()
    
    # Calculate deposit
    deposit_amount = (quote.total * Decimal(deposit_percentage)) / Decimal('100')
    
    # Create invoice
    invoice = Invoice.objects.create(
        invoice_number=generate_invoice_number(),
        quote=quote,
        job=quote.job,
        customer=quote.job.customer,
        status='draft',
        subtotal=quote.subtotal,
        tax_rate=quote.tax_rate,
        tax_amount=quote.tax_amount,
        discount_amount=quote.discount_value or Decimal('0.00'),
        total=quote.total,
        amount_paid=Decimal('0.00'),
        amount_due=quote.total,
        deposit_required=deposit_amount,
        deposit_paid=False,
        due_date=timezone.now().date() + timedelta(days=30),
        notes=f"Generated from Quote #{quote.quote_number}",
        terms="30% deposit required. Full payment due within 30 days.",
        created_by=quote.created_by
    )
    
    # Copy items from quote (only approved items)
    approved_items = quote.items.filter(is_approved=True)
    
    for quote_item in approved_items:
        InvoiceItem.objects.create(
            invoice=invoice,
            item_type=quote_item.item_type,
            description=quote_item.description or quote_item.name,
            quantity=quote_item.quantity,
            unit_price=quote_item.unit_price,
            total=quote_item.total,
            quote_item=quote_item
        )
    
    # Recalculate (should match, but ensures consistency)
    invoice.calculate_amounts()
    
    return invoice


def record_payment(invoice, amount, payment_method, payment_date=None, reference_number='', notes='', user=None):
    """
    Record payment against an invoice.
    
    Args:
        invoice: Invoice instance
        amount: Payment amount (Decimal)
        payment_method: Payment method (cash/card/transfer/check/other)
        payment_date: Date of payment (default: today)
        reference_number: Transaction reference
        notes: Payment notes
        user: User who recorded the payment
    
    Returns:
        Payment instance
    """
    from django.db.models import Max
    import re
    
    if amount <= 0:
        raise ValueError("Payment amount must be greater than 0")
    
    if amount > invoice.amount_due:
        raise ValueError(f"Payment amount {amount} exceeds amount due {invoice.amount_due}")
    
    # Generate payment number
    today = timezone.now().date()
    prefix = f"PAY-{today.strftime('%Y%m%d')}"
    
    last_payment = Payment.objects.filter(
        payment_number__startswith=prefix
    ).aggregate(Max('payment_number'))
    
    last_number = last_payment['payment_number__max']
    
    if last_number:
        match = re.search(r'-(\d{4})$', last_number)
        sequence = int(match.group(1)) + 1 if match else 1
    else:
        sequence = 1
    
    payment_number = f"{prefix}-{sequence:04d}"
    
    # Create payment
    payment = Payment.objects.create(
        invoice=invoice,
        payment_number=payment_number,
        amount=amount,
        payment_method=payment_method,
        payment_date=payment_date or timezone.now().date(),
        reference_number=reference_number,
        notes=notes,
        created_by=user
    )
    
    # Update invoice
    invoice.amount_paid += amount
    invoice.amount_due = invoice.total - invoice.amount_paid
    
    # Update deposit status
    if invoice.amount_paid >= invoice.deposit_required and not invoice.deposit_paid:
        invoice.deposit_paid = True
    
    # Update invoice status
    if invoice.amount_due == 0:
        invoice.status = 'paid'
        invoice.paid_date = payment_date or timezone.now().date()
    elif invoice.amount_paid > 0:
        invoice.status = 'partially_paid'
    
    invoice.save()
    
    return payment


def calculate_deposit(total_amount, percentage=30):
    """Calculate deposit amount (default 30%)."""
    return (Decimal(total_amount) * Decimal(percentage)) / Decimal('100')

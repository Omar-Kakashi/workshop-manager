# Gulf & Middle East Regional Adaptations

## 📋 Overview

This document defines all regional adaptations required for the Workshop Manager app to operate effectively in Gulf Cooperation Council (GCC) countries and the broader Middle East region.

---

## 🌍 Supported Countries & Regions

### Primary Markets (GCC)

| Country | Code | Currency | VAT % | Weekend | Time Zone |
|---------|------|----------|-------|---------|-----------|
| United Arab Emirates | AE | AED | 5% | Fri-Sat | UTC+4 |
| Saudi Arabia | SA | SAR | 15% | Fri-Sat | UTC+3 |
| Qatar | QA | QAR | 0% | Fri-Sat | UTC+3 |
| Kuwait | KW | KWD | 0% | Fri-Sat | UTC+3 |
| Bahrain | BH | BHD | 10% | Fri-Sat | UTC+3 |
| Oman | OM | OMR | 5% | Fri-Sat | UTC+4 |

### Secondary Markets

| Country | Code | Currency | VAT % | Weekend | Time Zone |
|---------|------|----------|-------|---------|-----------|
| Egypt | EG | EGP | 14% | Fri-Sat | UTC+2 |
| Jordan | JO | JOD | 16% | Fri-Sat | UTC+3 |
| Lebanon | LB | LBP | 11% | Sat-Sun | UTC+2 |
| Iraq | IQ | IQD | 0% | Fri-Sat | UTC+3 |
| Pakistan | PK | PKR | 17% | Sat-Sun | UTC+5 |

---

## 💰 Currency Specifications

### Currency Details

| Currency | Symbol | Decimal Places | Subunit | Format Example |
|----------|--------|---------------|---------|----------------|
| AED | د.إ | 2 | Fils | 1,234.56 د.إ |
| SAR | ر.س | 2 | Halala | ر.س 1,234.56 |
| QAR | ر.ق | 2 | Dirham | 1,234.56 ر.ق |
| KWD | د.ك | 3 | Fils | 1,234.567 د.ك |
| BHD | د.ب | 3 | Fils | 1,234.567 د.ب |
| OMR | ر.ع | 3 | Baisa | 1,234.567 ر.ع |
| EGP | ج.م | 2 | Piastre | 1,234.56 ج.م |
| USD | $ | 2 | Cent | $1,234.56 |

### Currency Database Model

```python
# core_currency
class Currency(models.Model):
    code = models.CharField(max_length=3, primary_key=True)  # ISO 4217
    name = models.CharField(max_length=50)
    name_ar = models.CharField(max_length=50)
    symbol = models.CharField(max_length=10)
    symbol_ar = models.CharField(max_length=10)
    decimal_places = models.PositiveSmallIntegerField(default=2)
    subunit_name = models.CharField(max_length=20)
    subunit_name_ar = models.CharField(max_length=20)
    symbol_position = models.CharField(
        max_length=10,
        choices=[('before', 'Before'), ('after', 'After')],
        default='before'
    )
    thousand_separator = models.CharField(max_length=1, default=',')
    decimal_separator = models.CharField(max_length=1, default='.')
    is_active = models.BooleanField(default=True)
```

### Currency Formatting Service

```python
# core/services/currency_service.py

class CurrencyService:
    @staticmethod
    def format_amount(amount, currency_code, locale='en'):
        """
        Format currency amount based on currency and locale
        """
        currency = Currency.objects.get(code=currency_code)
        
        # Round to correct decimal places
        rounded = round(amount, currency.decimal_places)
        
        # Format with separators
        if currency.decimal_places == 3:
            formatted = f"{rounded:,.3f}"
        else:
            formatted = f"{rounded:,.2f}"
        
        # Apply locale-specific separators
        if locale == 'ar':
            # Arabic numerals option
            formatted = formatted.replace(',', '٬').replace('.', '٫')
            symbol = currency.symbol_ar
        else:
            symbol = currency.symbol
        
        # Position symbol
        if currency.symbol_position == 'before':
            return f"{symbol}{formatted}"
        else:
            return f"{formatted} {symbol}"
    
    @staticmethod
    def format_amount_words(amount, currency_code, locale='ar'):
        """
        Convert amount to words (for checks/invoices)
        Example: 1,234.56 AED → "One thousand two hundred thirty-four dirhams and fifty-six fils"
        """
        # Implementation for Arabic/English amount to words
        pass
```

---

## 🕌 Islamic Calendar & Ramadan Support

### Ramadan Mode

During Ramadan, working hours typically change across the Gulf region.

```python
# tenants_ramadan_settings
class RamadanSettings(models.Model):
    tenant = models.OneToOneField('tenants.Tenant', on_delete=models.CASCADE)
    
    # Ramadan detection
    auto_detect_ramadan = models.BooleanField(default=True)
    ramadan_start_date = models.DateField(null=True)  # Manual override
    ramadan_end_date = models.DateField(null=True)
    
    # Working hours during Ramadan
    ramadan_work_start = models.TimeField(default='09:00')
    ramadan_work_end = models.TimeField(default='15:00')  # Shorter day
    ramadan_evening_start = models.TimeField(null=True)  # For split shifts
    ramadan_evening_end = models.TimeField(null=True)
    
    # Appointment adjustments
    reduce_appointments_by = models.PositiveIntegerField(default=30)  # % reduction
    
    is_enabled = models.BooleanField(default=True)
```

### Islamic Date Display

```python
# core/utils/hijri.py

from hijri_converter import Hijri, Gregorian

def get_hijri_date(gregorian_date):
    """Convert Gregorian date to Hijri"""
    hijri = Gregorian(
        gregorian_date.year,
        gregorian_date.month,
        gregorian_date.day
    ).to_hijri()
    return {
        'year': hijri.year,
        'month': hijri.month,
        'month_name': hijri.month_name(),
        'month_name_ar': hijri.month_name('ar'),
        'day': hijri.day,
        'formatted': f"{hijri.day} {hijri.month_name()} {hijri.year}",
        'formatted_ar': f"{hijri.day} {hijri.month_name('ar')} {hijri.year}"
    }

def is_ramadan():
    """Check if current date is during Ramadan"""
    hijri = Gregorian.today().to_hijri()
    return hijri.month == 9  # Ramadan is 9th month
```

### Holiday Calendar

```python
# core_holiday
class Holiday(models.Model):
    country_code = models.CharField(max_length=2)
    name = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100)
    date = models.DateField()  # For fixed holidays
    is_islamic = models.BooleanField(default=False)  # Hijri-based
    hijri_month = models.PositiveSmallIntegerField(null=True)  # For Islamic holidays
    hijri_day = models.PositiveSmallIntegerField(null=True)
    duration_days = models.PositiveSmallIntegerField(default=1)
    is_public = models.BooleanField(default=True)
    affects_working_hours = models.BooleanField(default=True)

# Common Gulf Holidays:
# - Eid Al-Fitr (1 Shawwal) - 3-4 days
# - Eid Al-Adha (10 Dhul Hijjah) - 4 days
# - Islamic New Year (1 Muharram)
# - Prophet's Birthday (12 Rabi Al-Awwal)
# - UAE National Day (Dec 2)
# - Saudi National Day (Sep 23)
# - Qatar National Day (Dec 18)
# - Kuwait National Day (Feb 25)
# - Bahrain National Day (Dec 16)
# - Oman National Day (Nov 18)
```

---

## 🔤 Language & Localization

### Supported Languages

| Language | Code | Direction | Primary Markets |
|----------|------|-----------|-----------------|
| English | en | LTR | All |
| Arabic | ar | RTL | All |
| Urdu | ur | RTL | UAE, Saudi, Qatar |
| Hindi | hi | LTR | UAE, Qatar, Kuwait |
| Malayalam | ml | LTR | UAE, Saudi, Qatar |
| Tagalog | tl | LTR | UAE, Saudi, Qatar |

### RTL (Right-to-Left) Implementation

```javascript
// frontend/src/i18n/rtl.ts

export const RTL_LANGUAGES = ['ar', 'ur', 'fa', 'he'];

export const applyRTL = (language: string) => {
  const isRTL = RTL_LANGUAGES.includes(language);
  document.documentElement.dir = isRTL ? 'rtl' : 'ltr';
  document.documentElement.lang = language;
  
  // Update Tailwind classes
  if (isRTL) {
    document.body.classList.add('rtl');
  } else {
    document.body.classList.remove('rtl');
  }
};

// Tailwind RTL utilities (tailwind.config.js)
// Uses tailwindcss-rtl plugin
// Examples:
// - ml-4 becomes mr-4 in RTL automatically
// - text-left becomes text-right
// - Use ltr: and rtl: prefixes for explicit control
```

### Arabic Typography

```css
/* frontend/src/styles/arabic.css */

/* Arabic-specific font stack */
.font-arabic {
  font-family: 'IBM Plex Sans Arabic', 'Noto Sans Arabic', 'Tahoma', sans-serif;
}

/* Arabic number rendering */
.arabic-numerals {
  font-feature-settings: "numr" 1;
  /* Or use CSS to convert: */
}

/* Proper line height for Arabic */
[lang="ar"] {
  line-height: 1.8;
  letter-spacing: 0;
}

/* Invoice/formal documents */
.document-arabic {
  font-family: 'Amiri', 'Traditional Arabic', serif;
}
```

### Translation Keys Structure

```json
// frontend/src/i18n/locales/ar.json
{
  "common": {
    "save": "حفظ",
    "cancel": "إلغاء",
    "delete": "حذف",
    "edit": "تعديل",
    "search": "بحث",
    "filter": "تصفية",
    "export": "تصدير",
    "print": "طباعة"
  },
  "customers": {
    "title": "العملاء",
    "add_customer": "إضافة عميل",
    "customer_type": {
      "individual": "فرد",
      "company": "شركة"
    },
    "fields": {
      "first_name": "الاسم الأول",
      "last_name": "اسم العائلة",
      "phone": "رقم الهاتف",
      "email": "البريد الإلكتروني",
      "company_name": "اسم الشركة",
      "tax_id": "الرقم الضريبي"
    }
  },
  "vehicles": {
    "title": "المركبات",
    "add_vehicle": "إضافة مركبة",
    "fields": {
      "make": "الشركة المصنعة",
      "model": "الموديل",
      "year": "سنة الصنع",
      "vin": "رقم الهيكل",
      "license_plate": "رقم اللوحة",
      "color": "اللون",
      "mileage": "عداد الكيلومترات"
    },
    "damage_marker": {
      "title": "تحديد الأضرار",
      "views": {
        "front": "أمامي",
        "back": "خلفي",
        "left": "جانب أيسر",
        "right": "جانب أيمن",
        "top": "علوي"
      },
      "severity": {
        "minor": "بسيط",
        "moderate": "متوسط",
        "severe": "شديد"
      }
    }
  },
  "jobs": {
    "title": "أوامر العمل",
    "job_card": "بطاقة العمل",
    "status": {
      "pending": "قيد الانتظار",
      "checked_in": "تم الاستلام",
      "pre_inspection": "الفحص المبدئي",
      "quote_sent": "تم إرسال العرض",
      "waiting_approval": "بانتظار الموافقة",
      "approved": "تمت الموافقة",
      "parts_ordering": "طلب القطع",
      "in_progress": "قيد التنفيذ",
      "work_completed": "اكتمل العمل",
      "quality_check": "فحص الجودة",
      "ready": "جاهز للتسليم",
      "delivered": "تم التسليم",
      "on_hold": "معلق",
      "waiting_parts": "بانتظار القطع",
      "cancelled": "ملغي"
    }
  },
  "notifications": {
    "vehicle_checked_in": "تم استلام مركبتك {{plate}} في الورشة",
    "quote_ready": "عرض السعر جاهز لمركبتك {{plate}}. المبلغ: {{amount}}",
    "quote_approved": "شكراً لموافقتك. بدأنا العمل على مركبتك {{plate}}",
    "work_completed": "اكتمل العمل على مركبتك {{plate}}. يمكنك استلامها الآن",
    "supplementary_quote": "تم اكتشاف عمل إضافي لمركبتك {{plate}}. يرجى مراجعة العرض الإضافي"
  }
}
```

---

## 📱 Phone Number Formats

### Country Phone Formats

| Country | Code | Format | Example |
|---------|------|--------|---------|
| UAE | +971 | +971 XX XXX XXXX | +971 50 123 4567 |
| Saudi | +966 | +966 XX XXX XXXX | +966 50 123 4567 |
| Qatar | +974 | +974 XXXX XXXX | +974 5012 3456 |
| Kuwait | +965 | +965 XXXX XXXX | +965 5012 3456 |
| Bahrain | +973 | +973 XXXX XXXX | +973 3312 3456 |
| Oman | +968 | +968 XXXX XXXX | +968 9212 3456 |
| Egypt | +20 | +20 XX XXX XXXX | +20 10 123 4567 |

### Phone Validation

```python
# core/validators/phone.py

import phonenumbers
from phonenumbers import NumberParseException

COUNTRY_PHONE_PATTERNS = {
    'AE': {
        'mobile_prefixes': ['50', '52', '54', '55', '56', '58'],
        'landline_prefixes': ['2', '3', '4', '6', '7', '9'],
        'length': 9,
    },
    'SA': {
        'mobile_prefixes': ['50', '53', '54', '55', '56', '57', '58', '59'],
        'landline_prefixes': ['1'],
        'length': 9,
    },
    # ... other countries
}

def validate_gulf_phone(phone_number, country_code='AE'):
    """
    Validate phone number for Gulf countries
    Returns: (is_valid, formatted_number, phone_type)
    """
    try:
        # Parse the number
        parsed = phonenumbers.parse(phone_number, country_code)
        
        # Check if valid
        if not phonenumbers.is_valid_number(parsed):
            return False, None, None
        
        # Format to international
        formatted = phonenumbers.format_number(
            parsed, 
            phonenumbers.PhoneNumberFormat.INTERNATIONAL
        )
        
        # Determine type
        number_type = phonenumbers.number_type(parsed)
        phone_type = 'mobile' if number_type == phonenumbers.PhoneNumberType.MOBILE else 'landline'
        
        return True, formatted, phone_type
        
    except NumberParseException:
        return False, None, None


def format_phone_for_whatsapp(phone_number, country_code='AE'):
    """
    Format phone for WhatsApp API (no + or spaces)
    """
    is_valid, formatted, _ = validate_gulf_phone(phone_number, country_code)
    if is_valid:
        return formatted.replace('+', '').replace(' ', '').replace('-', '')
    return None
```

---

## 🏢 Business Registration & Tax

### Tax Registration Numbers

| Country | Name | Format | Example |
|---------|------|--------|---------|
| UAE | TRN | 15 digits | 100123456789012 |
| Saudi | VAT Number | 15 digits | 300000000000003 |
| Bahrain | VAT Number | 13+ characters | 000-0000-00-00000 |
| Oman | VAT Number | 8 characters | OM1234567 |

### Invoice Requirements by Country

```python
# UAE Tax Invoice Requirements
UAE_INVOICE_REQUIREMENTS = {
    'mandatory_fields': [
        'supplier_name',
        'supplier_trn',
        'supplier_address',
        'buyer_name',
        'buyer_trn',  # If B2B and VAT registered
        'invoice_date',
        'invoice_number',
        'line_items',  # Description, qty, unit price
        'taxable_amount',
        'vat_amount',
        'total_amount',
        'currency',
    ],
    'simplified_threshold': 10000,  # AED - above this, full invoice required
    'languages': ['en', 'ar'],  # Both required
}

# Saudi Tax Invoice Requirements (ZATCA)
SAUDI_INVOICE_REQUIREMENTS = {
    'mandatory_fields': [
        'seller_name',
        'seller_vat_number',
        'invoice_date',
        'invoice_time',  # Required in Saudi
        'invoice_number',
        'line_items',
        'total_excluding_vat',
        'vat_amount',
        'total_including_vat',
    ],
    'qr_code_required': True,  # ZATCA QR code mandatory
    'e_invoicing_required': True,  # Phase 2: E-invoicing
    'simplified_threshold': 1000,  # SAR
}
```

### E-Invoicing (Saudi Arabia - ZATCA)

```python
# integrations/zatca/client.py

class ZATCAClient:
    """
    Integration with Saudi Arabia's ZATCA e-invoicing system
    Required for all Saudi workshops from 2024
    """
    
    def __init__(self, tenant):
        self.tenant = tenant
        self.api_base = 'https://api.zatca.gov.sa/einvoicing'
        self.credentials = tenant.zatca_credentials
    
    def generate_invoice_xml(self, invoice):
        """Generate UBL 2.1 XML for ZATCA"""
        pass
    
    def generate_qr_code(self, invoice):
        """
        Generate ZATCA-compliant QR code containing:
        - Seller name
        - VAT number
        - Invoice datetime
        - Total with VAT
        - VAT amount
        """
        import base64
        from tlv import TLV
        
        tlv_data = TLV()
        tlv_data.add(1, invoice.tenant.company_name)
        tlv_data.add(2, invoice.tenant.vat_number)
        tlv_data.add(3, invoice.created_at.isoformat())
        tlv_data.add(4, str(invoice.total))
        tlv_data.add(5, str(invoice.tax_amount))
        
        return base64.b64encode(tlv_data.encode()).decode()
    
    def submit_invoice(self, invoice):
        """Submit invoice to ZATCA for clearance"""
        pass
    
    def get_clearance_status(self, invoice_uuid):
        """Check invoice clearance status"""
        pass
```

---

## 📍 Address Formats

### Gulf Address Structure

```python
# customers_address
class Address(models.Model):
    # UAE/Gulf specific fields
    building_name = models.CharField(max_length=100, blank=True)
    building_number = models.CharField(max_length=20, blank=True)
    street = models.CharField(max_length=200)
    area = models.CharField(max_length=100)  # District/Area
    city = models.CharField(max_length=100)
    emirate_state = models.CharField(max_length=100)  # Emirate for UAE
    po_box = models.CharField(max_length=20, blank=True)  # Common in Gulf
    country = models.CharField(max_length=2)  # ISO country code
    
    # Coordinates for maps
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True)
    
    # Plus Code (What3Words alternative used in UAE)
    plus_code = models.CharField(max_length=20, blank=True)
    makani_number = models.CharField(max_length=20, blank=True)  # UAE Makani
    
    def format_address(self, locale='en'):
        """Format address for display"""
        if locale == 'ar':
            return self._format_arabic()
        return self._format_english()
    
    def _format_english(self):
        parts = []
        if self.building_name:
            parts.append(self.building_name)
        if self.building_number:
            parts.append(f"Building {self.building_number}")
        parts.append(self.street)
        parts.append(self.area)
        parts.append(self.city)
        if self.po_box:
            parts.append(f"P.O. Box {self.po_box}")
        parts.append(self.emirate_state)
        return ', '.join(parts)
```

---

## 🚗 Vehicle Specifications

### Common Makes in Gulf Market

```python
GULF_POPULAR_MAKES = [
    # Japanese (Most Popular)
    {'name': 'Toyota', 'name_ar': 'تويوتا', 'popularity': 1},
    {'name': 'Nissan', 'name_ar': 'نيسان', 'popularity': 2},
    {'name': 'Honda', 'name_ar': 'هوندا', 'popularity': 3},
    {'name': 'Mitsubishi', 'name_ar': 'ميتسوبيشي', 'popularity': 4},
    {'name': 'Mazda', 'name_ar': 'مازدا', 'popularity': 5},
    {'name': 'Lexus', 'name_ar': 'لكزس', 'popularity': 6},
    {'name': 'Infiniti', 'name_ar': 'إنفينيتي', 'popularity': 7},
    
    # Korean
    {'name': 'Hyundai', 'name_ar': 'هيونداي', 'popularity': 8},
    {'name': 'Kia', 'name_ar': 'كيا', 'popularity': 9},
    {'name': 'Genesis', 'name_ar': 'جينيسيس', 'popularity': 10},
    
    # American
    {'name': 'Ford', 'name_ar': 'فورد', 'popularity': 11},
    {'name': 'Chevrolet', 'name_ar': 'شيفروليه', 'popularity': 12},
    {'name': 'GMC', 'name_ar': 'جي إم سي', 'popularity': 13},
    {'name': 'Jeep', 'name_ar': 'جيب', 'popularity': 14},
    {'name': 'Dodge', 'name_ar': 'دودج', 'popularity': 15},
    {'name': 'Cadillac', 'name_ar': 'كاديلاك', 'popularity': 16},
    
    # German
    {'name': 'Mercedes-Benz', 'name_ar': 'مرسيدس بنز', 'popularity': 17},
    {'name': 'BMW', 'name_ar': 'بي إم دبليو', 'popularity': 18},
    {'name': 'Audi', 'name_ar': 'أودي', 'popularity': 19},
    {'name': 'Volkswagen', 'name_ar': 'فولكس فاجن', 'popularity': 20},
    {'name': 'Porsche', 'name_ar': 'بورش', 'popularity': 21},
    
    # British
    {'name': 'Land Rover', 'name_ar': 'لاند روفر', 'popularity': 22},
    {'name': 'Range Rover', 'name_ar': 'رينج روفر', 'popularity': 23},
    {'name': 'Jaguar', 'name_ar': 'جاكوار', 'popularity': 24},
    {'name': 'Bentley', 'name_ar': 'بنتلي', 'popularity': 25},
    {'name': 'Rolls-Royce', 'name_ar': 'رولز رويس', 'popularity': 26},
    
    # Chinese (Growing)
    {'name': 'Chery', 'name_ar': 'شيري', 'popularity': 27},
    {'name': 'Geely', 'name_ar': 'جيلي', 'popularity': 28},
    {'name': 'MG', 'name_ar': 'إم جي', 'popularity': 29},
    {'name': 'BYD', 'name_ar': 'بي واي دي', 'popularity': 30},
]
```

### License Plate Formats

| Country | Format | Example |
|---------|--------|---------|
| UAE (Dubai) | Letter Category + Number | A 12345 |
| UAE (Abu Dhabi) | Number + Category | 1 12345 |
| UAE (Sharjah) | Number only | 12345 |
| Saudi Arabia | Arabic letters + Numbers | أ ب ج 1234 |
| Qatar | 5-6 digit number | 123456 |
| Kuwait | Arabic + Numbers | ك ت أ 123 |
| Bahrain | 5-6 digit number | 123456 |
| Oman | Muscat/Region + Number | 12345 A |

```python
# vehicles/validators.py

LICENSE_PLATE_PATTERNS = {
    'AE_DXB': r'^[A-Z]\s*\d{1,5}$',  # Dubai: A 12345
    'AE_AUH': r'^\d{1,2}\s*\d{1,5}$',  # Abu Dhabi: 1 12345
    'AE_SHJ': r'^\d{1,5}$',  # Sharjah: 12345
    'SA': r'^[\u0600-\u06FF]{3}\s*\d{1,4}$',  # Saudi: Arabic letters + numbers
    'QA': r'^\d{5,6}$',  # Qatar: 5-6 digits
    'KW': r'^[\u0600-\u06FF]{3}\s*\d{1,3}$',  # Kuwait
    'BH': r'^\d{5,6}$',  # Bahrain
    'OM': r'^\d{1,5}\s*[A-Z]$',  # Oman
}

def validate_license_plate(plate, country_code):
    import re
    pattern = LICENSE_PLATE_PATTERNS.get(country_code)
    if pattern:
        return bool(re.match(pattern, plate.strip()))
    return True  # Allow if pattern not defined
```

---

## 👤 Customer Titles & Naming

### Title Options

```python
CUSTOMER_TITLES = {
    'en': [
        ('mr', 'Mr.'),
        ('mrs', 'Mrs.'),
        ('ms', 'Ms.'),
        ('dr', 'Dr.'),
        ('eng', 'Eng.'),
        ('prof', 'Prof.'),
        ('sheikh', 'Sheikh'),
        ('hh', 'H.H.'),  # His Highness
        ('he', 'H.E.'),  # His Excellency
    ],
    'ar': [
        ('mr', 'السيد'),
        ('mrs', 'السيدة'),
        ('ms', 'الآنسة'),
        ('dr', 'الدكتور'),
        ('eng', 'المهندس'),
        ('prof', 'الأستاذ'),
        ('sheikh', 'الشيخ'),
        ('hh', 'سمو'),
        ('he', 'سعادة'),
    ]
}
```

### Name Order

```python
# Arabic names: First name + Father's name + Family name
# Example: Mohammed Ahmed Al Maktoum

class CustomerNameService:
    @staticmethod
    def format_full_name(customer, locale='en'):
        if locale == 'ar':
            # Arabic format: Title + First + Father + Family
            parts = [
                customer.get_title_display(),
                customer.first_name,
                customer.father_name,
                customer.family_name or customer.last_name,
            ]
        else:
            # Western format: Title + First + Last
            parts = [
                customer.get_title_display(),
                customer.first_name,
                customer.last_name,
            ]
        return ' '.join(filter(None, parts))
```

---

## 🗄️ Database Schema

```python
# tenants_regional_settings
class RegionalSettings(models.Model):
    tenant = models.OneToOneField('tenants.Tenant', on_delete=models.CASCADE)
    
    # Location
    country_code = models.CharField(max_length=2, default='AE')
    city = models.CharField(max_length=100)
    timezone = models.CharField(max_length=50, default='Asia/Dubai')
    
    # Currency & Tax
    currency_code = models.CharField(max_length=3, default='AED')
    vat_rate = models.DecimalField(max_digits=5, decimal_places=2, default=5.00)
    vat_registration_number = models.CharField(max_length=50, blank=True)
    vat_registration_date = models.DateField(null=True)
    
    # Working Hours (Normal)
    work_week_start = models.PositiveSmallIntegerField(default=0)  # 0=Sunday
    work_week_end = models.PositiveSmallIntegerField(default=4)  # 4=Thursday
    weekend_days = models.JSONField(default=list)  # [5, 6] = Fri, Sat
    work_start_time = models.TimeField(default='08:00')
    work_end_time = models.TimeField(default='18:00')
    break_start_time = models.TimeField(null=True)  # Optional break
    break_end_time = models.TimeField(null=True)
    
    # Language
    primary_language = models.CharField(max_length=5, default='en')
    secondary_language = models.CharField(max_length=5, default='ar')
    rtl_enabled = models.BooleanField(default=True)
    
    # Date/Time Formats
    date_format = models.CharField(max_length=20, default='DD/MM/YYYY')
    time_format = models.CharField(max_length=10, default='12h')  # 12h or 24h
    show_hijri_date = models.BooleanField(default=False)
    
    # Number Formats
    use_arabic_numerals = models.BooleanField(default=False)  # ٠١٢٣٤٥٦٧٨٩
    thousand_separator = models.CharField(max_length=1, default=',')
    decimal_separator = models.CharField(max_length=1, default='.')
    
    # Customer Preferences
    available_titles = models.JSONField(default=list)  # Subset of all titles
    require_phone_country_code = models.BooleanField(default=True)
    default_phone_country_code = models.CharField(max_length=5, default='+971')
    
    # Invoice Settings
    invoice_language = models.CharField(
        max_length=10, 
        choices=[('en', 'English'), ('ar', 'Arabic'), ('both', 'Both')],
        default='both'
    )
    show_amount_in_words = models.BooleanField(default=True)
    show_qr_code = models.BooleanField(default=True)
    
    # Ramadan
    ramadan_mode_enabled = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

---

## 🔌 Regional Integrations

### WhatsApp Business API

Primary communication channel in Gulf region.

```python
# integrations/whatsapp/config.py

WHATSAPP_CONFIG = {
    'AE': {
        'provider': 'meta',  # Meta Business API
        'fallback_provider': 'twilio',
    },
    'SA': {
        'provider': 'meta',
        'templates_language': 'ar',  # Arabic templates preferred
    }
}
```

### Insurance Companies (by Country)

```python
# UAE Top Insurance Companies
UAE_INSURANCE_COMPANIES = [
    'Oman Insurance Company',
    'AXA Gulf',
    'Orient Insurance',
    'Dubai Insurance Company',
    'Al Ain Ahlia Insurance',
    'Salama Islamic Insurance',
    'ADNIC',
    'RSA Insurance',
    'Noor Takaful',
    'Daman Health',
]

# Saudi Top Insurance Companies
SAUDI_INSURANCE_COMPANIES = [
    'Tawuniya',
    'Bupa Arabia',
    'Malath Insurance',
    'Alrajhi Takaful',
    'Medgulf',
    'Walaa Insurance',
    'Al Sagr Insurance',
    'ACIG',
]
```

### Fleet Management Companies

```python
# Common fleet customers in Gulf
FLEET_COMPANIES = [
    'Hertz',
    'Budget',
    'Avis',
    'Sixt',
    'Thrifty',
    'Europcar',
    'Al Futtaim',
    'Emirates Transport',
    'Careem',
    'Uber',
    'Dubai Taxi',
]
```

---

## ✅ Implementation Checklist

### Phase 1 (Required for Launch)
- [x] Multi-currency support (AED, SAR, QAR primary)
- [x] VAT calculations by country
- [x] Arabic language support
- [x] RTL layout
- [x] Gulf phone number validation
- [x] Bilingual invoices
- [x] Weekend configuration (Fri-Sat)
- [x] Gulf timezone support

### Phase 2 (Post-Launch)
- [ ] Ramadan mode
- [ ] Islamic date display
- [ ] Holiday calendar
- [ ] ZATCA e-invoicing (Saudi)
- [ ] WhatsApp template messages
- [ ] Insurance company integration
- [ ] Fleet account management

### Phase 3 (Enhancement)
- [ ] Additional languages (Urdu, Hindi)
- [ ] Arabic voice recognition
- [ ] Makani/Plus code address lookup
- [ ] VIN decoding for GCC-spec vehicles
- [ ] Arabic OCR for documents

---

## 🔗 References

- UAE Federal Tax Authority: https://tax.gov.ae
- Saudi ZATCA: https://zatca.gov.sa
- ISO 4217 Currency Codes
- CLDR (Common Locale Data Repository)
- Hijri Calendar Algorithms


# Company Configuration for Invoice Generation
# Netherlands-based company details
#
# INSTRUCTIONS:
# 1. Copy this file and rename it to 'config.py'
# 2. Replace all placeholder values with your actual company information
# 3. Never commit config.py to version control (it's in .gitignore)

COMPANY_INFO = {
    "name": "Your Company Name B.V.",
    "address": "Your Street Address 123",
    "postal_code": "1234 AB",
    "city": "Amsterdam",
    "country": "Netherlands",
    "kvk_number": "12345678",  # Dutch Chamber of Commerce number
    "btw_number": "NL123456789B01",  # Dutch VAT number
    "iban": "NL00BANK0123456789",
    "bic": "BANKNNL2A",
    "bank_name": "Your Bank Name",
    "account_name": "Your Name",
    "email": "your.email@company.nl",
    "phone": "+31 00 1234 5678",
}

# Default BTW (VAT) percentage in Netherlands
BTW_PERCENTAGE = 21.0  # Standard Dutch VAT rate

# Alternative BTW rates (for reference)
BTW_RATES = {
    "standard": 21.0,  # Standard rate
    "reduced": 9.0,    # Reduced rate (food, medicines, etc.)
    "zero": 0.0,       # Zero rate (exports, etc.)
}

# Invoice settings
INVOICE_PREFIX = "INV"
CURRENCY = "EUR"
CURRENCY_SYMBOL = "€"

# Payment terms
PAYMENT_TERMS_DAYS = 30

# File paths
CSV_FILE_PATH = "invoices_audit.csv"
PDF_OUTPUT_DIR = "invoices"

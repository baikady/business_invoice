"""
Email Generator Module
Generates professional email templates for invoice communication
"""

import os
from datetime import datetime
from config import COMPANY_INFO, CURRENCY_SYMBOL, PAYMENT_TERMS_DAYS


def generate_email_template(
    customer_name: str,
    invoice_number: str,
    invoice_date: str,
    due_date: str,
    total_amount: float,
    services_description: str = "",
    language: str = "english"
) -> str:
    """
    Generate a professional email template for sending invoices.
    
    Args:
        customer_name: Name of the customer/company
        invoice_number: Invoice reference number
        invoice_date: Date of the invoice
        due_date: Payment due date
        total_amount: Total invoice amount
        services_description: Brief description of services
        language: 'english', 'dutch', or 'both'
    
    Returns:
        Formatted email text
    """
    
    if language == "dutch":
        return _generate_dutch_email(
            customer_name, invoice_number, invoice_date, 
            due_date, total_amount, services_description
        )
    elif language == "both":
        return _generate_bilingual_email(
            customer_name, invoice_number, invoice_date, 
            due_date, total_amount, services_description
        )
    else:
        return _generate_english_email(
            customer_name, invoice_number, invoice_date, 
            due_date, total_amount, services_description
        )


def _generate_english_email(
    customer_name: str,
    invoice_number: str,
    invoice_date: str,
    due_date: str,
    total_amount: float,
    services_description: str
) -> str:
    """Generate English email template."""
    
    email = f"""Subject: Invoice {invoice_number} from {COMPANY_INFO['name']}

Dear {customer_name},

I hope this email finds you well.

Please find attached invoice {invoice_number} dated {invoice_date} for the services provided.

Invoice Details:
- Invoice Number: {invoice_number}
- Invoice Date: {invoice_date}
- Due Date: {due_date}
- Total Amount: {CURRENCY_SYMBOL} {total_amount:,.2f}
{f"- Services: {services_description}" if services_description else ""}

Payment Details:
- Bank: {COMPANY_INFO.get('bank_name', 'N26')}
- Account Name: {COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
- IBAN: {COMPANY_INFO['iban']}
- BIC/SWIFT: {COMPANY_INFO['bic']}
- Payment Reference: {invoice_number}

Please ensure payment is made by {due_date}. Kindly include the invoice number as the payment reference.

If you have any questions regarding this invoice, please don't hesitate to contact me.

Thank you for your business!

Best regards,

{COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
{COMPANY_INFO['name']}
{COMPANY_INFO['email']}
{COMPANY_INFO['phone']}
"""
    return email


def _generate_dutch_email(
    customer_name: str,
    invoice_number: str,
    invoice_date: str,
    due_date: str,
    total_amount: float,
    services_description: str
) -> str:
    """Generate Dutch email template."""
    
    email = f"""Onderwerp: Factuur {invoice_number} van {COMPANY_INFO['name']}

Beste {customer_name},

Hierbij stuur ik u factuur {invoice_number} gedateerd {invoice_date} voor de geleverde diensten.

Factuurgegevens:
- Factuurnummer: {invoice_number}
- Factuurdatum: {invoice_date}
- Vervaldatum: {due_date}
- Totaalbedrag: {CURRENCY_SYMBOL} {total_amount:,.2f}
{f"- Diensten: {services_description}" if services_description else ""}

Betalingsgegevens:
- Bank: {COMPANY_INFO.get('bank_name', 'N26')}
- Rekeninghouder: {COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
- IBAN: {COMPANY_INFO['iban']}
- BIC/SWIFT: {COMPANY_INFO['bic']}
- Betalingsreferentie: {invoice_number}

Gelieve de betaling voor {due_date} te voldoen. Vermeld het factuurnummer bij uw betaling.

Mocht u vragen hebben over deze factuur, neem dan gerust contact met mij op.

Bedankt voor uw vertrouwen!

Met vriendelijke groet,

{COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
{COMPANY_INFO['name']}
{COMPANY_INFO['email']}
{COMPANY_INFO['phone']}
"""
    return email


def _generate_bilingual_email(
    customer_name: str,
    invoice_number: str,
    invoice_date: str,
    due_date: str,
    total_amount: float,
    services_description: str
) -> str:
    """Generate bilingual (Dutch/English) email template."""
    
    email = f"""Subject: Invoice {invoice_number} - {COMPANY_INFO['name']}

(Nederlandse versie hieronder / Dutch version below)

Dear {customer_name},

Please find attached invoice {invoice_number} dated {invoice_date} for the services provided.

Invoice Details:
- Invoice Number: {invoice_number}
- Invoice Date: {invoice_date}
- Due Date: {due_date}
- Total Amount: {CURRENCY_SYMBOL} {total_amount:,.2f}
{f"- Services: {services_description}" if services_description else ""}

Payment Details:
- Bank: {COMPANY_INFO.get('bank_name', 'N26')}
- Account Name: {COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
- IBAN: {COMPANY_INFO['iban']}
- BIC/SWIFT: {COMPANY_INFO['bic']}
- Payment Reference: {invoice_number}

Please ensure payment is made by {due_date}. Kindly include the invoice number as the payment reference.

If you have any questions, please don't hesitate to contact me.

Thank you for your business!

Best regards,

{COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
{COMPANY_INFO['name']}
{COMPANY_INFO['email']}
{COMPANY_INFO['phone']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
NEDERLANDSE VERSIE / DUTCH VERSION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Onderwerp: Factuur {invoice_number} - {COMPANY_INFO['name']}

Beste {customer_name},

Hierbij stuur ik u factuur {invoice_number} gedateerd {invoice_date} voor de geleverde diensten.

Factuurgegevens:
- Factuurnummer: {invoice_number}
- Factuurdatum: {invoice_date}
- Vervaldatum: {due_date}
- Totaalbedrag: {CURRENCY_SYMBOL} {total_amount:,.2f}
{f"- Diensten: {services_description}" if services_description else ""}

Betalingsgegevens:
- Bank: {COMPANY_INFO.get('bank_name', 'N26')}
- Rekeninghouder: {COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
- IBAN: {COMPANY_INFO['iban']}
- BIC/SWIFT: {COMPANY_INFO['bic']}
- Betalingsreferentie: {invoice_number}

Gelieve de betaling voor {due_date} te voldoen. Vermeld het factuurnummer bij uw betaling.

Mocht u vragen hebben, neem dan gerust contact met mij op.

Bedankt voor uw vertrouwen!

Met vriendelijke groet,

{COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
{COMPANY_INFO['name']}
{COMPANY_INFO['email']}
{COMPANY_INFO['phone']}
"""
    return email


def generate_email_with_llm(
    customer_name: str,
    invoice_number: str,
    invoice_date: str,
    due_date: str,
    total_amount: float,
    services_description: str,
    tone: str = "professional",
    additional_context: str = "",
    api_key: str = None
) -> str:
    """
    Generate a personalized email using Groq LLM API.
    
    Requires a Groq API key (free tier available at console.groq.com)
    """
    
    if not api_key:
        return "Error: Groq API key is required. Get one free at https://console.groq.com"
    
    try:
        from groq import Groq
        
        client = Groq(api_key=api_key)
        
        prompt = f"""Generate a professional email for sending an invoice to a client. 

Company Details:
- Company Name: {COMPANY_INFO['name']}
- Contact Person: {COMPANY_INFO.get('account_name', '')}
- Email: {COMPANY_INFO['email']}
- Phone: {COMPANY_INFO['phone']}

Invoice Details:
- Customer Name: {customer_name}
- Invoice Number: {invoice_number}
- Invoice Date: {invoice_date}
- Due Date: {due_date}
- Total Amount: {CURRENCY_SYMBOL} {total_amount:,.2f}
- Services: {services_description}

Payment Details:
- Bank: {COMPANY_INFO.get('bank_name', 'N26')}
- Account Name: {COMPANY_INFO.get('account_name', COMPANY_INFO['name'])}
- IBAN: {COMPANY_INFO['iban']}
- BIC/SWIFT: {COMPANY_INFO['bic']}

Tone: {tone}
{f"Additional context: {additional_context}" if additional_context else ""}

IMPORTANT FORMAT REQUIREMENT:
Generate the email in BILINGUAL format with the following structure:
1. Start with "(Nederlandse versie hieronder / Dutch version below)" at the top
2. Write the COMPLETE email in ENGLISH first
3. Add a separator line: "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
4. Add "NEDERLANDSE VERSIE / DUTCH VERSION" header
5. Write the COMPLETE email in DUTCH after that

The email should include:
1. A clear subject line (English only at the top)
2. Professional greeting
3. Brief mention of the attached invoice
4. Key invoice details
5. Payment instructions with IBAN and payment reference
6. Polite closing with contact details

Keep it concise but warm and professional. Both versions should be complete standalone emails."""

        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional business communication assistant. Generate clear, concise, and professional bilingual emails (English and Dutch) for invoice communication. Always provide complete English version first, followed by complete Dutch version."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.1-8b-instant",  # Free model on Groq
            temperature=0.7,
            max_tokens=2000  # Increased for bilingual output
        )
        
        return chat_completion.choices[0].message.content
        
    except ImportError:
        return "Error: Please install the groq package: pip install groq"
    except Exception as e:
        return f"Error generating email with LLM: {str(e)}"


def save_email_to_file(email_content: str, invoice_number: str, output_dir: str = "emails") -> str:
    """Save email content to a text file."""
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    filename = f"email_{invoice_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(email_content)
    
    return filepath

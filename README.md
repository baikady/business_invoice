# 🧾 Business Invoice Generator

A professional invoice generation application for Netherlands-based companies built with Streamlit.

## Features

- ✅ **Create Professional Invoices** - Generate PDF invoices with Dutch/English bilingual support
- ✅ **Multiple BTW Rates** - Standard (21%), Reduced (9%), and Zero (0%) rates
- ✅ **Audit Trail** - All invoices saved to CSV for accounting/auditing
- ✅ **Email Generator** - Generate professional email templates (Template-based or AI-powered)
- ✅ **Invoice Management** - View, search, and delete invoices
- ✅ **Payment References** - Auto-generated payment reference numbers

## Screenshots

*Add screenshots of your application here*

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/business_invoice.git
   cd business_invoice
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**
   
   Windows:
   ```bash
   .venv\Scripts\activate
   ```
   
   macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure your company details**
   ```bash
   # Copy the sample configuration file
   cp config.sample.py config.py
   
   # Edit config.py with your company information
   # (Use your preferred text editor)
   ```

6. **Configure environment variables (optional - for AI email generation)**
   ```bash
   # Copy the sample environment file
   cp .env.sample .env
   
   # Edit .env and add your Groq API key
   # Get a free key at https://console.groq.com
   ```

## Usage

### Running the Application

**Windows:**
```bash
# Double-click run_app.bat
# OR run from command line:
.venv\Scripts\streamlit run app.py
```

**macOS/Linux:**
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Creating an Invoice

1. Go to the **📝 Create Invoice** tab
2. Fill in customer details
3. Add service/product line items
4. Click **Generate Invoice**
5. Download the PDF

### Generating Email Templates

1. Go to the **📧 Email Generator** tab
2. Select an existing invoice
3. Choose language (English, Dutch, or Bilingual)
4. Click **Generate Email**
5. Copy or download the email text

## Configuration

### Company Information (`config.py`)

Edit the following fields with your company details:

| Field | Description |
|-------|-------------|
| `name` | Your company name |
| `address` | Street address |
| `postal_code` | Dutch postal code (e.g., 1234 AB) |
| `city` | City name |
| `kvk_number` | KVK (Chamber of Commerce) number |
| `btw_number` | BTW (VAT) number |
| `iban` | Bank account IBAN |
| `bic` | Bank BIC/SWIFT code |
| `bank_name` | Name of your bank |
| `account_name` | Account holder name |
| `email` | Contact email |
| `phone` | Contact phone |

### Environment Variables (`.env`)

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | API key for AI-powered email generation | Optional |

## Project Structure

```
business_invoice/
├── app.py                  # Main Streamlit application
├── config.py               # Your company configuration (git-ignored)
├── config.sample.py        # Sample configuration template
├── invoice_generator.py    # PDF invoice generation module
├── email_generator.py      # Email template generation module
├── requirements.txt        # Python dependencies
├── run_app.bat            # Windows batch file to run app
├── .env                    # Environment variables (git-ignored)
├── .env.sample            # Sample environment file
├── .gitignore             # Git ignore rules
├── invoices/              # Generated PDF invoices (git-ignored)
├── emails/                # Saved email templates (git-ignored)
└── invoices_audit.csv     # Invoice audit log (git-ignored)
```

## Dutch Tax Information

This application supports Dutch BTW (VAT) rates:

| Rate | Percentage | Usage |
|------|------------|-------|
| Standard | 21% | Most goods and services |
| Reduced | 9% | Food, medicines, books, etc. |
| Zero | 0% | Exports, international services |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

If you have any questions or issues, please open an issue on GitHub.

---

Made with ❤️ for Netherlands-based freelancers and small businesses

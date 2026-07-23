"""
Invoice Generator Application
Streamlit-based invoice generation for Netherlands companies
"""

import streamlit as st
import pandas as pd
from datetime import datetime, date
import os
import csv
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from config import (
    COMPANY_INFO, 
    BTW_RATES, 
    BTW_PERCENTAGE,
    CSV_FILE_PATH, 
    INVOICE_PREFIX,
    CURRENCY_SYMBOL,
    PAYMENT_TERMS_DAYS,
    CURRENCIES,
)
from invoice_generator import create_invoice_pdf, get_invoice_totals
from email_generator import generate_email_template, generate_email_with_llm, save_email_to_file


def get_currency_symbol(currency_code: str) -> str:
    """Return the UI symbol for a currency code."""
    return CURRENCIES.get(currency_code, CURRENCIES["EUR"])["symbol"]


def format_amount(amount: float, currency_code: str) -> str:
    """Format an amount with its correct currency symbol."""
    sym = get_currency_symbol(currency_code)
    return f"{sym} {amount:,.2f}"


def revenue_summary(df: pd.DataFrame) -> str:
    """Build a compact per-currency revenue string, e.g. '€ 1,200.00 | ₹ 45,000.00'"""
    if df.empty or 'currency' not in df.columns:
        return "—"
    parts = []
    for cur, group in df.groupby('currency'):
        parts.append(format_amount(group['total_amount'].sum(), cur))
    return "  |  ".join(parts)


def init_csv():
    """Initialize CSV file with headers if it doesn't exist."""
    if not os.path.exists(CSV_FILE_PATH):
        with open(CSV_FILE_PATH, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'invoice_number',
                'payment_reference',
                'invoice_date',
                'due_date',
                'customer_name',
                'customer_address',
                'customer_postal_code',
                'customer_city',
                'customer_country',
                'customer_btw_number',
                'services_description',
                'subtotal',
                'btw_amount',
                'total_amount',
                'currency',
                'status',
                'created_at'
            ])


def get_next_invoice_number():
    """Generate the next invoice number based on existing records."""
    if not os.path.exists(CSV_FILE_PATH):
        return f"{INVOICE_PREFIX}-{datetime.now().strftime('%Y%m%d')}-00001"
    
    try:
        df = pd.read_csv(CSV_FILE_PATH)
        if df.empty:
            return f"{INVOICE_PREFIX}-{datetime.now().strftime('%Y%m%d')}-00001"
        
        # Get the last invoice number and increment
        last_invoice = df['invoice_number'].iloc[-1]
        last_number = int(last_invoice.split('-')[-1])
        new_number = last_number + 1
        return f"{INVOICE_PREFIX}-{datetime.now().strftime('%Y%m%d')}-{new_number:05d}"
    except Exception:
        return f"{INVOICE_PREFIX}-{datetime.now().strftime('%Y%m%d')}-00001"


def save_invoice_to_csv(invoice_data: dict):
    """Save invoice data to CSV for auditing."""
    init_csv()
    
    with open(CSV_FILE_PATH, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            invoice_data['invoice_number'],
            invoice_data['payment_reference'],
            invoice_data['invoice_date'],
            invoice_data['due_date'],
            invoice_data['customer_name'],
            invoice_data['customer_address'],
            invoice_data['customer_postal_code'],
            invoice_data['customer_city'],
            invoice_data['customer_country'],
            invoice_data['customer_btw_number'],
            invoice_data['services_description'],
            invoice_data['subtotal'],
            invoice_data['btw_amount'],
            invoice_data['total_amount'],
            invoice_data['currency'],
            invoice_data['status'],
            invoice_data['created_at']
        ])


def delete_invoice(invoice_number: str) -> bool:
    """Delete an invoice from CSV and remove the PDF file."""
    try:
        # Read current CSV
        df = pd.read_csv(CSV_FILE_PATH)
        
        # Check if invoice exists
        if invoice_number not in df['invoice_number'].values:
            return False
        
        # Remove the row from dataframe
        df = df[df['invoice_number'] != invoice_number]
        
        # Save updated CSV
        df.to_csv(CSV_FILE_PATH, index=False)
        
        # Delete PDF file if it exists
        from config import PDF_OUTPUT_DIR
        pdf_path = os.path.join(PDF_OUTPUT_DIR, f"{invoice_number}.pdf")
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        
        return True
    except Exception as e:
        st.error(f"Error deleting invoice: {str(e)}")
        return False


def main():
    st.set_page_config(
        page_title="Invoice Generator - Netherlands",
        page_icon="🧾",
        layout="wide"
    )
    
    # Custom CSS
    st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            color: #2C3E50;
            margin-bottom: 2rem;
        }
        .company-info {
            background-color: #F8F9FA;
            padding: 1rem;
            border-radius: 0.5rem;
            border-left: 4px solid #2C3E50;
        }
        .success-box {
            background-color: #D4EDDA;
            padding: 1rem;
            border-radius: 0.5rem;
            border-left: 4px solid #28A745;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<p class="main-header">🧾 Invoice Generator</p>', unsafe_allow_html=True)
    st.markdown("*Professional invoice generation for Netherlands-based companies*")
    
    # Sidebar with company info
    with st.sidebar:
        st.header("🏢 Company Information")
        st.markdown(f"""
        <div class="company-info">
        <b>{COMPANY_INFO['name']}</b><br/>
        {COMPANY_INFO['address']}<br/>
        {COMPANY_INFO['postal_code']} {COMPANY_INFO['city']}<br/>
        {COMPANY_INFO['country']}<br/><br/>
        <b>KVK:</b> {COMPANY_INFO['kvk_number']}<br/>
        <b>BTW:</b> {COMPANY_INFO['btw_number']}<br/>
        <b>IBAN:</b> {COMPANY_INFO['iban']}
        </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        st.header("⚙️ Settings")
        st.info(f"Default BTW Rate: {BTW_PERCENTAGE}%")
        st.info(f"Payment Terms: {PAYMENT_TERMS_DAYS} days")
        
        st.divider()
        st.header("📊 Quick Stats")
        if os.path.exists(CSV_FILE_PATH):
            try:
                df = pd.read_csv(CSV_FILE_PATH)
                st.metric("Total Invoices", len(df))
                if not df.empty:
                    # Show revenue per currency separately
                    for cur, group in df.groupby('currency'):
                        sym = get_currency_symbol(cur)
                        st.metric(f"Revenue ({cur})", f"{sym} {group['total_amount'].sum():,.2f}")
            except Exception:
                st.write("No invoices yet")
        else:
            st.write("No invoices yet")
    
    # Main content - tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Create Invoice", "📋 View Invoices", "📧 Email Generator", "⚙️ Company Settings"])
    
    with tab1:
        create_invoice_tab()
    
    with tab2:
        view_invoices_tab()
    
    with tab3:
        email_generator_tab()
    
    with tab4:
        company_settings_tab()


def create_invoice_tab():
    """Tab for creating new invoices."""
    st.header("Create New Invoice")
    
    # Invoice details
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📅 Invoice Details")
        invoice_number = st.text_input(
            "Invoice Number",
            value=get_next_invoice_number(),
            help="Auto-generated invoice number"
        )
        invoice_date = st.date_input(
            "Invoice Date",
            value=date.today(),
            help="Date of the invoice"
        )
        # Currency selector
        currency_options = list(CURRENCIES.keys())
        selected_currency = st.selectbox(
            "Currency",
            options=currency_options,
            format_func=lambda c: f"{CURRENCIES[c]['symbol']} {c} — {CURRENCIES[c]['name']}",
            help="EUR uses your Netherlands bank details. INR uses India bank details from config.py."
        )
        currency_sym = CURRENCIES[selected_currency]["symbol"]
    
    with col2:
        st.subheader("👤 Customer Information")
        customer_name = st.text_input("Customer Name", placeholder="Company Name B.V.")
        customer_address = st.text_input("Address", placeholder="Street Address 123")
        
        col2a, col2b = st.columns(2)
        with col2a:
            customer_postal_code = st.text_input("Postal Code", placeholder="1234 AB")
        with col2b:
            customer_city = st.text_input("City", placeholder="Amsterdam")
        
        customer_country = st.text_input("Country", value="Netherlands")
        customer_btw_number = st.text_input(
            "Customer BTW Number",
            placeholder="NL123456789B01",
            help="Required for B2B invoices within EU"
        )
    
    st.divider()
    
    # Services section
    st.subheader("📦 Services / Products")
    
    # Initialize session state for services
    if 'services' not in st.session_state:
        st.session_state.services = [{'description': '', 'quantity': 1, 'unit_price': 0.0, 'btw_rate': BTW_PERCENTAGE, 'discount': 0.0}]
    
    # Display existing services
    services_to_remove = []
    
    for i, service in enumerate(st.session_state.services):
        col1, col2, col3, col4, col5, col6 = st.columns([4, 1, 2, 2, 1, 1])
        
        with col1:
            st.session_state.services[i]['description'] = st.text_input(
                "Description",
                value=service['description'],
                key=f"desc_{i}",
                placeholder="Service or product description"
            )
        
        with col2:
            st.session_state.services[i]['quantity'] = st.number_input(
                "Qty",
                min_value=1,
                value=service['quantity'],
                key=f"qty_{i}"
            )
        
        with col3:
            st.session_state.services[i]['unit_price'] = st.number_input(
                f"Unit Price ({currency_sym})",
                min_value=0.0,
                value=float(service['unit_price']),
                step=0.01,
                key=f"price_{i}"
            )

        with col4:
            st.session_state.services[i]['discount'] = st.number_input(
                f"Discount ({currency_sym})",
                min_value=0.0,
                value=float(service.get('discount', 0.0)),
                step=0.01,
                key=f"discount_{i}",
                help="Leave as 0 if no discount. Shown on invoice only when > 0."
            )
        
        with col5:
            btw_options = list(BTW_RATES.keys())
            btw_values = list(BTW_RATES.values())
            default_idx = btw_values.index(service['btw_rate']) if service['btw_rate'] in btw_values else 0
            
            selected_btw = st.selectbox(
                "BTW",
                options=btw_options,
                index=default_idx,
                key=f"btw_{i}",
                format_func=lambda x: f"{BTW_RATES[x]}%"
            )
            st.session_state.services[i]['btw_rate'] = BTW_RATES[selected_btw]
        
        with col6:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if st.button("🗑️", key=f"remove_{i}", help="Remove this line"):
                services_to_remove.append(i)
    
    # Remove marked services
    for i in sorted(services_to_remove, reverse=True):
        st.session_state.services.pop(i)
    
    # Add new service button
    if st.button("➕ Add Line Item"):
        st.session_state.services.append({
            'description': '',
            'quantity': 1,
            'unit_price': 0.0,
            'btw_rate': BTW_PERCENTAGE,
            'discount': 0.0,
        })
        st.rerun()
    
    st.divider()
    
    # Calculate and display totals
    valid_services = [s for s in st.session_state.services if s['description'] and s['unit_price'] > 0]
    
    if valid_services:
        totals = get_invoice_totals(valid_services)
        
        if totals['discount'] > 0:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Gross Subtotal", f"{currency_sym} {sum(s['quantity']*s['unit_price'] for s in valid_services):,.2f}")
            with col2:
                st.metric("Discount", f"- {currency_sym} {totals['discount']:,.2f}")
            with col3:
                st.metric("BTW/VAT", f"{currency_sym} {totals['btw']:,.2f}")
            with col4:
                st.metric("Total", f"{currency_sym} {totals['total']:,.2f}")
        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Subtotal", f"{currency_sym} {totals['subtotal']:,.2f}")
            with col2:
                st.metric("BTW/VAT", f"{currency_sym} {totals['btw']:,.2f}")
            with col3:
                st.metric("Total", f"{currency_sym} {totals['total']:,.2f}")
    
    st.divider()
    
    # Notes
    notes = st.text_area(
        "Additional Notes",
        placeholder="Any additional information or notes for the invoice...",
        help="These notes will appear on the invoice"
    )
    
    # Generate Invoice Button
    st.divider()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_btn = st.button(
            "🧾 Generate Invoice",
            type="primary",
            use_container_width=True
        )
    
    if generate_btn:
        # Validation
        if not valid_services:
            st.error("❌ Please add at least one service/product with description and price")
            return
        
        try:
            # Generate PDF
            invoice_datetime = datetime.combine(invoice_date, datetime.min.time())
            
            pdf_path = create_invoice_pdf(
                invoice_number=invoice_number,
                invoice_date=invoice_datetime,
                customer_name=customer_name,
                customer_address=customer_address,
                customer_postal_code=customer_postal_code,
                customer_city=customer_city,
                customer_country=customer_country,
                customer_btw_number=customer_btw_number,
                services=valid_services,
                notes=notes,
                currency=selected_currency,
            )
            
            # Calculate totals
            totals = get_invoice_totals(valid_services)
            
            # Create services description for CSV
            services_desc = "; ".join([
                f"{s['description']} (x{s['quantity']} @ {get_currency_symbol(selected_currency)}{s['unit_price']})"
                for s in valid_services
            ])
            
            # Save to CSV
            from datetime import timedelta
            due_date = invoice_datetime + timedelta(days=PAYMENT_TERMS_DAYS)
            
            invoice_data = {
                'invoice_number': invoice_number,
                'payment_reference': invoice_number,
                'invoice_date': invoice_date.strftime('%Y-%m-%d'),
                'due_date': due_date.strftime('%Y-%m-%d'),
                'customer_name': customer_name,
                'customer_address': customer_address,
                'customer_postal_code': customer_postal_code,
                'customer_city': customer_city,
                'customer_country': customer_country,
                'customer_btw_number': customer_btw_number,
                'services_description': services_desc,
                'subtotal': round(totals['subtotal'], 2),
                'btw_amount': round(totals['btw'], 2),
                'total_amount': round(totals['total'], 2),
                'currency': selected_currency,
                'status': 'created',
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            save_invoice_to_csv(invoice_data)
            
            # Success message
            st.success(f"✅ Invoice {invoice_number} created successfully!")
            
            # Download button
            with open(pdf_path, 'rb') as f:
                pdf_bytes = f.read()
            
            st.download_button(
                label="📥 Download Invoice PDF",
                data=pdf_bytes,
                file_name=f"{invoice_number}.pdf",
                mime="application/pdf",
                type="primary"
            )
            
            # Clear services for next invoice
            st.session_state.services = [{'description': '', 'quantity': 1, 'unit_price': 0.0, 'btw_rate': BTW_PERCENTAGE, 'discount': 0.0}]
            
        except Exception as e:
            st.error(f"❌ Error generating invoice: {str(e)}")


def view_invoices_tab():
    """Tab for viewing existing invoices."""
    st.header("Invoice History")
    
    if not os.path.exists(CSV_FILE_PATH):
        st.info("📭 No invoices created yet. Create your first invoice in the 'Create Invoice' tab.")
        return
    
    try:
        df = pd.read_csv(CSV_FILE_PATH)
        
        if df.empty:
            st.info("📭 No invoices created yet. Create your first invoice in the 'Create Invoice' tab.")
            return
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            search_term = st.text_input("🔍 Search by customer or invoice number")
        with col2:
            if 'invoice_date' in df.columns:
                date_filter = st.date_input("📅 Filter by date", value=None)
            else:
                date_filter = None
        with col3:
            status_filter = st.selectbox("📊 Status", ["All", "created", "paid", "overdue"])
        
        # Apply filters
        filtered_df = df.copy()
        
        if search_term:
            mask = (
                filtered_df['customer_name'].str.contains(search_term, case=False, na=False) |
                filtered_df['invoice_number'].str.contains(search_term, case=False, na=False)
            )
            filtered_df = filtered_df[mask]
        
        if status_filter != "All":
            filtered_df = filtered_df[filtered_df['status'] == status_filter]
        
        # Display summary metrics — split by currency so EUR and INR are never mixed
        currencies_in_view = filtered_df['currency'].unique() if 'currency' in filtered_df.columns else ['EUR']

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Invoices", len(filtered_df))
        with col2:
            st.metric("Currencies", ", ".join(sorted(currencies_in_view)))

        # One row of metrics per currency
        for cur in sorted(currencies_in_view):
            cur_df = filtered_df[filtered_df['currency'] == cur]
            sym = get_currency_symbol(cur)
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.metric(f"{cur} Invoices", len(cur_df))
            with c2:
                st.metric(f"{cur} Revenue", f"{sym} {cur_df['total_amount'].sum():,.2f}")
            with c3:
                st.metric(f"{cur} BTW", f"{sym} {cur_df['btw_amount'].sum():,.2f}")
            with c4:
                avg = cur_df['total_amount'].mean() if len(cur_df) > 0 else 0
                st.metric(f"{cur} Avg", f"{sym} {avg:,.2f}")
        
        st.divider()
        
        # Display invoices table
        display_columns = [
            'invoice_number', 'invoice_date', 'customer_name',
            'total_amount', 'currency', 'status'
        ]
        
        # Only show columns that exist
        display_columns = [col for col in display_columns if col in filtered_df.columns]
        
        st.dataframe(
            filtered_df[display_columns].sort_values('invoice_date', ascending=False),
            use_container_width=True,
            hide_index=True
        )
        
        st.divider()
        
        # Delete Invoice Section
        st.subheader("🗑️ Delete Invoice")
        
        # Initialize session state for delete confirmation
        if 'delete_confirm' not in st.session_state:
            st.session_state.delete_confirm = None
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            invoice_options = filtered_df['invoice_number'].tolist()
            selected_invoice = st.selectbox(
                "Select invoice to delete",
                options=[""] + invoice_options,
                format_func=lambda x: "-- Select an invoice --" if x == "" else x
            )
        
        with col2:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if selected_invoice:
                if st.session_state.delete_confirm == selected_invoice:
                    # Show confirmation buttons
                    col_yes, col_no = st.columns(2)
                    with col_yes:
                        if st.button("✅ Yes, Delete", type="primary", use_container_width=True):
                            if delete_invoice(selected_invoice):
                                st.success(f"✅ Invoice {selected_invoice} deleted successfully!")
                                st.session_state.delete_confirm = None
                                st.rerun()
                            else:
                                st.error("Failed to delete invoice.")
                    with col_no:
                        if st.button("❌ Cancel", use_container_width=True):
                            st.session_state.delete_confirm = None
                            st.rerun()
                else:
                    if st.button("🗑️ Delete", type="secondary", use_container_width=True):
                        st.session_state.delete_confirm = selected_invoice
                        st.rerun()
        
        # Show confirmation warning
        if st.session_state.delete_confirm:
            st.warning(f"⚠️ Are you sure you want to delete invoice **{st.session_state.delete_confirm}**? This will remove the PDF file and the CSV entry. This action cannot be undone!")
        
        st.divider()
        
        # Export options
        st.subheader("📤 Export Data")
        col1, col2 = st.columns(2)
        
        with col1:
            csv_data = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download as CSV",
                data=csv_data,
                file_name=f"invoices_export_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        
        with col2:
            # Show audit file path
            st.info(f"📁 Audit file location: `{os.path.abspath(CSV_FILE_PATH)}`")
        
    except Exception as e:
        st.error(f"Error loading invoices: {str(e)}")


def email_generator_tab():
    """Tab for generating email templates for invoices."""
    st.header("📧 Email Generator")
    st.markdown("*Generate professional email text to send along with your invoices*")
    
    # Check if there are any invoices
    if not os.path.exists(CSV_FILE_PATH):
        st.info("📭 No invoices created yet. Create an invoice first to generate an email.")
        return
    
    try:
        df = pd.read_csv(CSV_FILE_PATH)
        if df.empty:
            st.info("📭 No invoices created yet. Create an invoice first to generate an email.")
            return
    except Exception:
        st.error("Error reading invoices.")
        return
    
    # Step 1: Select Invoice
    st.subheader("Step 1: 📋 Select Invoice")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        invoice_options = df['invoice_number'].tolist()
        selected_invoice = st.selectbox(
            "Choose an invoice",
            options=invoice_options,
            index=len(invoice_options) - 1  # Default to most recent
        )
    
    # Get invoice details
    invoice_row = df[df['invoice_number'] == selected_invoice].iloc[0]
    
    with col2:
        # Display invoice summary in a compact format
        st.markdown(
            f"**Customer:** {invoice_row['customer_name']} | "
            f"**Date:** {invoice_row['invoice_date']} | "
            f"**Due:** {invoice_row['due_date']} | "
            f"**Amount:** {format_amount(invoice_row['total_amount'], invoice_row.get('currency', 'EUR'))}"
        )
    
    st.divider()
    
    # Step 2: Email Options
    st.subheader("Step 2: ⚙️ Email Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        email_method = st.radio(
            "Generation Method",
            options=["📝 Template-based (Instant)", "🤖 AI-powered (Groq LLM)"],
            help="Template-based works instantly. AI-powered requires a free Groq API key."
        )
    
    with col2:
        language = st.selectbox(
            "Language",
            options=["english", "dutch", "both"],
            format_func=lambda x: {"english": "🇬🇧 English", "dutch": "🇳🇱 Dutch", "both": "🌐 Bilingual (English + Dutch)"}[x]
        )
    
    # AI options (only shown if AI method selected)
    groq_api_key = None
    tone = "professional"
    additional_context = ""
    
    if "AI-powered" in email_method:
        with col3:
            tone = st.selectbox(
                "Email Tone",
                options=["professional", "friendly", "formal", "casual"],
                index=0
            )
        
        st.markdown("**🤖 AI Settings**")
        col_ai1, col_ai2 = st.columns([1, 2])
        
        with col_ai1:
            # Load API key from environment variable
            env_api_key = os.getenv("GROQ_API_KEY", "")
            
            groq_api_key = st.text_input(
                "Groq API Key",
                value=env_api_key,
                type="password",
                help="Loaded from .env file. You can also paste a different key here."
            )
            
            if env_api_key:
                st.success("✅ API key loaded from .env file")
            elif not groq_api_key:
                st.info("💡 Get free key at [console.groq.com](https://console.groq.com)")
        
        with col_ai2:
            additional_context = st.text_input(
                "Additional Context (optional)",
                placeholder="E.g., 'First-time client', 'Long-term partner', 'Follow-up project'...",
                help="Any additional context to personalize the email"
            )
    
    st.divider()
    
    # Step 3: Generate Button
    st.subheader("Step 3: 🚀 Generate")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_btn = st.button("✨ Generate Email", type="primary", use_container_width=True)
    
    if generate_btn:
        with st.spinner("Generating email..."):
            if "Template-based" in email_method:
                email_content = generate_email_template(
                    customer_name=invoice_row['customer_name'],
                    invoice_number=selected_invoice,
                    invoice_date=invoice_row['invoice_date'],
                    due_date=invoice_row['due_date'],
                    total_amount=invoice_row['total_amount'],
                    services_description=invoice_row.get('services_description', ''),
                    language=language,
                    currency=invoice_row.get('currency', 'EUR'),
                )
            else:
                if not groq_api_key:
                    st.error("❌ Please enter your Groq API key")
                    email_content = None
                else:
                    email_content = generate_email_with_llm(
                        customer_name=invoice_row['customer_name'],
                        invoice_number=selected_invoice,
                        invoice_date=invoice_row['invoice_date'],
                        due_date=invoice_row['due_date'],
                        total_amount=invoice_row['total_amount'],
                        services_description=invoice_row.get('services_description', ''),
                        tone=tone,
                        additional_context=additional_context,
                        api_key=groq_api_key,
                        currency=invoice_row.get('currency', 'EUR'),
                    )
            
            if email_content:
                st.session_state.generated_email = email_content
                st.session_state.email_invoice = selected_invoice
    
    # Step 4: Generated Email Output
    if 'generated_email' in st.session_state and st.session_state.generated_email:
        st.divider()
        st.subheader("Step 4: ✉️ Your Email (Ready to Copy)")
        
        email_text = st.text_area(
            "Email Content (you can edit before copying)",
            value=st.session_state.generated_email,
            height=400,
            key="email_display"
        )
        
        # Action buttons in a row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.info("💡 Ctrl+A then Ctrl+C to copy")
        
        with col2:
            # Save to file
            if st.button("💾 Save to File", use_container_width=True):
                filepath = save_email_to_file(
                    email_text,
                    st.session_state.get('email_invoice', 'unknown')
                )
                st.success(f"✅ Saved!")
        
        with col3:
            # Download as text file
            st.download_button(
                label="📥 Download .txt",
                data=email_text,
                file_name=f"email_{st.session_state.get('email_invoice', 'invoice')}.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with col4:
            # Clear button
            if st.button("🗑️ Clear", use_container_width=True):
                st.session_state.generated_email = None
                st.session_state.email_invoice = None
                st.rerun()
    
    st.divider()
    
    # Quick tips section
    with st.expander("💡 Tips for Sending Invoices"):
        st.markdown("""
        **Best Practices:**
        1. Always attach the PDF invoice to your email
        2. Use a clear subject line with the invoice number
        3. Send from your business email address
        4. Request a read receipt for important invoices
        5. Follow up if payment is not received by the due date
        
        **Checklist before sending:**
        - [ ] Invoice PDF attached
        - [ ] Customer name spelled correctly
        - [ ] Payment details are accurate
        - [ ] Due date is clearly mentioned
        - [ ] Your contact information is included
        """)


def company_settings_tab():
    """Tab for viewing/updating company settings."""
    st.header("Company Settings")
    
    st.warning("⚠️ To update company settings, please edit the `config.py` file directly.")
    
    st.subheader("Current Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Company Details**")
        st.write(f"**Name:** {COMPANY_INFO['name']}")
        st.write(f"**Address:** {COMPANY_INFO['address']}")
        st.write(f"**Postal Code:** {COMPANY_INFO['postal_code']}")
        st.write(f"**City:** {COMPANY_INFO['city']}")
        st.write(f"**Country:** {COMPANY_INFO['country']}")
        st.write(f"**Email:** {COMPANY_INFO['email']}")
        st.write(f"**Phone:** {COMPANY_INFO['phone']}")
    
    with col2:
        st.markdown("**Financial Details**")
        st.write(f"**KVK Number:** {COMPANY_INFO['kvk_number']}")
        st.write(f"**BTW Number:** {COMPANY_INFO['btw_number']}")
        st.write(f"**IBAN:** {COMPANY_INFO['iban']}")
        st.write(f"**BIC/SWIFT:** {COMPANY_INFO['bic']}")
    
    st.divider()
    
    st.subheader("BTW Rates")
    btw_df = pd.DataFrame([
        {"Type": "Standard (Standaard)", "Rate": "21%", "Description": "Default rate for most goods and services"},
        {"Type": "Reduced (Verlaagd)", "Rate": "9%", "Description": "Food, medicines, books, etc."},
        {"Type": "Zero (Nul)", "Rate": "0%", "Description": "Exports, international services"},
    ])
    st.table(btw_df)
    
    st.divider()
    
    st.subheader("File Locations")
    st.write(f"**Invoice PDFs:** `{os.path.abspath('invoices')}`")
    st.write(f"**Audit CSV:** `{os.path.abspath(CSV_FILE_PATH)}`")


if __name__ == "__main__":
    main()

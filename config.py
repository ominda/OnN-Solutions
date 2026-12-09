# ─────────────────────────────────────────────
#  Business Configuration — update when ready
# ─────────────────────────────────────────────

BUSINESS = {
    "name":    "O&amp;N Business Solutions",
    "address": "No 570, Union Place, Colombo 02, Sri Lanka",
    "phone":   "+94 716288272",
    "email":   "contact@on.solutions.com",
    "website": "on.solutions.com",
    "tax_no":  "1234567",
}

INVOICE = {
    "currency":       "USD",
    "tax_rate":       0.15,          # 15%
    "payment_terms":  "Due on Receipt",
    "logo_path":      "logo.jpg",
    "output_folder":  "invoices",
    "counter_file":   "invoice_counter.txt",
    "invoice_prefix": "INV",
}

BANK = {
    "bank_name":      "Commercial Bank",
    "account_name":   "O and N Business Solutions",
    "account_number": "12345678",
    "branch":         "Colombo 07",
    "branch_code":    "0007",
    "swift_bic":      "CIS0012OX",
    # "iban":         "",   # Uncomment and fill when applicable (mainly for European transfers)
}

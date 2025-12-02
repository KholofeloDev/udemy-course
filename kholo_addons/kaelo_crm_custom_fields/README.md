# 📌 Kaelo CRM Custom Fields (Odoo 17) — README

Extend the **CRM Lead** model and related views in Odoo 17 with **Kaelo-specific business processes**.  

This module (`kaelo_crm_custom_fields`) introduces **custom fields, constraints, product group tagging, tabbed form views, and group-based access controls** to streamline Kaelo’s CRM pipeline.

---

## 1) Module Info

* **Name:** Kaelo CRM Custom Fields  
* **Version:** 17.0.1.0.0  
* **Depends:** `crm`, `base`, `contacts`, `product`  
* **Models:** Inherits `crm.lead`, `product.template`  
* **Views:** Inherits CRM Lead form, Product form  

---

## 2) Install

1. Copy the module folder into your addons path (e.g., `/mnt/kaelo_addons/kaelo_crm_custom_fields`).  
2. In Odoo, activate **Developer Mode**.  
3. Go to **Apps → Update Apps List**.  
4. Install **Kaelo CRM Custom Fields**.  

**Upgrade note:** If you change fields or views, click **Upgrade** on the module to apply updates.

---

## 3) Features

### 3.1 CRM Lead Extensions
- **Ownership & Roles**
  - `user_id` → relabeled as **BDC (Salesperson)**.
  - `x_bdc_lead_id` → secondary **BDC (Lead)** (must differ from Salesperson).
  - `x_crm_owner_id` → **CRM Owner** (restricted to *Kaelo CRM Team* group).
  - `x_quote_generated_by_id` → **Person Who Generate Quote** (restricted to *Kaelo Quote Generators* group).

- **Intermediary & Broker Information**
  - `x_intermediary_house_id` (company contact).
  - `x_intermediary_id` (individual contact) + `x_intermediary_email`.
  - Standard `partner_id` for the customer.

- **Product Classification**
  - `x_product_group_ids`: many2many to **Kaelo Product Groups** (custom model).
  - `x_product_id`: product template filtered by selected groups.
  - `x_regional_split` (free text).
  - `source_id` (lead source).

- **Premiums & Revenue**
  - `x_first_invoice_premium`, `x_individual_premium_ex_vat` (monetary).
  - `x_total_policyholders` computed dynamically from quotations/order lines.

- **Dates**
  - Allocation, quote, requote, selling, negotiating, effective, cold, closed year.
  - Automatic stamping of certain dates when stage changes.

- **Splits**
  - `x_bdc_lead_split`, `x_bdc_sub1_id/split`, `x_bdc_sub2_id/split`.

- **Misc**
  - `x_cold_comment`, `x_business_type`, `x_opportunity_type`, `x_transaction_id`, `x_unique_id`.

---

### 3.2 Product Groups
- New model: `kaelo.product.group` (examples: Gap, Health, Group Funeral).  
- Linked to `product.template` via many2many field `x_kaelo_group_ids`.  
- Enables filtering of products in CRM lead form by selected groups.  

---

### 3.3 Views
- **CRM Lead Form** adds new tabs:
  - *Kaelo BDC Info*
  - *Kaelo Broker Info*
  - *Kaelo Products Details*
  - *Kaelo Sales Info*
  - *Kaelo Misc Info*
  - *Kaelo Notes & Splits*
- **Product Form**: adds *Kaelo Product Groups* many2many field.

---

### 3.4 Security
- Groups:
  - **Kaelo CRM Team** (`group_kaelo_crm_team`) → required for CRM Owner.
  - **Kaelo Quote Generators** (`group_kaelo_quote_generators`) → required for Quote Generator.
- Access rights:
  - `kaelo.product.group` accessible to internal users.

---

### 3.5 Constraints
- BDC (Lead) ≠ Salesperson.  
- CRM Owner must belong to *Kaelo CRM Team*.  
- Quote Generator must belong to *Kaelo Quote Generators*.  
- Onchange warnings shown if an invalid user is selected.  

---

## 4) Technical Notes
- No deprecated `attrs`/`states` (Odoo 17 compliant).  
- Visibility handled via `modifiers`.  
- Monetary fields tied to company currency.  
- `x_total_policyholders` is computed **on-the-fly** (no DB storage required).  

---

## 5) Module Structure

```
kaelo_crm_custom_fields/
│── __init__.py
│── __manifest__.py
│── models/
│   ├── __init__.py
│   ├── crm_lead.py
│   └── product_group.py
│── views/
│   ├── crm_lead_views.xml
│   └── product_template_views.xml
│── data/
│   └── product_groups.xml
│── security/
│   ├── security.xml
│   └── ir.model.access.csv
└── README.md
```

---

## 6) Installation / Upgrade

```bash
# Update the module after adding it to /mnt/kaelo_addons
docker compose exec web odoo   --db_host=db --db_port=5432 --db_user=odoo --db_password="k@3l0"   -d Testing -u kaelo_crm_custom_fields --stop-after-init
```

---

## 7) Usage

1. Navigate to **CRM → Leads / Opportunities**.  
2. Open a lead; new tabs will be available (BDC Info, Broker Info, Products, etc.).  
3. Assign *BDC Lead*, *CRM Owner*, and *Quote Generator* as required.  
4. Select one or more *Kaelo Product Groups*, then filter down to a *Product*.  
5. Add premiums, lifecycle dates, and splits.  
6. Validation rules enforce correct assignments and give user-friendly error messages.  

---

## 8) License

LGPL-3 (same as most Odoo Community modules).  

# Kaelo Partner Custom Fields (Odoo 17)

This module extends **`res.partner`** with Kaelo-specific CRM, sales, and contact-hierarchy fields.  
It also introduces taxonomy models for drop-down management and richer data mapping to the CRM pipeline.

---

## 1️⃣ Module Info

| Key | Details |
|-----|----------|
| **Name** | Kaelo Partner Custom Fields |
| **Version** | 17.0.2.0.0 |
| **Depends** | `base`, `contacts`, `crm`, `sales_team` |
| **Models** | Inherits `res.partner`; adds taxonomy models (`kaelo.tax.*`) |
| **Views** | Inherits `base.view_partner_form` with new tabs (“Kaelo Details”, “Contacts & Postal”, “Configuration”) |

---

## 2️⃣ Installation

1. Copy the module folder (e.g. `kaelo_partner_custom_fields/`) into your Odoo addons path (`/mnt/kaelo_addons/`).
2. In Odoo, enable **Developer Mode**.
3. **Apps → Update Apps List.**
4. Install or **Upgrade** the module **Kaelo Partner Custom Fields**.

---

## 3️⃣ Key Features

### 🔹 CRM / Sales Enhancements
- Status, Region, Product Option, EAP / VAS Notes now use **Many2one taxonomy models** (`kaelo.tax.status`, etc.)  
  → Users can add new selection values via UI (no code needed).
- Product flags: `AskNelson`, `EWP`, `Kaelo Gap`, `Western Gap`, `Clinic`, `Connect`, `DC Depot`, `Group Funeral`, `Kaelo Health`.
- Product income fields (`x_income_*`) with `x_total_revenue` computed total.
- Automatic mutual-exclusion logic for:  
  - Client ↔ Broker House  
  - Broker ↔ Kaelo Employee
- Stage-to-date field mapping for CRM reporting consistency.

### 🔹 Contact Hierarchy / Roles
Three new **child-contact links**, each mapped by writable related fields:

| Role | Many2one Field | Related Fields |
|------|----------------|----------------|
| **Client HR** | `x_hr_contact_id` | `x_hr_email`, `x_hr_phone` |
| **Executive** | `x_exec_contact_id` | `x_exec_email`, `x_exec_position`, `x_exec_phone` |
| **Payroll** | `x_payroll_contact_id` | `x_payroll_email` |

> All use the context `{'default_parent_id': id, 'default_is_company': False}` to ensure new contacts are created as **children** of the client.

### 🔹 Postal Address (Child Contact)
One designated **postal child contact** holds postal details:

| Parent Field | Related to Child Field |
|---------------|------------------------|
| `x_postal_addr_1` | `street` |
| `x_postal_addr_2` | `street2` |
| `x_postal_addr_3` | `city` |
| `x_postal_addr_4` | `zip` |
| `x_switchboard_phone` | `x_postal_contact_id.phone` |

> Editing postal lines on the parent form updates the child’s native address fields.

### 🔹 Physical Address (Parent)
- `x_physical_addr_1 .. 4` map directly to the parent’s `street`, `street2`, `city`, `zip`.

### 🔹 Taxonomy Management
New lightweight configuration models:
- `kaelo.tax.status`
- `kaelo.tax.product.simple`
- `kaelo.tax.region`
- `kaelo.tax.product.option`
- `kaelo.tax.eap.vas.note`

Each model provides a simple tree/form for administrators to manage drop-down values.

### 🔹 Menus & Actions
Accessible under:
> **Contacts → Configuration → Kaelo Configuration**
- Statuses  
- Products (simple)  
- Regions  
- Product Options  
- EAP / VAS Notes  

### 🔹 Computed Helpers
- `company_currency_id` (auto currency for Monetary fields)
- `x_total_revenue` (sum of all income buckets)
- `product flag compute/inverse` sync with product variants.

---

## 4️⃣ File Layout

```
kaelo_partner_custom_fields/
├── __manifest__.py
├── __init__.py
├── models/
│   ├── __init__.py
│   ├── res_partner.py          # All field definitions & constraints
│   └── taxonomy.py             # Kaelo taxonomy models (Status, Region, etc.)
├── views/
│   ├── res_partner_views.xml   # Main partner form tabs (Kaelo, Contacts & Postal)
│   ├── kaelo_taxonomy_menus.xml # Menus & actions under Contacts → Configuration
│   └── kaelo_partner_templates.xml (if UI templates exist)
├── data/
│   └── taxonomy_seed.xml       # Initial taxonomy seed values (noupdate="1")
├── security/
│   └── ir.model.access.csv     # Grants for taxonomy models
└── README.md
```

---

## 5️⃣ How to Extend Further

- Add new child-contact roles: duplicate the HR/Exec pattern (`x_<role>_contact_id` + related fields).
- Add new taxonomy fields by defining a model in `taxonomy.py` and linking it via `Many2one`.

---

## 6️⃣ Upgrade & Maintenance

- After changing Python or XML files:
  ```bash
  docker compose exec web odoo -d <dbname> -u kaelo_partner_custom_fields
  ```
- To add taxonomy seed values, edit `data/taxonomy_seed.xml` and re-upgrade.
- Confirm taxonomy menus load under **Contacts → Configuration → Kaelo Configuration**.

---

## 7️⃣ Access Rights

The taxonomy models are accessible to users in these groups:
- `sales_team.group_sale_manager`
- `base.group_system`

If you see *Access Denied*, ensure your user is **Sales Manager** or add ACL entries in `security/ir.model.access.csv`.

---

## 8️⃣ Developer / Debugging Tips

- Check field existence:  
  `Settings → Technical → Database Structure → Fields → filter by res.partner`.
- Verify view inheritance:  
  `Settings → Technical → User Interface → Views → search view_res_partner_form_kaelo_fields`.
- Use Odoo Shell to confirm taxonomy records:
  ```python
  env['kaelo.tax.status'].search([]).mapped('name')
  ```

---

## 9️⃣ Uninstall / Data Migration Notes

- Uninstalling removes all `x_*` fields and taxonomy models.  
- Export partner data first if you want to preserve values.
- If you previously stored postal info on the parent and now use the postal child, run a one-time migration script to create the child and copy address lines.

---

## 🔟 License

LGPL-3 — Open Source, compatible with Odoo Community.

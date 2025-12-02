# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

# ---------------------------------------------------------------------------
# Yes/No flags → map boolean fields on res.partner to product template names
# IMPORTANT: Only include boolean toggle fields here.
# NOTE: x_prod_kaelo_money is a Selection in your model, so it is intentionally
# NOT included in this boolean mapping to avoid compute/inverse type issues.
# ---------------------------------------------------------------------------
PRODUCT_FLAG_MAP = {
    # 'x_prod_asknelson': 'AskNelson',
    'x_prod_ewp': 'EWP',
    'x_prod_kaelo_money_': 'Kaelo Money',
    'x_prod_kaelo_gap': 'Kaelo Gap',
    'x_prod_western_gap': 'Western Gap',
    'x_prod_clinic': 'Clinic',
    'x_prod_connect': 'Connect',
    'x_prod_dc_depot': 'DC Depot',
    'x_prod_group_funeral': 'Group Funeral',
    'x_prod_kaelo_health': 'Kaelo Health',
}


class ResPartner(models.Model):
    _inherit = "res.partner"

    # -----------------------------------------------------------------------
    # Client details / operations  (labels kept exactly)
    # -----------------------------------------------------------------------
    x_is_vip = fields.Boolean(string="VIP", help="Mark this contact as high priority.")
    x_code = fields.Char(string="Internal Code", help="Short internal code for this contact.")
    x_option = fields.Char(string="Option", help="Primary product/service option linked to this contact (free text).")

    company_currency_id = fields.Many2one(
        "res.currency",
        string="Company Currency",
        compute="_compute_company_currency_id",
        store=False,
        readonly=True,
        help="Currency used to display monetary amounts for this record.",
    )
    x_credit_limit = fields.Monetary(
        string="Credit Limit",
        currency_field="company_currency_id",
        help="Optional credit limit for this contact.",
    )

    x_status = fields.Selection([
        ('nickel', 'Nickel'),
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold'),
        ('platinum', 'Platinum'),
        ('div', 'Div'),
        ('virtual', 'Virtual'),
        ('clinic', 'Clinic'),
    ], string="Status", help="Account tier/segment for reporting and prioritization.")

    x_status_id = fields.Many2one(
        "kaelo.tax.status",
        string="Status",
        help="Account tier/segment for reporting and prioritization."
    )

    x_notes = fields.Text(string="Notes", help="General notes about this contact.")
    x_visits_required = fields.Integer(string="Number of Visits Required", help="Planned number of on-site visits per cycle.")
    # Store a system user as the 'Updated Account Managers'
    x_updated_account_managers = fields.Char(string="CRM", help="Who is the updated account owners.")
    x_updated_account_managers_uid = fields.Many2one("res.users", string="CRM", help="Who is the updated account owners.")
    x_interim_support = fields.Char(string="CRM Interim Support", help="Temporary support arrangement or coverage notes.")
    x_interim_support_uid = fields.Many2one("res.users", string="CRM Interim Support", help="Temporary support arrangement or coverage notes.")
    x_meetings_required = fields.Integer(string="Required Meetings", help="Target number of meetings for this contact.")
    x_opportunity_gap_health_money = fields.Char(string="Opportunity Gap Health EAP, Money ", help="Opportunity notes for GAP, Health, or Money products.")

    # -----------------------------------------------------------------------
    # Simplified Roles  (labels kept exactly)
    # -----------------------------------------------------------------------
    is_client = fields.Boolean(string="Client", help="Tick if this company is a Kaelo client.")
    is_intermediary_house = fields.Boolean(string="Broker House", help="Tick if this company is a Broker House.")
    is_intermediary = fields.Boolean(string="Broker", help="Tick if this person is an external broker/intermediary.")
    is_kaelo_employee = fields.Boolean(string="Kaelo Employee", help="Tick if this person is a Kaelo employee.")

    # -----------------------------------------------------------------------
    # Intermediaries / Broker contacts  (labels kept exactly)
    # -----------------------------------------------------------------------
    # Broker House is inferred from the Broker BC's parent company.
    x_intermediary_house_id = fields.Many2one(
        'res.partner', string="Broker House", related='x_intermediary_id.parent_id', store=True, readonly=False, domain=[('is_company', '=', True)],
        help="Linked Broker House (company record)."
    )

    # Manager is a PERSON → domain adjusted to persons (label unchanged)
    x_intermediary_manager_id = fields.Many2one(
        'res.partner', string="Broker Consulting Manager", domain=[('is_company', '=', False)],
        help="The Broker Consulting Manager (person) associated with this account."
    )

    # Mirror the manager's company (manager.parent_id). Editable to allow intentional re-parenting.
    # Label, help kept exactly as you wrote them.
    x_intermediary_manager_related_company = fields.Many2one(
        'res.partner', string="Broker company", domain=[('is_company', '=', True)],
        related='x_intermediary_manager_id.parent_id', store=True, readonly=False,
        help="The Broker Consulting Manager (person) associated with this account."
    )

    x_intermediary_manager_email_id = fields.Char(
        string="Broker Consulting Manager - Email",
        related="x_intermediary_manager_id.email",
        store=True,
        readonly=False,
        help="Email address for the selected Broker Consulting Manager (editable if needed)."
    )

    # Broker BC is a PERSON → domain adjusted to persons (label unchanged)
    x_intermediary_id = fields.Many2one(
        'res.partner', string="Broker BC", domain=[('is_company', '=', False)],
        help="The Broker BC (person) associated with this account."
    )
    x_intermediary_email_id = fields.Char(
        string="Broker BC - Email",
        related="x_intermediary_id.email",
        store=True,
        readonly=False,
        help="Email address for the selected Broker BC (editable if needed)."
    )

    # -----------------------------------------------------------------------
    # Divisions / Grouping  (labels kept exactly)
    # -----------------------------------------------------------------------
    x_division = fields.Boolean(
        string="Multiple Divisions",
        default=False,
        help="Does this client have multiple divisions?"
    )
    x_group_id = fields.Many2one('res.partner', domain=[('is_company', '=', True)], string="Group", placeholder="Group Name", help="Parent client group for this contact/company.")

    # -----------------------------------------------------------------------
    # Product Links  (labels kept exactly)
    # -----------------------------------------------------------------------
    x_products = fields.Many2many(
        'product.product',
        string="Products",
        help="Product variants associated with this client. Toggling the flags below will sync here."
    )

    # x_prod_asknelson = fields.Boolean(string="AskNelson", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink AskNelson product.")
    # NOTE: You changed Kaelo Money to a Selection; leaving your exact definition.
    x_prod_kaelo_money = fields.Selection([("yes", "YES"), ("none", ""), ("cxd", "CXD")], string="Kaelo Money", store=True, help="Toggle to link/unlink Kaelo Money product.")
    x_prod_kaelo_money_ = fields.Boolean(string="Kaelo Money", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink Kaelo Money product.")
    x_prod_ewp = fields.Boolean(string="EWP", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink EWP product.")
    x_prod_kaelo_gap = fields.Boolean(string="Kaelo Gap", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink Kaelo Gap product.")
    x_prod_western_gap = fields.Boolean(string="Western Gap", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink Western Gap product.")
    x_prod_clinic = fields.Boolean(string="Clinic", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink Clinic product.")
    x_prod_connect = fields.Boolean(string="Connect", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink Connect product.")
    x_prod_dc_depot = fields.Boolean(string="DC Depot", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink DC Depot product.")
    x_prod_group_funeral = fields.Boolean(string="Group Funeral", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink Group Funeral product.")
    x_prod_kaelo_health = fields.Boolean(string="Kaelo Health", compute="_compute_product_flags", inverse="_inverse_product_flags", store=True, help="Toggle to link/unlink Kaelo Health product.")

    x_product_simple = fields.Selection(
        [('Gap', 'Gap'), ('Other', 'Other')], string="Product",
        help="Simple high-level product classification for quick filtering."
    )
    x_product_simple_id = fields.Many2one(
        "kaelo.tax.product.simple",
        string="Product",
        help="Simple high-level product classification for quick filtering."
    )

    # -----------------------------------------------------------------------
    # Income (now WRITABLE monetary fields) + computed Total only  (labels kept)
    # -----------------------------------------------------------------------
    # x_income_asknelson = fields.Monetary(string="AskNelson Income", currency_field="company_currency_id", help="Aggregated income from AskNelson.")
    x_income_ewp = fields.Monetary(string="EWP Income", currency_field="company_currency_id", help="Aggregated income from EWP.")
    x_income_kaelo_gap = fields.Monetary(string="Kaelo Gap (incl VAT)", currency_field="company_currency_id", help="Aggregated income from Kaelo Gap (incl. VAT).")
    x_income_western_gap = fields.Monetary(string="Western Avg Premium", currency_field="company_currency_id", help="Aggregated income from Western Gap.")
    x_income_connectgap = fields.Monetary(string="ConnectGap Income", currency_field="company_currency_id", help="Aggregated income from Connect product.")
    x_income_clinic = fields.Monetary(string="Clinic Income", currency_field="company_currency_id", help="Aggregated income from Clinic.")
    x_income_funeral = fields.Monetary(string="Funeral Income", currency_field="company_currency_id", help="Aggregated income from Group Funeral.")
    x_income_kaelo_health = fields.Monetary(string="Kaelo Health Income", currency_field="company_currency_id", help="Aggregated income from Kaelo Health.")
    x_income_kaelo_money = fields.Monetary(string="Kaelo Money Income", currency_field="company_currency_id", help="Aggregated income from Kaelo Money.")

    x_total_revenue = fields.Monetary(
        string="Total Revenue",
        currency_field="company_currency_id",
        compute="_compute_total_revenue",
        store=True,
        compute_sudo=True,
        help="Sum of all income buckets."
    )

    # -----------------------------------------------------------------------
    # Extended Client Fields (from Client List)  (labels kept exactly)
    # -----------------------------------------------------------------------
    x_region = fields.Selection([("ct", "CT"), ("kzn", "KZN")], string="Note", help="Province/Region of the client (e.g., GP, KZN, CT).")
    x_region_id = fields.Many2one(
        "kaelo.tax.region",
        string="Note",  # kept verbatim as in your current label
        help="Province/Region of the client (e.g., GP, KZN, CT)."
    )
    x_product_options = fields.Selection([
        ('none', 'n/a'),
        ('mhp', 'MHP'),
        ('mhv', 'MHV'),
        ('accident', 'Accident'),
        ('intl', 'International'),
        ('intl_short', 'Internat'),
        ('mhvp', 'MHVP'),
        ('mhvi', 'MHVI'),
        ('mhc', 'MHC'),
        ('connect', 'Connect'),
        ('digital', 'Digital'),
        ('acc_illness', 'Acc/Illness'),
        ('d2d', 'D2D'),
        ('fx', 'FX'),
        ('sf', 'S/F'),
        ('f', 'F'),
        ('c', 'C'),
        ('space', ' '),
        ('qmark', '?'),
        ('mhsi', 'MHSI'),
        ('lpe', 'LPE'),
        ('other', 'Other'),
    ], string="Option", help="Product options as per client list (e.g., MHP, Accident, International).")
    x_product_options_id = fields.Many2one(
        "kaelo.tax.product.option",
        string="Option",
        help="Product options as per client list (e.g., MHP, Accident, International)."
    )
    x_eap_vas_notes = fields.Selection([
        ('none', 'n/a'),
        ('c', 'C'),
        ('c_excl', 'C Excl'),
        ('cn', 'CN'),
        ('d', 'D'),
        ('d2d', 'D2D'),
        ('excl', 'Excl'),
        ('fc', 'FC'),
        ('fc/ur', 'FC/UR'),
        ('ur', 'UR'),
        ('f', 'F'),
        ('fr', 'FR'),
        ('fx', 'FX'),
        ('v', 'V'),
        ('v_excl', 'V Excl'),
        ('vas', 'VAS'),
        ('vol', 'Vol'),
    ], string="EAP (FR/FC) VAS Excl Gap C, V, Decline Health Voluntary", help=" EAP (FR/FC), VAS Excl Gap C, V, Decline Health Voluntary etc.")
    x_eap_vas_notes_id = fields.Many2one("kaelo.tax.eap.vas.note", string="EAP (FR/FC) VAS Excl Gap C, V, Decline Health Voluntary", help="EAP/ VAS notation.")
    x_dep_employee_count = fields.Integer(string="# of EE", help="Total number of employees (#EE).")

    # RATES in ZAR → Monetary  (labels kept exactly)
    x_rate_2025 = fields.Monetary(string="2025 Rate", currency_field="company_currency_id", help="Product rate applicable in the 2025 period (in ZAR).")
    x_dep_adult_count = fields.Integer(string="# A/S Dep", help="Number of adult/spouse dependents (# of A/S Dep).")
    x_rate_standard = fields.Monetary(string="SD Rate SA", currency_field="company_currency_id", help="Standard rate (SD Rate SA) in ZAR.")
    x_dep_child_count = fields.Integer(string="# C Dep", help="Number of child dependents (# of C Dep).")
    x_rate_child_dep = fields.Monetary(string="CD Rate SC", currency_field="company_currency_id", help="Rate per child dependent (CD Rate SC) in ZAR.")
    x_contract_start_date = fields.Date(string="Start Date", help="Contract start/activation date.")
    x_contract_end_date = fields.Date(string="End Date", help="Contract end/inactive date (if applicable).")

    # Meetings  (labels kept exactly)
    # x_mtg_client_f2f_txt = fields.Text(string="Client Meetings F2F (Agenda & minuted)", help="Dates/notes of client face-to-face meetings (agenda & minutes).")
    x_mtg_year_planner_txt = fields.Text(string="Year Planner Meetings (minuted) Face-Face", help="Dates/notes of scheduled yearly planner F2F meetings.")
    x_mtg_annual_report_txt = fields.Text(string="Annual Report Meeting (minuted) Face-Face", help="Dates/notes for annual report F2F meetings (minuted).")
    # x_mtg_broker_client_txt = fields.Text(string="Meeting with Broker F2F re client (minuted)", help="Dates/notes of F2F meetings with broker regarding client.")
    x_mtg_half1_count = fields.Integer(string="1st Half Year Meetings Held", help="Count of meetings held in H1.")
    # x_mtg_client_agent_f2f_txt = fields.Text(string="Client Meetings F2F (Agenda & minuted)", help="Additional F2F meetings (Agenda & minuted) free-text.")
    x_mtg_biannual_txt = fields.Text(string="Bi-Annual Report Meeting (minuted) Face-Face", help="Dates/notes for bi-annual report meetings (minuted).")
    x_mtg_rates_benefits_txt = fields.Text(string="Year End Rates & Ben Meetings (minuted)", help="Dates/notes for rate/benefit review meetings.")
    x_mtg_half2_count = fields.Integer(string="2nd Half Year Meetings", help="Count of meetings held in H2.")
    x_mtg_broker_house_txt = fields.Text(string="Broker House Meetings (Meeting Notes)", help="Dates/notes for Broker House meetings.")
    x_dischem_table_txt = fields.Text(string="extra by Dis-Chem Table", help="Dates/notes for extra items via Dis-Chem tables.")

    # Opportunity & misc  (labels kept exactly)
    x_opportunity_bucket_ = fields.Char(string="Opportunity Gap Health EAP, Money", help="Opportunity category.")
    x_industry_ = fields.Many2one(
        'res.partner.industry',
        string="Industry",
        related='industry_id',
        store=True,
        readonly=False,
        help="Industry of this partner. Related to the native 'industry_id', so edits here affect the same field."
    )

    # One postal child contact under the main client
    x_postal_contact_id = fields.Many2one(
        'res.partner',
        string="Postal Contact",
        domain="[('parent_id', '=', id), ('is_company', '=', False)]",
        help="Child contact that stores the Postal (PO Box) address."
    )

    # Map your 4 fields directly to the child's native address fields (writable relateds)
    x_postal_addr_1 = fields.Char(
        string="Postal Address 1",
        related="x_postal_contact_id.street",
        store=True, readonly=False,
        help="First line (e.g., PO Box/Unit). (writes to child 'street')"
    )
    x_postal_addr_2 = fields.Char(
        string="Postal Address 2",
        related="x_postal_contact_id.street2",
        store=True, readonly=False,
        help="Street name/line 2. (writes to child 'street2')"
    )
    x_postal_addr_3 = fields.Char(
        string="Postal Address 3",
        related="x_postal_contact_id.city",
        store=True, readonly=False,
        help="City/Town. (writes to child 'city')"
    )
    x_postal_addr_4 = fields.Char(
        string="Postal Address 4",
        related="x_postal_contact_id.zip",
        store=True, readonly=False,
        help="Postal/ZIP code. (writes to child 'zip')"
    )

    x_switchboard_phone = fields.Char(
        string="Switchboard Contact Number",
        related="x_postal_contact_id.phone",
        store=True,
        readonly=False,
        help="Main switchboard number for the client (reads/writes the Postal child contact's phone)."
    )
    # (optional) also expose mobile if you prefer
    x_switchboard_mobile = fields.Char(
        string="Switchboard Mobile",
        related="x_postal_contact_id.mobile",
        store=True,
        readonly=False,
    )

    # ---- HR ----
    x_hr_contact_id = fields.Many2one(
        'res.partner', string="Client HR",
        domain="[('parent_id','=', id), ('is_company','=', False)]",
        help="Select the HR contact stored as a child under this client."
    )
    x_hr_email = fields.Char(
        string="Client HR Email",
        related="x_hr_contact_id.email", store=True, readonly=False,
        help="Email of the selected HR child contact (editable; writes back to the child)."
    )
    x_hr_phone = fields.Char(
        string="HR Contact Number",
        related="x_hr_contact_id.phone", store=True, readonly=False,
        help="Phone of the selected HR child contact (editable; writes back to the child)."
    )

    # ---- Executive ----
    x_exec_contact_id = fields.Many2one(
        'res.partner', string="Executive Contact",
        domain="[('parent_id','=', id), ('is_company','=', False)]",
        help="Select the Executive contact stored as a child under this client."
    )
    x_exec_email = fields.Char(
        string="Executive Email",
        related="x_exec_contact_id.email", store=True, readonly=False
    )
    x_exec_position = fields.Char(
        string="Executive Position",
        related="x_exec_contact_id.function", store=True, readonly=False
    )
    x_exec_phone = fields.Char(
        string="Exec Contact Number",
        related="x_exec_contact_id.phone", store=True, readonly=False
    )

    # ---- Payroll ----
    x_payroll_contact_id = fields.Many2one(
        'res.partner', string="Payroll Contact",
        domain="[('parent_id','=', id), ('is_company','=', False)]",
        help="Select the Payroll contact stored as a child under this client."
    )
    x_payroll_email = fields.Char(
        string="Payroll Contact Email",
        related="x_payroll_contact_id.email", store=True, readonly=False,
        help="Email of the selected Payroll child contact (editable; writes back to the child)."
    )
    # -----------------------------------------
    # Physical Address N..Z ↔ native address
    # (writable relateds to keep in sync)
    # -----------------------------------------
    x_physical_addr_1 = fields.Char(
        string="Physical Address 1",
        related="street", store=True, readonly=False
    )
    x_physical_addr_2 = fields.Char(
        string="Physical Address 2",
        related="street2", store=True, readonly=False
    )
    x_physical_addr_3 = fields.Char(
        string="Physical Address 3",
        related="city", store=True, readonly=False
    )
    x_physical_addr_4 = fields.Char(
        string="Physical Address 4",
        related="zip", store=True, readonly=False
    )

    # Health-related fields  (labels kept exactly)
    x_health_dep_drives_ = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Health Dep Drives", help="Health dependent drive status (e.g., n/a, No, Opportunity, Yes).")
    x_health_adult_dep40 = fields.Float(string="Adult Dep (40%)", help="Adult dependent proportion (typically ~40%).")
    x_health_child_dep60 = fields.Float(string="Child Dep (60%)", help="Child dependent proportion (typically ~60%).")

    x_health_vol_comp = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Health Vol to Comp", help="Health voluntary to Comp status.")
    x_health_vol_to_mem = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Health Vol Mem Drive", help="Health voluntary to Member drive.")
    x_health_funeral_opp = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Health Funeral Interest ", help="Funeral interest/opportunity indicator.")

    # Free-text info  (labels kept exactly)
    x_funeral_has_cover_txt = fields.Char(string="Has Funeral Cover?", help="Does the client already have funeral cover? (Yes/No/n/a).")
    x_funeral_in_group_risk_txt = fields.Char(string="Funeral in Group Risk?", help="Is funeral cover included in Group Risk Benefit or standalone?")
    x_funeral_cover_amount_txt = fields.Char(string="Funeral Cover Amount", help="How much funeral cover do they currently have? (free text).")

    # GAP / EAP statuses  (labels kept exactly)
    x_health_eap_quote_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Health: EAP Quote (Extend EAP)", help="EAP quote status or notes.")
    x_gap_4gates_quote_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Gap 4 Gates Quotes", help="4 Gates quote status/notes.")
    x_gap_vol_lifestyle_quote_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Gap Vol: Lifestyle Quotes", help="Voluntary GAP: lifestyle quotes status/notes.")
    x_gap_vol_mem_drive_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Gap Vol: Mem Drive", help="Voluntary GAP: member drive status/notes.")
    x_gap_myhealth_quote_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Gap: MyHealth Quote", help="My Health quote status/notes.")
    x_gap_dischem_tables_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="GAP: Dis-Chem Tables", help="Dis-Chem table items/notes.")
    x_gap_bidvest_decline_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Gap: Bidvest move to Decline", help="Notes on Bidvest movement to decline.")
    x_gap_lifestyle_quote_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="Gap Comp: Lifestyle Quote ", help="Lifestyle quote status/notes.")

    x_eap_money_discussion_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="EAP: Money Discussion", help="Notes on EAP Money discussion.")
    x_eap_add_divisions_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="EAP: Adding Divisions", help="Notes on adding divisions under EAP.")
    x_eap_digital_to_full_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="EAP: Digital to Full", help="Status/notes on moving from Digital to Full EAP.")
    x_eap_gap_quote_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="EAP: GAP Quote", help="EAP request/quote for GAP (notes).")
    x_eap_health_quote_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="EAP: Health Quote", help="EAP request/quote for Health (notes).")
    x_eap_funeral_interest_txt = fields.Selection([
        ('1534', '1534'), ('1535', '1535'), ('none', 'n/a'), ('no', 'No'), ('yes', 'Yes'), ('extended', 'Extended'), ('opportunity', 'Opportunity'),
    ], string="EAP: Funeral Interest", help="Interest in funeral under EAP (notes).")

    # Notes (MB)  (label kept exactly)
    x_notes_mb = fields.Text(string="Notes", help="Time-stamped operational notes, e.g., buy-up quotations, dependants added, quote requests, clinics, etc.")

    # -----------------------------------------------------------------------
    # Mutually exclusive logic (checkbox pairs)
    # -----------------------------------------------------------------------
    # Client vs Broker House
    @api.onchange('is_client')
    def _onchange_is_client(self):
        for rec in self:
            if rec.is_client:
                rec.is_intermediary_house = False

    @api.onchange('is_intermediary_house')
    def _onchange_is_intermediary_house(self):
        for rec in self:
            if rec.is_intermediary_house:
                rec.is_client = False

    @api.constrains('is_client', 'is_intermediary_house')
    def _check_client_vs_broker_house(self):
        for rec in self:
            if rec.is_client and rec.is_intermediary_house:
                raise ValidationError(_("A record cannot be both 'Client' and 'Broker House'. Please untick one."))

    # Broker vs Kaelo Employee
    @api.onchange('is_intermediary')
    def _onchange_is_intermediary(self):
        for rec in self:
            if rec.is_intermediary:
                rec.is_kaelo_employee = False

    @api.onchange('is_kaelo_employee')
    def _onchange_is_kaelo_employee(self):
        for rec in self:
            if rec.is_kaelo_employee:
                rec.is_intermediary = False

    @api.constrains('is_intermediary', 'is_kaelo_employee')
    def _check_broker_vs_employee(self):
        for rec in self:
            if rec.is_intermediary and rec.is_kaelo_employee:
                raise ValidationError(_("A record cannot be both 'Broker' and 'Kaelo Employee'. Please untick one."))

    # ---------------------------
    # Re-parent helper
    # ---------------------------
    def _coerce_child_parent(self, child, parent, label=None):
        """Ensure the selected child is parented by 'parent'. Re-parent silently."""
        if not child or not parent:
            return
        if child.parent_id.id != parent.id:
            child.sudo().write({'parent_id': parent.id})

    # Server-side safeguards on create/write (cover mass updates, imports, RPC)
    @api.model_create_multi
    def create(self, vals_list):
        # Strip child fields, create, then safely re-attach
        child_fields = ('x_hr_contact_id', 'x_exec_contact_id', 'x_payroll_contact_id', 'x_postal_contact_id')

        stripped = []
        keep_map = []
        for vals in vals_list:
            # Pair 1: Client vs Broker House
            if vals.get('is_client'):
                vals['is_intermediary_house'] = False
            elif vals.get('is_intermediary_house'):
                vals['is_client'] = False
            # Pair 2: Broker vs Kaelo Employee
            if vals.get('is_intermediary'):
                vals['is_kaelo_employee'] = False
            elif vals.get('is_kaelo_employee'):
                vals['is_intermediary'] = False

            keep = {f: vals.pop(f) for f in child_fields if f in vals and vals[f]}
            keep_map.append(keep)
            stripped.append(vals)

        records = super().create(stripped)
        Partner = self.env['res.partner']

        for rec, keep in zip(records, keep_map):
            updates = {}
            for field, child_id in keep.items():
                child = Partner.browse(child_id)
                self._coerce_child_parent(child, rec, field)
                updates[field] = child.id
            if updates:
                super(ResPartner, rec).write(updates)

        return records

    def write(self, vals):
        # Pair 1: Client vs Broker House
        if vals.get('is_client'):
            vals['is_intermediary_house'] = False
        elif vals.get('is_intermediary_house'):
            vals['is_client'] = False
        # Pair 2: Broker vs Kaelo Employee
        if vals.get('is_intermediary'):
            vals['is_kaelo_employee'] = False
        elif vals.get('is_kaelo_employee'):
            vals['is_intermediary'] = False

        # Force-reparent child links before write so constraints pass
        child_fields = ('x_hr_contact_id', 'x_exec_contact_id', 'x_payroll_contact_id', 'x_postal_contact_id')
        if any(k in vals and vals[k] for k in child_fields):
            Partner = self.env['res.partner']
            for rec in self:
                for k in child_fields:
                    if vals.get(k):
                        child = Partner.browse(vals[k])
                        self._coerce_child_parent(child, rec, k)

        return super().write(vals)

    # --------------------------
    # Auto-fix constraints (NO errors)
    # During CSV/Excel import, when you set x_payroll_contact_id (or HR/Exec/Postal) to a person who still belongs to some other company, the pre-write coercion moves that person under the company being written.

    # The constraints now repair any leftover mismatches (e.g., unusual sequences of field writes) instead of blocking with an error.

    # Using sudo() on the child write avoids permission errors that can occur when the importer user cannot edit the child’s parent_id.
    # --------------------------
    @api.constrains('x_hr_contact_id', 'x_exec_contact_id', 'x_payroll_contact_id')
    def _ensure_child_under_parent(self):
        """Auto-fix mis-parented child links instead of raising."""
        Partner = self.env['res.partner']
        for rec in self:
            for fname in ('x_hr_contact_id', 'x_exec_contact_id', 'x_payroll_contact_id'):
                child = rec[fname]
                if child and child.parent_id.id != rec.id:
                    # silently re-parent
                    self._coerce_child_parent(child, rec, fname)

    @api.constrains('x_postal_contact_id')
    def _ensure_postal_child_under_parent(self):
        """Auto-fix postal child link instead of raising."""
        for rec in self:
            c = rec.x_postal_contact_id
            if c and c.parent_id.id != rec.id:
                self._coerce_child_parent(c, rec, 'x_postal_contact_id')

    # ---------------------------
    # Utilities (optional)
    # ---------------------------
    @api.model
    def fix_child_parent_links(self, limit=5000):
        """
        Bulk repair: ensure HR/Exec/Payroll/Postal children are parented to their company.
        Run in shell: env['res.partner'].fix_child_parent_links()
        """
        fields_to_check = ('x_hr_contact_id', 'x_exec_contact_id', 'x_payroll_contact_id', 'x_postal_contact_id')
        partners = self.search([], limit=limit)
        for rec in partners:
            for fname in fields_to_check:
                child = rec[fname]
                if child and child.parent_id.id != rec.id:
                    self._coerce_child_parent(child, rec, fname)
        return True
    # -----------------------------------------------------------------------
    # Compute Helpers
    # -----------------------------------------------------------------------
    @api.depends('x_products')
    def _compute_product_flags(self):
        """Set boolean flags based on whether mapped product template names exist in x_products."""
        for rec in self:
            product_names = rec.x_products.mapped('product_tmpl_id.name')
            for field_name, product_name in PRODUCT_FLAG_MAP.items():
                rec[field_name] = product_name in product_names

    def _inverse_product_flags(self):
        """Toggle products in x_products when a boolean is changed."""
        Product = self.env['product.product']
        for rec in self:
            current_templates = set(rec.x_products.mapped('product_tmpl_id.name'))
            for field_name, product_name in PRODUCT_FLAG_MAP.items():
                exists = product_name in current_templates
                if rec[field_name] and not exists:
                    prod = Product.search([('product_tmpl_id.name', '=', product_name)], limit=1)
                    if prod:
                        rec.x_products |= prod
                elif not rec[field_name] and exists:
                    prod = Product.search([('product_tmpl_id.name', '=', product_name)], limit=1)
                    if prod:
                        rec.x_products -= prod

    @api.depends(
        'x_income_ewp', 'x_income_kaelo_gap', 'x_income_western_gap',
        'x_income_connectgap', 'x_income_clinic', 'x_income_funeral',
        'x_income_kaelo_health', 'x_income_kaelo_money'
    )
    def _compute_total_revenue(self):
        """Sum all income buckets (treat None as 0.0)."""
        for rec in self:
            rec.x_total_revenue = sum([
                # rec.x_income_asknelson or 0.0,
                rec.x_income_ewp or 0.0,
                rec.x_income_kaelo_gap or 0.0,
                rec.x_income_western_gap or 0.0,
                rec.x_income_connectgap or 0.0,
                rec.x_income_clinic or 0.0,
                rec.x_income_funeral or 0.0,
                rec.x_income_kaelo_health or 0.0,
                rec.x_income_kaelo_money or 0.0,
            ])
    # ---------- maintenance helpers ----------
    @api.model
    def recompute_total_revenue_all(self, domain=None, batch=50000, verbose_every=5):
        """
        Odoo 17-safe backfill for stored compute x_total_revenue.
        Calls the compute method directly, then flushes to DB per batch.
        """
        Partner = self.with_context(active_test=False)
        base_domain = list(domain or [])
        total = Partner.search_count(base_domain)
        if not total:
            return 0

        processed, last_id, batch_idx = 0, 0, 0
        # remove statement timeout (optional)
        try:
            self.env.cr.execute('SET statement_timeout TO 0')
        except Exception:
            pass

        while True:
            dom = base_domain + [('id', '>', last_id)]
            rs = Partner.search(dom, order='id', limit=batch)
            if not rs:
                break

            # run compute in sudo to avoid permission hiccups during imports
            rs_sudo = rs.sudo()

            # compute totals and flush only the target field to DB
            rs_sudo._compute_total_revenue()
            rs_sudo.flush(['x_total_revenue'])

            processed += len(rs)
            batch_idx += 1
            last_id = rs[-1].id
            if (batch_idx % verbose_every) == 0:
                _logger = __import__('logging').getLogger(__name__)
                _logger.info("Recomputed totals: %s/%s (last id %s)", processed, total, last_id)

            self.env.cr.commit()

        return processed

    @api.depends('company_id.currency_id')
    def _compute_company_currency_id(self):
        """Expose currency for Monetary fields (company currency, fallback to env company)."""
        for rec in self:
            rec.company_currency_id = rec.company_id.currency_id or self.env.company.currency_id


    # --------------------------
    # One-off migration helpers
    # --------------------------
    @api.model
    def _seed_taxonomies_and_migrate_selection_values(self):
        """
        Run once from Odoo shell:
            env['res.partner']._seed_taxonomies_and_migrate_selection_values()
        Seeds initial values based on your old Selection lists, then maps
        existing partner values (if you kept legacy columns during upgrade).
        Safe to re-run; uses ensure_by_name().
        """
        # 1) Seed values (from your selections)
        Status = self.env["kaelo.tax.status"]
        for name in ["Nickel", "Bronze", "Silver", "Gold", "Platinum", "Div", "Virtual", "Clinic"]:
            Status.ensure_by_name(name)

        ProdSimple = self.env["kaelo.tax.product.simple"]
        for name in ["Gap", "Other"]:
            ProdSimple.ensure_by_name(name)

        Region = self.env["kaelo.tax.region"]
        for name in ["CT", "KZN", "GP", "NW", "EC", "WC", "FS", "LP", "MP"]:
            Region.ensure_by_name(name)

        ProdOpt = self.env["kaelo.tax.product.option"]
        for name in [
            "n/a","MHP","MHV","Accident","International","Internat","MHVP","MHVI","MHC",
            "Connect","Digital","Acc/Illness","D2D","FX","S/F","F","C"," ","?","MHSI","LPE","Other"
        ]:
            ProdOpt.ensure_by_name(name)

        EapVas = self.env["kaelo.tax.eap.vas.note"]
        for name in ["n/a","C","C Excl","CN","D","D2D","Excl","FC","FC/UR","UR","F","FR","FX","V","V Excl","VAS","Vol"]:
            EapVas.ensure_by_name(name)

        # 2) Migrate legacy selection columns → new Many2one (if legacy cols still exist)
        # NOTE: this block tolerates missing legacy fields (post-schema change).
        def set_if_exists(partner, field, value):
            try:
                partner[field] = value
            except Exception:
                pass

        # Map dictionaries from your former selection values (keys) to display names
        # so we can find/create the right taxonomy record by display name.
        map_status = {
            "nickel": "Nickel", "bronze": "Bronze", "silver": "Silver", "gold": "Gold",
            "platinum": "Platinum", "div": "Div", "virtual": "Virtual", "clinic": "Clinic",
        }
        map_product_simple = {"Gap": "Gap", "Other": "Other"}
        map_region = {"ct": "CT", "kzn": "KZN"}
        map_product_options = {
            "none":"n/a","mhp":"MHP","mhv":"MHV","accident":"Accident","intl":"International",
            "intl_short":"Internat","mhvp":"MHVP","mhvi":"MHVI","mhc":"MHC","connect":"Connect",
            "digital":"Digital","acc_illness":"Acc/Illness","d2d":"D2D","fx":"FX","sf":"S/F",
            "f":"F","c":"C","space":" ","qmark":"?","mhsi":"MHSI","lpe":"LPE","other":"Other"
        }
        map_eap_vas = {
            "none":"n/a","c":"C","c_excl":"C Excl","cn":"CN","d":"D","d2d":"D2D","excl":"Excl",
            "fc":"FC","fc/ur":"FC/UR","ur":"UR","f":"F","fr":"FR","fx":"FX","v":"V",
            "v_excl":"V Excl","vas":"VAS","vol":"Vol"
        }

        # Only iterate a reasonable batch to avoid long locks; adjust as needed.
        partners = self.search([])
        for p in partners:
            # Status → x_status_id
            if "x_status" in p._fields and p.x_status:
                name = map_status.get(p.x_status)
                if name:
                    rec = Status.ensure_by_name(name)
                    set_if_exists(p, "x_status_id", rec.id)

            # Product simple → x_product_simple_id
            if "x_product_simple" in p._fields and p.x_product_simple:
                name = map_product_simple.get(p.x_product_simple, p.x_product_simple)
                rec = ProdSimple.ensure_by_name(name)
                set_if_exists(p, "x_product_simple_id", rec.id)

            # Region → x_region_id
            if "x_region" in p._fields and p.x_region:
                name = map_region.get(p.x_region, p.x_region.upper())
                rec = Region.ensure_by_name(name)
                set_if_exists(p, "x_region_id", rec.id)

            # Product options → x_product_options_id
            if "x_product_options" in p._fields and p.x_product_options:
                name = map_product_options.get(p.x_product_options, p.x_product_options)
                rec = ProdOpt.ensure_by_name(name)
                set_if_exists(p, "x_product_options_id", rec.id)

            # EAP/ VAS notes → x_eap_vas_notes_id
            if "x_eap_vas_notes" in p._fields and p.x_eap_vas_notes:
                name = map_eap_vas.get(p.x_eap_vas_notes, p.x_eap_vas_notes)
                rec = EapVas.ensure_by_name(name)
                set_if_exists(p, "x_eap_vas_notes_id", rec.id)
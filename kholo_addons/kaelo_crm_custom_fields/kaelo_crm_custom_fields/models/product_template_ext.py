# -*- coding: utf-8 -*-
from odoo import fields, models

class ProductTemplate(models.Model):
    _inherit = "product.template"

    # Groups live on the TEMPLATE (variants inherit via product_tmpl_id)
    x_kaelo_group_ids = fields.Many2many(
        "kaelo.product.group",
        "product_kaelo_group_rel",
        "product_tmpl_id", "group_id",
        string="Kaelo Product Groups",
        help="Classify product families so CRM can filter variants by group.",
    )

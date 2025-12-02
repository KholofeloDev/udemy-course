# -*- coding: utf-8 -*-
from odoo import fields, models

class KaeloProductGroup(models.Model):
    _name = "kaelo.product.group"
    _description = "Kaelo Product Group"
    _order = "name"

    name = fields.Char(required=True, index=True)
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ("name_unique", "unique(name)", "A Product Group with this name already exists."),
    ]

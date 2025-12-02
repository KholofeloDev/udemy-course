# the 5 taxonomy models for res.partner custom fields + mixin
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _

# ---------------------------
# Shared simple taxonomy mixin
# ---------------------------
class KaeloTaxonomyMixin(models.AbstractModel):
    _name = "kaelo.taxonomy.mixin"
    _description = "Kaelo Taxonomy Mixin"
    _order = "sequence, name"

    name = fields.Char(required=True, index=True)
    code = fields.Char(help="Optional short code (used for imports/mapping).")
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ("name_uniq", "unique(name)", "This name already exists.")
    ]

    @api.model
    def ensure_by_name(self, name, code=None, sequence=10):
        rec = self.search([("name", "=", name)], limit=1)
        if rec:
            return rec
        return self.create({"name": name, "code": code or name, "sequence": sequence})


# ---------------------------
# Concrete taxonomies (5)
# ---------------------------
class KaeloTaxStatus(models.Model):
    _name = "kaelo.tax.status"
    _description = "Kaelo • Status"
    _inherit = "kaelo.taxonomy.mixin"


class KaeloTaxProductSimple(models.Model):
    _name = "kaelo.tax.product.simple"
    _description = "Kaelo • Product (simple)"
    _inherit = "kaelo.taxonomy.mixin"


class KaeloTaxRegion(models.Model):
    _name = "kaelo.tax.region"
    _description = "Kaelo • Region"
    _inherit = "kaelo.taxonomy.mixin"


class KaeloTaxProductOption(models.Model):
    _name = "kaelo.tax.product.option"
    _description = "Kaelo • Product Option"
    _inherit = "kaelo.taxonomy.mixin"


class KaeloTaxEapVasNote(models.Model):
    _name = "kaelo.tax.eap.vas.note"
    _description = "Kaelo • EAP/ VAS Note"
    _inherit = "kaelo.taxonomy.mixin"

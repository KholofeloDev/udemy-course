from odoo import models, fields

class RealEstate(models.Model):
    _name = 'real.estate'
    _description = 'Test Model'

    name = fields.Char(default="House", string='Name', required=True)
    price = fields.Float(string='Price')
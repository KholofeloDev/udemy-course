from odoo import fields, models, api, _
from odoo.tools import UserError




DEBUG = True

if DEBUG:
    import logging

    logger = logging.getLogger(__name__)

    def dbg(*args):
        logger.info("".join([str(a) for a in args]))

else:

    def dbg(*args):
        pass


class ResPartner(models.Model):
    _inherit = 'res.partner'

    kaelo_client = fields.Boolean()
    kaelo_consultant = fields.Boolean()
    intermediary_consultant = fields.Boolean()
    intermediary_house = fields.Boolean()
    cipc = fields.Char()
    manager_id = fields.Many2one("res.partner")
    subordinate_ids = fields.One2many("res.partner","manager_id")

    # intermediary_house fields
    kaelo_consultant_ids = fields.Many2many("res.partner","consultant_rel","house_id","consultant_id",domain="[('kaelo_consultant', '=', True)]")

    # client fields
    intermediary_house_id = fields.Many2one("res.partner")
    intermediary_consultant_id = fields.Many2one("res.partner")

class KaeloActivityTracker(models.Model):
    _name = "kaelo.activity.tracker"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char()
    date = fields.Date()
    intermediary_house_id = fields.Many2one("res.partner")
    intermediary_consultant_id = fields.Many2one("res.partner")
    kaelo_consultant_ids = fields.Many2many("res.partner")
    company_id = fields.Many2one("res.partner")
    region_id = fields.Many2one("res.country.state")
    comment = fields.Text()
    kaelo_activity_type_id = fields.Many2one("mail.activity.type")
    channel_id = fields.Many2one("discuss.channel")
    channel_message_ids = fields.One2many(related="channel_id.message_ids")
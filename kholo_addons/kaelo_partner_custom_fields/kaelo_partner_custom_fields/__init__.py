# __init__.py
from . import models

def post_init_hook(cr, registry):
    # Run once after module install/upgrade to backfill x_total_revenue
    from odoo import api, SUPERUSER_ID
    env = api.Environment(cr, SUPERUSER_ID, {})
    # If you only want clients: add ('is_client', '=', True) in the domain
    try:
        env['res.partner'].recompute_total_revenue_all(batch=50000)
    except Exception as e:
        # Optional: basic log to help if the method/field is missing
        import logging
        _logger = logging.getLogger(__name__)
        _logger.exception("post_init_hook: failed to recompute totals: %s", e)


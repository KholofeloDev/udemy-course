from odoo import fields, models,api
from datetime import date

class ProjectTask(models.Model):
    _inherit = 'project.task'

    days_left = fields.Integer(
        string="Days Left",
        compute="_compute_days_left",
        store=False
    )

    def _compute_days_left(self):
        today = date.today()
        for task in self:
            if task.date_deadline:
                # Convert datetime to date
                deadline_date = task.date_deadline.date() if hasattr(task.date_deadline, 'date') else task.date_deadline
                delta = (deadline_date - today).days
                task.days_left = delta
            else:
                task.days_left = 0

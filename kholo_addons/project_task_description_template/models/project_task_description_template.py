from odoo import fields, models


class ProjectTaskDescriptionTemplate(models.Model):
    _name = "project.task.description.template"
    _description = "Project Task Description Template"

    name = fields.Char(required=True)
    description = fields.Html(required=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company)

from odoo import models, fields, api, _

DEBUG = True

if DEBUG:
    import logging
    
    logger = logging.getLogger(__name__)
    
    
    def dbg(*args):
        logger.info("".join([str(a) for a in args]))

else:
    
    def dbg(*args):
        pass
    

class ProjectTask(models.Model):
    _inherit = 'project.task'
    
    edit_groups_ids = fields.Many2many(
        'project.access.group',
        'task_rel_edit_groups',
        string="Edit Groups"
    )
    # readonly_groups_ids = fields.Many2many(
    #     'project.access.group',
    #     'project_rel_ro_groups',
    #     string="Readonly Groups"
    # )


class ProjectProject(models.Model):
    _inherit = 'project.project'
    
    edit_groups_ids = fields.Many2many(
        'project.access.group',
        'project_rel_edit_groups',
        string="Edit Groups"
    )
    readonly_groups_ids = fields.Many2many(
        'project.access.group',
        'project_rel_ro_groups',
        string="Readonly Groups"
    )
    can_view = fields.Boolean(compute='_compute_can_view')
    
    @api.depends('edit_groups_ids','readonly_groups_ids')
    def _compute_can_view(self):
        user = self.env.user
        for rec in self:
            can_view = False
            if self.edit_groups_ids or self.readonly_groups_ids:
                if user in self.edit_groups_ids.user_ids:
                    can_view = True
                if user in self.readonly_groups_ids.user_ids:
                    can_view = True
            rec.can_view = can_view

    @api.model
    def create(self, vals):
        project = super(ProjectProject, self).create(vals)
        if vals.get("edit_groups_ids"):
            groups = project.edit_groups_ids
            for group in groups:
                if group.user_ids:  
                    project.message_subscribe(partner_ids=group.user_ids.mapped('partner_id').ids)
        return project

    def write(self, vals):
        old_users = {project.id: project.edit_groups_ids.mapped('user_ids') for project in self}
        
        res = super().write(vals)

        if 'edit_groups_ids' in vals:
            for project in self:
                new_users = project.edit_groups_ids.mapped('user_ids')
                old = old_users[project.id]

                added = new_users - old
                if added:
                    project.message_subscribe(partner_ids=added.mapped('partner_id').ids)
                removed = old - new_users
                if removed:
                    project.message_unsubscribe(partner_ids=removed.mapped('partner_id').ids)

        return res

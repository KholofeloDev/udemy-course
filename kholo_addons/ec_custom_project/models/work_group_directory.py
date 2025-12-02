from odoo import models, api, fields, _
from odoo.exceptions import UserError

class ProjectAccessGroup(models.Model):
    _inherit = 'project.access.group'

    def _ensure_dms_directory(self):
        """Create/link a DMS directory for this group with is_root_directory=True."""
        self.ensure_one()
        if 'dms.directory' not in self.env:
            return False
        if self.dms_directory_id:
            # Ensure existing directory is a root directory
            if not self.dms_directory_id.is_root_directory:
                self.dms_directory_id.sudo().write({'is_root_directory': True, 'parent_id': False})
            return self.dms_directory_id

        Storage = self.env['dms.storage'].sudo()
        Directory = self.env['dms.directory'].sudo()

        # Find a suitable storage
        storage = Storage.search([
            '|', ('company_id', '=', False), ('company_id', '=', self.env.company.id)
        ], limit=1, order='company_id desc, id asc')
        if not storage:
            raise UserError(_("No DMS Storage found. Create a DMS Storage first."))

        # Create directory as a root directory
        vals = {
            'name': self.name,
            'storage_id': storage.id,
            'is_root_directory': True,  # Ensure root directory
            'parent_id': False,  # Root directories have no parent
        }
        self.dms_directory_id = Directory.create(vals).id
        # Ensure permissions are set immediately
        self._sync_dms_permissions()
        return self.dms_directory_id

    def action_get_group_custom(self):
        """Set the directory as root and open its DMS files in the Kanban view."""
        self.ensure_one()
        if not self.dms_directory_id:
            self._ensure_dms_directory()
        if not self.dms_directory_id:
            raise UserError(_("No DMS directory associated with this group."))
        # Ensure the directory is a root directory
        if not self.dms_directory_id.is_root_directory:
            self.dms_directory_id.sudo().write({'is_root_directory': True, 'parent_id': False})
        # Open the files in the Kanban view
        return {
            'type': 'ir.actions.act_window',
            'name': _("Files for %s") % self.name,
            'res_model': 'dms.file',
            'view_mode': 'kanban',
            'views': [(self.env.ref('dms.view_dms_file_kanban').id, 'kanban')],
            'target': 'current',
            'domain': [('directory_id', '=', self.dms_directory_id.id)],
            'context': {
                'default_directory_id': self.dms_directory_id.id,
                'searchpanel_default_directory_id': self.dms_directory_id.id,
                'search_default_current_directory': 1,
            },
        }

    custom_group_id = fields.Many2one('res.groups', string='Related Security Group', readonly=True, ondelete='set null')

    @api.model_create_multi
    def create(self, vals_list):
        records = super(ProjectAccessGroup, self).create(vals_list)
        for rec in records:
            group_name = rec.name
            group_xml_id = f"custom_module.group_{group_name.lower().replace(' ', '_')}_{rec.id}"
            group = self.env['res.groups'].sudo().create({
                'name': group_name,
                'users': [(6, 0, rec.user_ids.ids)],
            })
            rec.custom_group_id = group.id
        return records

    def write(self, vals):
        res = super(ProjectAccessGroup, self).write(vals)
        for rec in self:
            if rec.custom_group_id and ('name' in vals or 'user_ids' in vals):
                update_vals = {}
                if 'name' in vals:
                    update_vals['name'] = vals['name']
                if 'user_ids' in vals:
                    update_vals['users'] = [(6, 0, rec.user_ids.ids)]
                if update_vals:
                    rec.custom_group_id.sudo().write(update_vals)

        return res

    def unlink(self):
        groups = self.mapped('custom_group_id')
        res = super(ProjectAccessGroup, self).unlink()
        if groups:
            groups.sudo().write({'active': False})  
        return res

    def _ensure_channel(self):
        self.ensure_one()
        if not self.channel_id:
            self.channel_id = self.env['discuss.channel'].create({
                'name': f"[Group] {self.name}",
                'channel_type': 'channel',   
            }).id
        return self.channel_id

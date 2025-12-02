from odoo import models, fields,api,_
from odoo.exceptions import ValidationError, UserError,AccessError
import ast
DEBUG = True

if DEBUG:
	import logging
	
	logger = logging.getLogger(__name__)
	
	
	def dbg(*args):
		logger.info("".join([str(a) for a in args]))

else:
	
	def dbg(*args):
		pass


class ProjectAccessGroupStage(models.Model):
	_name = 'project.access.group.stage'
	
	name = fields.Char()


class ProjectAccessGroup(models.Model):
	_name = 'project.access.group'
	_inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
	_description = 'Project Access Group'
	_rec_name = 'name'
	
	def chatter(self, author, msg):
		self.message_post(
			body=_(msg), subtype_xmlid='mail.mt_comment', author_id=author.partner_id.id
		)
	
	@api.model
	def default_get(self, fields_list):
		user = self.env.user
		has_internal = user.has_group('project_groups.group_project_access_user')
		has_external = user.has_group('project_groups.group_workgroup_external')
		res = super().default_get(fields_list)
		
		if has_external:
			res["group_type"] = 'external'
		if has_internal:
			res['group_type'] = 'internal'
		res['user_ids'] = [(4, self.env.user.id)]
		return res
	
	name = fields.Char(required=True)
	description = fields.Text()
	owner_id = fields.Many2one('res.users', required=True, string='Owner', default=lambda self: self.env.user)
	moderator_id = fields.Many2one('res.users', required=True, string='Moderator', default=lambda self: self.env.user)
	active = fields.Boolean(default=True,help="If the active field is set to False, it will allow you to hide the project without removing it.")
	user_ids = fields.Many2many('res.users', string='Members',domain=lambda self: self._get_user_domain())
	# todo: remove below, we already have created_by
	created_by_id = fields.Many2one('res.users', string='Created By', default=lambda self: self.env.user)
	is_user_member = fields.Boolean(compute='_compute_user_membership')
	group_stage_id = fields.Many2one('project.access.group.stage')
	# is_user_not_member = fields.Boolean(compute='_compute_user_membership')
	group_type = fields.Selection(selection=[
		('internal', "Internal"),
		('external', "External"),
	])
	channel_id = fields.Many2one('discuss.channel', string='Discuss Channel', ondelete='set null')
	dms_directory_id = fields.Many2one('dms.directory', string='DMS Directory', ondelete='set null')
	dms_access_group_id = fields.Many2one('dms.access.group', string='DMS Access Group', ondelete='set null')
	attachment_ids = fields.One2many(
		'ir.attachment', 'res_id',
		domain=lambda self: [('res_model', '=', self._name)],
		string='Attachments',
	)
	super_access = fields.Boolean(default=False, compute='_compute_super_access')
	
	def _compute_super_access(self):
		user = self.env.user
		for grp in self:
			if self.owner_id == user or self.moderator_id == user:
				grp.super_access = True
			else:
				grp.super_access = False
			
	def _compute_access_url(self):
		"""Tell portal.mixin what the portal URL is for this record."""
		super()._compute_access_url()
		for group in self:
			group.access_url = f'/my/groups/{group.id}'
	
	
	@api.model
	def web_search_read(self, domain, specification, offset=0, limit=None, order=None, count_limit=None):
		print("self.env.context",self.env.context)
		user = self.env.user
		has_internal = user.has_group('project_groups.group_project_access_user')
		has_external = user.has_group('project_groups.group_workgroup_external')
		has_sales = user.has_group('project_groups.group_workgroup_sale_marketing_external')
		extra_domain = []
		if self.env.context and self.env.context.get('is_group_user'):
			

			# Build additional domain according to groups
			# extra_domain = []

			# If user is sales or both internal + external → no extra filter
			if not (has_sales or (has_internal and has_external)):
				if has_internal and not has_external:
					extra_domain.append(('group_type', '=', 'internal'))
				elif has_external and not has_internal:
					extra_domain.append(('group_type', '=', 'external'))
			print("extra_domain=======",extra_domain)
			# Combine the existing domain with extra domain
			domain = domain or []
			domain = domain + extra_domain
			print("domain========",domain)
		else:
			if not (has_sales or (has_internal and has_external)):
				if has_internal and not has_external:
					extra_domain.append(('group_type', '=', 'internal'))
				elif has_external and not has_internal:
					extra_domain.append(('group_type', '=', 'external'))
			print("extra_domain=======",extra_domain)
			# Combine the existing domain with extra domain
			domain = domain or []
			domain = domain + extra_domain

		return super(ProjectAccessGroup,self).web_search_read(domain=domain,specification=specification,offset=offset,limit=limit,order=order,count_limit=count_limit)
	
	def action_get_group_projects(self):
		self.ensure_one()
		return {
			'type': 'ir.actions.act_window',
			'name': _("Projects for %s") % (self.name,),
			'res_model': 'project.project',
			'view_mode': 'tree,kanban,form,calendar,pivot,graph',
			'target': 'current',
			'domain': [
				'|',
				('edit_groups_ids', 'in', [self.id]),
				('readonly_groups_ids', 'in', [self.id]),
			],
			'context': {
				# tweak to taste
				'default_active': True,
				# example: pre-group by company or stage if you use those fields
				# 'group_by': 'company_id',
			},
		}
	
	def action_get_group_directory(self):
		self.ensure_one()
		return {
			'type': 'ir.actions.act_window',
			'name': _("Directory for %s") % (self.name,),
			'res_model': 'dms.directory',
			'view_mode': 'kanban,tree,form',
			'target': 'current',
			'domain': [
				('id', '=', self.dms_directory_id.id),
			],
			'context': {
				# tweak to taste
				'default_active': True,
				# example: pre-group by company or stage if you use those fields
				# 'group_by': 'company_id',
			},
		}
		
	def action_get_group_directory_perms(self):
		self.ensure_one()
		return {
			'type': 'ir.actions.act_window',
			'name': _("Permissions for %s") % (self.name,),
			'res_model': 'dms.access.group',
			'view_mode': 'tree,form',
			'target': 'current',
			'domain': [
				('id', 'in', self.dms_directory_id.group_ids.ids),
			],
			'context': {
				# tweak to taste
				'default_active': True,
				# example: pre-group by company or stage if you use those fields
				# 'group_by': 'company_id',
			},
		}
	
	def action_get_group_tasks(self):
		self.ensure_one()
		return {
			'type': 'ir.actions.act_window',
			'name': _("Tasks for %s") % (self.name,),
			'res_model': 'project.task',
			'view_mode': 'tree,kanban,form,calendar,pivot,graph',
			'target': 'current',
			'domain': [
				('edit_groups_ids', 'in', [self.id]),
			],
			'context': {
				'group_by': 'project_id',
				'default_project_id': False,
			},
		}
	
	# def action_open_chatter_composer(self):
	#   self.ensure_one()
	#   compose_form = self.env.ref('mail.email_compose_message_wizard_form')
	#   ctx = {
	#       'default_model': self._name,
	#       'default_res_ids': [self.id],
	#       'default_composition_mode': 'comment',  # comment to chatter (not email)
	#       # optional conveniences:
	#       # 'default_is_log': True,
	#       # 'mail_post_autofollow': True,
	#   }
	#   return {
	#       'type': 'ir.actions.act_window',
	#       'res_model': 'mail.compose.message',
	#       'view_mode': 'form',
	#       'views': [(compose_form.id, 'form')],
	#       'target': 'new',
	#       'context': ctx,
	#   }
	
	# ---------- helpers ----------
	# def _ensure_dms_access_group(self):
	#   """Create/link a DMS access group (1:1) and mirror members."""
	#   self.ensure_one()
	#   if 'dms.access.group' not in self.env:
	#       return False
	#
	#   if not self.dms_access_group_id:
	#       self.dms_access_group_id = self.env['dms.access.group'].sudo().create({
	#           'name': f"[Group] {self.name}",
	#       }).id
	#
	#   grp = self.dms_access_group_id.sudo()
	#   # prefer partner_ids, fallback to user_ids (depends on your DMS flavor)
	#   if 'partner_ids' in grp._fields:
	#       desired_partner_ids = set(self.user_ids.mapped('partner_id').ids)
	#       existing_partner_ids = set(grp.partner_ids.ids)
	#       add_pids = list(desired_partner_ids - existing_partner_ids)
	#       rmv_pids = list(existing_partner_ids - desired_partner_ids)
	#       if add_pids:
	#           grp.write({'partner_ids': [(4, pid) for pid in add_pids]})
	#       if rmv_pids:
	#           grp.write({'partner_ids': [(3, pid) for pid in rmv_pids]})
	#   elif 'user_ids' in grp._fields:
	#       desired_user_ids = set(self.user_ids.ids)
	#       existing_user_ids = set(grp.user_ids.ids)
	#       add_uids = list(desired_user_ids - existing_user_ids)
	#       rmv_uids = list(existing_user_ids - desired_user_ids)
	#       if add_uids:
	#           grp.write({'user_ids': [(4, uid) for uid in add_uids]})
	#       if rmv_uids:
	#           grp.write({'user_ids': [(3, uid) for uid in rmv_uids]})
	#   return self.dms_access_group_id
	
	# this functionality only gives read access to users in the group. Needs to change in order that the users have create, delete and write access as well so that they can upload the file.
	# def _ensure_dms_access_group(self):
	#     """Create/link a DMS access group (1:1) and mirror members to explicit_user_ids."""
	#     self.ensure_one()
	#     if 'dms.access.group' not in self.env:
	#         return False
	
	#     if not self.dms_access_group_id:
	#         self.dms_access_group_id = self.env['dms.access.group'].sudo().create({
	#             'name': f"[Group] {self.name}",
	#         }).id
	
	#     grp = self.dms_access_group_id.sudo()
	
	#     # Hard-bind to the field you confirmed
	#     if 'explicit_user_ids' not in grp._fields:
	#         raise UserError(_("DMS Access Group lacks 'explicit_user_ids'. Check your DMS addon."))
	
	#     # Set exact membership (adds/removes in one go)
	#     grp.write({'explicit_user_ids': [(6, 0, self.user_ids.ids)]})
	#     return self.dms_access_group_id

	# ---------------------------------------------------------------------------
	# DMS Access Group Helper
	# ---------------------------------------------------------------------------
	# Ensures a 1:1 dms.access.group
	# Grants create/write (and optionally unlink) permissions by default
	# Mirrors members (+ owner & moderator) to explicit_user_ids
	# ---------------------------------------------------------------------------
	def _ensure_dms_access_group(self):
		"""Create/link a DMS access group (1:1), ensure perms, and mirror members."""
		"""Create/link a DMS access group (1:1), ensure perms, and mirror members."""
		self.ensure_one()
		if 'dms.access.group' not in self.env:
			return False

		# Create once

		# Create once
		if not self.dms_access_group_id:
			self.dms_access_group_id = self.env['dms.access.group'].sudo().create({
				'name': f"[Group] {self.name}",
				# ✅ default rights for Work Group directories
				'perm_create': True,
				'perm_write': True,
				# set your policy for delete; True = allow delete, False = disallow
				'perm_unlink': True,
				# ✅ default rights for Work Group directories
				'perm_create': True,
				'perm_write': True,
				# set your policy for delete; True = allow delete, False = disallow
				'perm_unlink': True,
			}).id


		grp = self.dms_access_group_id.sudo()

		# Backfill/ensure perms for pre-existing groups
		to_set = {}
		if 'perm_create' in grp._fields and not grp.perm_create:
			to_set['perm_create'] = True
		if 'perm_write' in grp._fields and not grp.perm_write:
			to_set['perm_write'] = True
		if 'perm_unlink' in grp._fields and grp.perm_unlink is False:
			# keep True to allow delete; change to False if you want to forbid deletes
			to_set['perm_unlink'] = True
		if to_set:
			grp.write(to_set)

		# Mirror membership to explicit_user_ids (includes owner & moderator)

		# Backfill/ensure perms for pre-existing groups
		to_set = {}
		if 'perm_create' in grp._fields and not grp.perm_create:
			to_set['perm_create'] = True
		if 'perm_write' in grp._fields and not grp.perm_write:
			to_set['perm_write'] = True
		if 'perm_unlink' in grp._fields and grp.perm_unlink is False:
			# keep True to allow delete; change to False if you want to forbid deletes
			to_set['perm_unlink'] = True
		if to_set:
			grp.write(to_set)

		# Mirror membership to explicit_user_ids (includes owner & moderator)
		if 'explicit_user_ids' not in grp._fields:
			raise UserError(_("DMS Access Group lacks 'explicit_user_ids'. Check your DMS addon."))

		desired_user_ids = (self.user_ids | self.owner_id | self.moderator_id).ids
		grp.write({'explicit_user_ids': [(6, 0, desired_user_ids)]})


		desired_user_ids = (self.user_ids | self.owner_id | self.moderator_id).ids
		grp.write({'explicit_user_ids': [(6, 0, desired_user_ids)]})

		return self.dms_access_group_id
	
	def _ensure_dms_directory(self):
		"""Create/link a DMS directory for this group."""
		self.ensure_one()
		if 'dms.directory' not in self.env:
			return False
		if self.dms_directory_id:
			return self.dms_directory_id
		
		Storage = self.env['dms.storage']
		Directory = self.env['dms.directory']
		
		storage = Storage.search([
			'|', ('company_id', '=', False), ('company_id', '=', self.env.company.id)
		], limit=1, order='company_id desc, id asc')
		if not storage:
			raise UserError(_("No DMS Storage found. Create a DMS Storage first."))
		
		parent_id = False
		parent_param = self.env['ir.config_parameter'].sudo().get_param('project_groups.dms_parent_directory_id')
		if parent_param:
			try:
				parent = Directory.browse(int(parent_param)).exists()
				parent_id = parent.id if parent else False
			except Exception:
				parent_id = False
		else:
			raise UserError(_("No DMS Parent Directory found. Please ask administrator to set it first."))
		
		vals = {'name': self.name, 'storage_id': storage.id}
		if parent_id:
			vals['parent_id'] = parent_id
		
		self.dms_directory_id = Directory.create(vals).id
		return self.dms_directory_id
	
	def _sync_dms_permissions(self):
		"""
		Give the linked DMS ACCESS GROUP full access to the directory.
		Prefer group-based ACL via dms.access.access_group_id; fallback to partner ACLs.
		"""
		self.ensure_one()
		if 'dms.access' not in self.env or not self.dms_directory_id:
			return
		
		Access = self.env['dms.access'].sudo()
		directory = self.dms_directory_id.sudo()
		
		# ensure the group and detect the correct M2O field name on dms.access
		grp = self._ensure_dms_access_group() if 'dms.access.group' in self.env else False
		group_field = None
		if grp:
			# Typical OCA naming is 'access_group_id'; keep 'group_id' as safety net.
			if 'access_group_id' in Access._fields:
				group_field = 'access_group_id'
			elif 'group_id' in Access._fields:
				group_field = 'group_id'
		
		if grp and group_field:
			# remove existing group ACLs for this directory (keep any partner ACLs intact)
			Access.search([('directory_id', '=', directory.id), (group_field, '!=', False)]).unlink()
			Access.create({
				'directory_id': directory.id,
				group_field: grp.id,
				'perm_read': True,
				'perm_write': True,
				'perm_create': True,
				'perm_unlink': True,
			})
			return
		
		# Fallback: per-partner ACLs
		if 'partner_id' in Access._fields:
			desired_partner_ids = set(self.user_ids.mapped('partner_id').ids)
			existing = Access.search([('directory_id', '=', directory.id), ('partner_id', '!=', False)])
			existing_by_pid = {a.partner_id.id: a for a in existing}
			for pid in desired_partner_ids:
				acc = existing_by_pid.get(pid)
				if acc:
					acc.write({'perm_read': True, 'perm_write': True, 'perm_create': True, 'perm_unlink': True})
				else:
					Access.create({
						'directory_id': directory.id,
						'partner_id': pid,
						'perm_read': True,
						'perm_write': True,
						'perm_create': True,
						'perm_unlink': True,
					})
			to_remove = [acc.id for pid, acc in existing_by_pid.items() if pid not in desired_partner_ids]
			if to_remove:
				Access.browse(to_remove).unlink()
	
	def _ensure_channel(self):
		self.ensure_one()
		if not self.channel_id:
			self.channel_id = self.env['discuss.channel'].create({
				'name': f"[Group] {self.name}",
				'channel_type': 'group',
				# 'privacy': 'private',  # invite-only
			}).id
		return self.channel_id
	
	def _sync_channel_members(self):
		"""Mirror user_ids (partners) into the channel membership."""
		self.ensure_one()
		channel = self._ensure_channel().sudo()
		desired_partner_ids = set(self.user_ids.mapped('partner_id').ids)
		current_partner_ids = set(channel.channel_member_ids.mapped('partner_id.id'))
		
		to_add = list(desired_partner_ids - current_partner_ids)
		to_remove = list(current_partner_ids - desired_partner_ids)
		
		if to_add:
			channel.add_members(to_add)  # expects partner IDs
		if to_remove and hasattr(channel, 'remove_members'):
			channel.remove_members(to_remove)  # Odoo 17 has this
	
	# ---------- lifecycle ----------
	@api.model_create_multi
	def create(self, vals):
		for val in vals:
			user = self.env.user
			has_internal = user.has_group('project_groups.group_project_access_user')
			has_external = user.has_group('project_groups.group_workgroup_external')
			has_sales = user.has_group('project_groups.group_workgroup_sale_marketing_external')

			# If user is only internal (not external or sales)
			if has_internal and not has_external and not has_sales:
				if val.get('group_type') == 'external':
					raise AccessError(_("You are not allowed to create External Project Access Groups."))

			# If user is only external (not internal or sales)
			elif has_external and not has_internal and not has_sales:
				if val.get('group_type') == 'internal':
					raise AccessError(_("You are not allowed to create Internal Project Access Groups."))
			
		rec = super().create(vals)
		rec._ensure_channel()
		rec._sync_channel_members()
		directory = False
		group = False
		if 'dms.directory' in self.env:
			directory = rec._ensure_dms_directory()
		if 'dms.access.group' in self.env:
			group = rec._ensure_dms_access_group()
		if directory and group:
			directory.sudo().write({'group_ids': [(4, group.id)]})
		if 'dms.access' in self.env:
			rec._sync_dms_permissions()
		return rec

	@api.model
	def _get_user_domain(self):
		user = self.env.user
		has_internal = user.has_group('project_groups.group_project_access_user')
		has_external = user.has_group('project_groups.group_workgroup_external')
		has_sales = user.has_group('project_groups.group_workgroup_sale_marketing_external')

		# If user belongs to both internal & external groups OR sales group → no restriction
		if (has_internal and has_external) or has_sales:
			return []

		# Only internal group → show only internal users
		if has_internal and not has_external and not has_sales:
			return [('groups_id', 'in', [self.env.ref('project_groups.group_project_access_user').id])]

		# Only external group → show only external users
		if has_external and not has_internal and not has_sales:
			return [('groups_id', 'in', [self.env.ref('project_groups.group_workgroup_external').id])]

		# Default no restriction
		return []
	
	def write(self, vals):
		res = super().write(vals)
		# dms loop
		for rec in self:
			if 'dms.directory' in self.env:
				# ensure dir and keep name aligned
				if not rec.dms_directory_id:
					rec._ensure_dms_directory()
				if 'name' in vals and rec.dms_directory_id:
					rec.dms_directory_id.sudo().write({'name': rec.name})
			if 'dms.access.group' in self.env:
				rec._ensure_dms_access_group()
				if 'name' in vals and rec.dms_access_group_id:
					rec.dms_access_group_id.sudo().write({'name': f"[Group] {rec.name}"})
				if 'user_ids' in vals:
					rec._ensure_dms_access_group()  # ensure exists, then next line resyncs ACLs
			if 'dms.access' in self.env:
				if 'user_ids' in vals or 'name' in vals or not rec.dms_directory_id:
					rec._sync_dms_permissions()
		# channel loop
		for rec in self:
			# keep name in sync
			if 'name' in vals and rec.channel_id:
				rec.channel_id.sudo().write({'name': f"[Group] {rec.name}"})
			# ensure membership/channel up to date if users changed or channel missing
			if 'user_ids' in vals or not rec.channel_id:
				rec._ensure_channel()
				rec._sync_channel_members()
		return res
	
	# def unlink(self):
	#   # optional: archive channels when groups are deleted
	#   channels = self.mapped('channel_id')
	#   res = super().unlink()
	#   # channel stuff
	#   if channels:
	#       channels.sudo().write({'active': False})
	#   # dms stuff
	#   dirs = self.mapped('dms_directory_id')
	#   dms_groups = self.mapped('dms_group_id')
	#   if dirs:
	#       dirs.sudo().write({'active': False})
	#   if dms_groups:
	#       dms_groups.sudo().write({'active': False})
	#   return res
	
	def unlink(self):
		channels = self.mapped('channel_id')
		dirs = self.mapped('dms_directory_id')
		dms_access_groups = self.mapped('dms_access_group_id')
		res = super().unlink()
		if channels:
			channels.sudo().write({'active': False})
		if dirs:
			dirs.sudo().write({'active': False})
		if dms_access_groups:
			dms_access_groups.sudo().write({'active': False})
		return res
	
	def action_open_discuss_channel(self):
		self.ensure_one()
		Channel = self.env['discuss.channel']
		
		# 1) ensure channel
		channel = self.channel_id
		if not channel:
			channel = Channel.create({
				'name': f"[Group] {self.name}",
				'channel_type': 'group',
				# Odoo 17 uses "privacy", older DBs might still have "public"
				# 'privacy': 'private',
			})
			self.channel_id = channel.id
		
		# 2) sync members (PASS IDS)
		wanted_partner_ids = (self.user_ids.mapped('partner_id') | self.env.user.partner_id).ids
		current_partner_ids = channel.channel_member_ids.mapped('partner_id.id')
		to_add_ids = list(set(wanted_partner_ids) - set(current_partner_ids))
		if to_add_ids:
			channel.add_members(to_add_ids)
		
		# 3) open Discuss app focused on this channel
		# Try to resolve Discuss action/menu (17.0 names); fall back to legacy mail ids if needed
		action = self.env.ref('discuss.action_discuss', raise_if_not_found=False) \
				 or self.env.ref('mail.action_discuss', raise_if_not_found=False)
		menu = self.env.ref('discuss.menu_discuss', raise_if_not_found=False) \
			   or self.env.ref('mail.menu_root_discuss', raise_if_not_found=False) \
			   or self.env.ref('mail.menu_mail', raise_if_not_found=False)
		
		action_id = action.id if action else 0
		menu_id = menu.id if menu else 0
		
		# Both active_id and default_active_id are included; Discuss will use what it recognizes
		url = f"/web#action={action_id}&menu_id={menu_id}&active_id={channel.id}&default_active_id={channel.id}"
		
		return {
			'type': 'ir.actions.act_url',
			'target': 'self',
			'url': url,
		}
	
	@api.depends('user_ids')
	def _compute_user_membership(self):
		# print(kk)
		self.is_user_member = False
		for rec in self:
			if rec.user_ids and self.env.user.id in rec.user_ids.ids:
				rec.is_user_member = True
			else:
				rec.is_user_member = False
	
	def action_join_group(self):
		for rec in self:
			if self.env.user not in rec.user_ids:
				self.chatter(self.env.user,"Joined the group.")
				rec.user_ids = [(4, self.env.user.id)]
	
	def action_leave_group(self):
		for rec in self:
			if self.env.user in rec.user_ids:
				self.chatter(self.env.user, "Left the group.")
				rec.user_ids = [(3, self.env.user.id)]
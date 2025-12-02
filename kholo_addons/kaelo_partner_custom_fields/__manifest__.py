# -*- coding: utf-8 -*-
{
    "name": "Partner Custom Fields (v17 scaffold)",
    "summary": "Scaffold to extend res.partner with a new tab and example fields",
    "version": "17.0.0.8",
    "category": "Contacts",
    "author": "Garuda Development / Dylan",
    "website": "https://garudadevelopment.com",
    "license": "LGPL-3",


    "depends": ["base", "contacts", "product", "sale", "sales_team"],
    'data': [
        'security/ir.model.access.csv',
        'views/kaelo_taxonomy_menus.xml',
        'views/res_partner_views.xml',
        'data/taxonomy_seed.xml',   # <-- add this line
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    # >>> add this <<<
    "post_init_hook": "post_init_hook",
}
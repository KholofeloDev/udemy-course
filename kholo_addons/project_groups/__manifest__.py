# -*- coding: utf-8 -*-
{
    "name": "Project Access Groups system",
    "summary": """System to manage access to projects and tasks""",
    "description": """Group stuff""",
    "author": "Dylan Bridge(D-Breezy)",
    "website": "https://www.garudadevelopment.com",
    "category": "tools",
    "version": "0.1",
    # any module necessary for this one to work correctly
    "depends": ["base","mail","project","dms","calendar","project_todo"],
    # always loaded
    "data": [
        "data/mail_discuss_default_feed.xml",
        "security/security.xml",
        "security/ir.model.access.csv",
        "views/groups_views.xml",
        "views/project_views.xml",
        "views/external_link_menu.xml",
    ],
    # only loaded in demonstration mode
    "demo": [
        "demo/demo.xml",
    ],
}

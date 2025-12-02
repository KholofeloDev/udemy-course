# -*- coding: utf-8 -*-
{
    "name": "Kaelo system",
    "summary": """Container for Kaelo admin""",
    "description": """Container for admin stuff""",
    "author": "Dylan Bridge(D-Breezy)",
    "website": "https://www.garudadevelopment.com",
    "category": "tools",
    "version": "0.1",
    # any module necessary for this one to work correctly
    "depends": ["base","mail","im_livechat","website"],
    # always loaded
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "views/kaelo_center.xml",
    ],
    # only loaded in demonstration mode
    "demo": [
        "demo/demo.xml",
    ],
}

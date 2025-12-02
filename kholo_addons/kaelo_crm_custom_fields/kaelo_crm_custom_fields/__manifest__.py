{
    'name': 'Kaelo CRM Custom Fields',
    'version': '17.0.4.0.0',
    'summary': 'Custom CRM lead fields; quote generator & CRM owner groups; product groups linked to products',
    'author': 'Kaelo / Kholofelo Moropane',
    'license': 'LGPL-3',
    'depends': ['crm', 'sale_management', 'sale_crm', 'base', 'product'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'security/rules.xml',
        'data/product_groups.xml',
        'views/product_template_views.xml',
        'views/crm_lead_views.xml',
        'views/crm_lead_priority_cleanup_views.xml',
    ],
    'application': False,
    'installable': True,
}

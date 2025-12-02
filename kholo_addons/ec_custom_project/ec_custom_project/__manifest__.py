# -*- coding: utf-8 -*-
{
    'name': 'Ec Custom Project',
    'version': '17.0.1.0', 
    'description': '''Ec project task''',
    'author': 'Ensigncode Software',
    'website': "https://ensigncode.com",
    'depends': ['base','web_timeline','project','project_groups','dms'],
    'data':   [
        'views/task_deadline_view.xml',
        'views/work_group_document_view.xml',
        'views/task_kanban_fix_view.xml',
    ],  
    'application': True,
    'installable': True,
    'auto_install': False,
}


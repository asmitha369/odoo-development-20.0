{
    'name': 'Employee Transfer',
           'version': '20.0.1.0.0',
           'sequence':-9,
           'license': 'LGPL-3',
           'depends': ['base','hr','account'],
    'data': [
          'security/ir.access.csv',
          'data/ir_sequence_data.xml',
          'views/employee_transfer_views.xml',
          'views/employee_menu_views.xml'
    ],
           'application':True,
           'installable':True,

}
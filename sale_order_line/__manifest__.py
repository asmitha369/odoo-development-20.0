{
           'name': 'line wise invoicing',
           'version': '20.0.1.0.0',
           'sequence':-1,
           'license': 'LGPL-3',
           'depends': ['base','sale','account',],
    'data': [
           'views/order_line_wise_invoicing_views.xml',
           'views/res_config_settings_views.xml',
    ],
           'application':True,
           'installable':True,


}

{
    'name': 'beA.expert Connector',
    'version': '1.1',
    'category': 'Productivity',
    'summary': 'Fetch and manage beA.expert messages natively in Odoo',
    'description': 'Connects to the beA.expert API to fetch messages into Odoo.',
    'author': 'be next GmbH',
    'depends': ['base'],
    'external_dependencies': {'python': ['requests', 'cryptography', 'pycryptodomex', 'pycryptodome', 'asn1crypto']},
    'data': [
        'security/ir.model.access.csv',
        'data/bea_cron.xml',
        'views/bea_message_views.xml',
    ],
    'installable': True,
    'application': True,
}

"""Domain configuration for Sales Performance Dashboard."""

TITLE = 'Sales Performance Dashboard'
PROBLEM = 'Raw sales spreadsheets do not immediately show trends, targets, or weak products.'
TARGET_CUSTOMERS = 'Retailers, sales teams, online shops, and distributors.'
FIELDS = {'month': 'str', 'salesperson': 'str', 'revenue': 'float', 'cost': 'float', 'target': 'float', 'orders': 'float'}
DERIVED_FIELDS = [{'name': 'gross_profit', 'op': 'subtract', 'fields': ['revenue', 'cost']}, {'name': 'target_percent', 'op': 'percent', 'fields': ['revenue', 'target']}, {'name': 'average_order', 'op': 'ratio', 'fields': ['revenue', 'orders']}]
KPI_DEFINITIONS = [{'label': 'Revenue', 'op': 'sum', 'field': 'revenue'}, {'label': 'Gross profit', 'op': 'sum', 'field': 'gross_profit'}, {'label': 'Orders', 'op': 'sum', 'field': 'orders'}]
ALERT_RULES = [{'field': 'target_percent', 'op': 'lt', 'value': 80, 'message': 'Sales performance is below 80% of target'}]
SAMPLE_RECORDS = [{'month': '2026-05', 'salesperson': 'Anna', 'revenue': 18500, 'cost': 10500, 'target': 17000, 'orders': 42}, {'month': '2026-06', 'salesperson': 'David', 'revenue': 12200, 'cost': 7600, 'target': 16000, 'orders': 31}]

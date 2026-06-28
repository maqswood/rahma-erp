"""
Management command to seed initial data for Rahma ERP.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.db import transaction


class Command(BaseCommand):
    help = 'Seed initial data: branches, units, categories, expense categories, chart of accounts'

    @transaction.atomic
    def handle(self, *args, **options):
        self.seed_branches()
        self.seed_units()
        self.seed_categories()
        self.seed_expense_categories()
        self.seed_accounts()
        self.seed_fiscal_periods()
        self.stdout.write(self.style.SUCCESS('✅ Seed complete!'))

    def seed_branches(self):
        from apps.branches.models import Branch
        branches = [
            {'code': 'HQ', 'name': 'Head Office', 'manager_name': 'Owner', 'status': 'active'},
            {'code': 'BR1', 'name': 'Branch 1 - Riyadh', 'manager_name': '', 'status': 'active'},
            {'code': 'BR2', 'name': 'Branch 2 - Jeddah', 'manager_name': '', 'status': 'active'},
        ]
        for b in branches:
            Branch.objects.get_or_create(code=b['code'], defaults=b)
        self.stdout.write(f'  Branches: {len(branches)} seeded')

    def seed_units(self):
        from apps.products.models import Unit
        units = [
            {'name': 'Piece', 'symbol': 'Pc'},
            {'name': 'Kilogram', 'symbol': 'Kg'},
            {'name': 'Gram', 'symbol': 'g'},
            {'name': 'Litre', 'symbol': 'L'},
            {'name': 'Carton', 'symbol': 'CTN'},
            {'name': 'Box', 'symbol': 'Box'},
            {'name': 'Bag', 'symbol': 'Bag'},
        ]
        for u in units:
            Unit.objects.get_or_create(name=u['name'], defaults=u)
        self.stdout.write(f'  Units: {len(units)} seeded')

    def seed_categories(self):
        from apps.products.models import Category
        categories = [
            'Food & Beverages', 'Cleaning Supplies', 'Personal Care',
            'Dairy Products', 'Frozen Foods', 'Bakery', 'Beverages',
            'Snacks', 'Household Items', 'Electronics',
        ]
        for name in categories:
            Category.objects.get_or_create(name=name)
        self.stdout.write(f'  Categories: {len(categories)} seeded')

    def seed_expense_categories(self):
        from apps.operations.models import ExpenseCategory
        cats = [
            'Rent', 'Utilities', 'Salaries', 'Transportation',
            'Marketing', 'Office Supplies', 'Maintenance & Repairs',
            'Insurance', 'Fuel', 'Miscellaneous',
        ]
        for name in cats:
            ExpenseCategory.objects.get_or_create(name=name)
        self.stdout.write(f'  Expense categories: {len(cats)} seeded')

    def seed_accounts(self):
        from apps.accounting.models import AccountType, Account
        # Account types
        type_map = {}
        for name in ['asset', 'liability', 'equity', 'income', 'expense']:
            obj, _ = AccountType.objects.get_or_create(name=name)
            type_map[name] = obj

        accounts = [
            # Assets
            ('1000', 'Cash on Hand',            'asset',     False),
            ('1010', 'Cash at Bank',             'asset',     False),
            ('1100', 'Accounts Receivable',      'asset',     True),
            ('1200', 'Inventory',                'asset',     True),
            ('1500', 'Fixed Assets',             'asset',     False),
            # Liabilities
            ('2000', 'Accounts Payable',         'liability', True),
            ('2100', 'VAT Payable',              'liability', False),
            ('2200', 'Accrued Salaries',         'liability', False),
            # Equity
            ('3000', "Owner's Equity",           'equity',    False),
            ('3100', 'Retained Earnings',        'equity',    False),
            # Income
            ('4000', 'Sales Revenue',            'income',    False),
            ('4100', 'Other Income',             'income',    False),
            # Expenses
            ('5000', 'Cost of Goods Sold',       'expense',   False),
            ('5100', 'Salaries Expense',         'expense',   False),
            ('5200', 'Rent Expense',             'expense',   False),
            ('5300', 'Utilities Expense',        'expense',   False),
            ('5400', 'Transportation Expense',   'expense',   False),
            ('5500', 'Marketing Expense',        'expense',   False),
            ('5900', 'Miscellaneous Expense',    'expense',   False),
        ]

        for code, name, atype, is_control in accounts:
            Account.objects.get_or_create(
                account_code=code,
                defaults={
                    'account_name': name,
                    'account_type': type_map[atype],
                    'is_control_account': is_control,
                }
            )
        self.stdout.write(f'  Accounts: {len(accounts)} seeded')

    def seed_fiscal_periods(self):
        from apps.accounting.models import FiscalPeriod
        from datetime import date
        today = date.today()
        # Seed last 3 months + current month
        import calendar
        year, month = today.year, today.month
        created = 0
        for _ in range(4):
            _, created_flag = FiscalPeriod.objects.get_or_create(year=year, month=month)
            if created_flag:
                created += 1
            month -= 1
            if month == 0:
                month = 12
                year -= 1
        self.stdout.write(f'  Fiscal periods: {created} created')

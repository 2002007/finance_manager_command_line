
import argparse
from auth import register, login
from models import add_transaction, list_transactions, monthly_report, yearly_report, set_budget, get_budgets, delete_transaction, update_transaction
from tabulate import tabulate
from datetime import datetime

def parse_args():
    p = argparse.ArgumentParser(description='PFM CLI')
    sub = p.add_subparsers(dest='cmd')
    sub.add_parser('init')
    reg = sub.add_parser('register')
    reg.add_argument('--username', required=True)
    reg.add_argument('--password', required=True)
    ln = sub.add_parser('login')
    ln.add_argument('--username', required=True)
    ln.add_argument('--password', required=True)
    add = sub.add_parser('add')
    add.add_argument('--username', required=True)
    add.add_argument('--password', required=True)
    add.add_argument('--type', choices=['income','expense'], required=True)
    add.add_argument('--amount', type=float, required=True)
    add.add_argument('--category', required=True)
    add.add_argument('--note', default='')
    add.add_argument('--date', default=None)
    report = sub.add_parser('report')
    report.add_argument('--username', required=True)
    report.add_argument('--password', required=True)
    report.add_argument('--month')  # YYYY-MM
    report.add_argument('--year')   # YYYY
    return p.parse_args()

def cmd_init(args):
    from db import init_db
    init_db()
    print('DB initialized')

def cmd_register(args):
    ok = register(args.username, args.password)
    print('Registered' if ok else 'Registration failed (username exists?)')

def cmd_login(args):
    user = login(args.username, args.password)
    print('Login success' if user else 'Login failed')

def cmd_add(args):
    user = login(args.username, args.password)
    if not user:
        print('Auth failed'); return
    add_transaction(user['id'], args.type, args.amount, args.category, args.note, args.date)
    print('Transaction added')

def cmd_report(args):
    user = login(args.username, args.password)
    if not user:
        print('Auth failed'); return
    if args.month:
        r = monthly_report(user['id'], args.month)
        print('Monthly report for', args.month)
        print('Income:', r['income'], 'Expenses:', r['expenses'], 'Savings:', r['savings'])
        rows = []
        for c,v in r['by_category'].items():
            rows.append([c, v.get('income',0), v.get('expense',0)])
        if rows:
            print(tabulate(rows, headers=['Category','Income','Expense']))
    elif args.year:
        r = yearly_report(user['id'], args.year)
        print('Yearly report for', args.year)
        print('Income:', r['income'], 'Expenses:', r['expenses'], 'Savings:', r['savings'])
    else:
        txs = list_transactions(user['id'])
        rows = [[t['id'], t['date'], t['type'], t['category'], t['amount'], t['note']] for t in txs]
        print(tabulate(rows, headers=['ID','Date','Type','Category','Amount','Note']))

def main():
    args = parse_args()
    if args.cmd == 'init':
        cmd_init(args)
    elif args.cmd == 'register':
        cmd_register(args)
    elif args.cmd == 'login':
        cmd_login(args)
    elif args.cmd == 'add':
        cmd_add(args)
    elif args.cmd == 'report':
        cmd_report(args)
    else:
        print('No command. Use --help or run main interactive menu in main.py')

if __name__ == '__main__':
    main()

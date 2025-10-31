
import getpass
from db import init_db
from auth import register, login
from models import add_transaction, list_transactions, monthly_report, yearly_report, set_budget, get_budgets, delete_transaction, update_transaction
from backup_restore import backup_to, restore_from
from tabulate import tabulate
from datetime import datetime
import sys

def pause():
    input('\nPress Enter to continue...')

def interactive_menu():
    init_db()
    user = None
    while True:
        print('\n=== Personal Finance Manager ===')
        if not user:
            print('1) Register')
            print('2) Login')
            print('0) Exit')
            c = input('Choose: ').strip()
            if c == '1':
                username = input('username: ')
                password = getpass.getpass('password: ')
                ok = register(username, password)
                print('Registered' if ok else 'Failed')
            elif c == '2':
                username = input('username: ')
                password = getpass.getpass('password: ')
                user = login(username, password)
                if user:
                    print('Welcome', user['username'])
                else:
                    print('Auth failed')
            elif c == '0':
                sys.exit(0)
            else:
                print('Invalid')
        else:
            print(f"Logged in as: {user['username']}")
            print('1) Add transaction')
            print('2) List transactions')
            print('3) Monthly report')
            print('4) Yearly report')
            print('5) Set budget for month')
            print('6) Show budgets for month & check limits')
            print('7) Backup DB')
            print('8) Restore DB from path')
            print('9) Logout')
            print('0) Exit')
            c = input('Choose: ').strip()
            if c == '1':
                ttype = input('type (income/expense): ').strip()
                amt = float(input('amount: '))
                cat = input('category: ').strip()
                note = input('note (optional): ').strip()
                add_transaction(user['id'], ttype, amt, cat, note, None)
                print('Added')
            elif c == '2':
                txs = list_transactions(user['id'])
                rows = [[t['id'], t['date'], t['type'], t['category'], t['amount'], t['note']] for t in txs]
                print(tabulate(rows, headers=['ID','Date','Type','Category','Amount','Note']))
            elif c == '3':
                month = input('Month (YYYY-MM): ').strip()
                r = monthly_report(user['id'], month)
                print('Income:', r['income'], 'Expenses:', r['expenses'], 'Savings:', r['savings'])
                rows = [[k,v.get('income',0), v.get('expense',0)] for k,v in r['by_category'].items()]
                print(tabulate(rows, headers=['Category','Income','Expense']))
            elif c == '4':
                year = input('Year (YYYY): ').strip()
                r = yearly_report(user['id'], year)
                print('Income:', r['income'], 'Expenses:', r['expenses'], 'Savings:', r['savings'])
            elif c == '5':
                month = input('Month (YYYY-MM): ').strip()
                cat = input('Category: ').strip()
                amt = float(input('Budget amount: '))
                set_budget(user['id'], cat, month, amt)
                print('Budget set')
            elif c == '6':
                month = input('Month (YYYY-MM): ').strip()
                budgets = get_budgets(user['id'], month)
                rows = [[b['category'], b['amount']] for b in budgets]
                print(tabulate(rows, headers=['Category','Budget']))
                # check limits
                r = monthly_report(user['id'], month)
                over = []
                for cat, vals in r['by_category'].items():
                    spent = vals.get('expense', 0)
                    for b in budgets:
                        if b['category'] == cat and spent > b['amount']:
                            over.append((cat, spent, b['amount']))
                if over:
                    print('\nOver budget:')
                    print(tabulate(over, headers=['Category','Spent','Budget']))
                else:
                    print('\nNo budgets exceeded')
            elif c == '7':
                path = input('Backup path (e.g. ./backups/pfm_backup.db): ').strip()
                out = backup_to(path)
                print('Backed up to', out)
            elif c == '8':
                path = input('Path to backup to restore from: ').strip()
                try:
                    out = restore_from(path)
                    print('Restored DB from', out)
                except Exception as e:
                    print('Restore failed:', e)
            elif c == '9':
                user = None
            elif c == '0':
                sys.exit(0)
            else:
                print('Invalid choice')
        pause()

if __name__ == '__main__':
    interactive_menu()

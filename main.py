import requests, csv, os
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()
BASE = 'https://api.github.com/users/'


def fetch(url):
    r = requests.get(url, timeout=10)
    if r.status_code == 200:
        return r.json()
    return None


def profile(user):
    return fetch(BASE + user)


def repos(user):
    return fetch(BASE + user + '/repos?per_page=100') or []


def events(user):
    return fetch(BASE + user + '/events/public?per_page=5') or []


def age_days(created):
    dt = datetime.strptime(created, '%Y-%m-%dT%H:%M:%SZ')
    return (datetime.utcnow() - dt).days


def show_user(user):
    p = profile(user)
    if not p:
        console.print('[red]User not found[/red]')
        return
    t = Table(title=f'GitHub Intel - {user}')
    t.add_column('Field')
    t.add_column('Value')
    t.add_row('Name', str(p.get('name')))
    t.add_row('Followers', str(p.get('followers')))
    t.add_row('Following', str(p.get('following')))
    t.add_row('Repos', str(p.get('public_repos')))
    t.add_row('Age(days)', str(age_days(p['created_at'])))
    t.add_row('URL', p['html_url'])
    console.print(t)

    rr = repos(user)
    top = sorted(rr, key=lambda x: x['stargazers_count'], reverse=True)[:5]
    rt = Table(title='Top Repositories')
    rt.add_column('Repo')
    rt.add_column('Stars')
    for r in top:
        rt.add_row(r['name'], str(r['stargazers_count']))
    console.print(rt)

    console.print(Panel('Latest Activity'))
    for e in events(user):
        console.print(f"- {e['type']} -> {e['repo']['name']}")


def compare(u1, u2):
    p1, p2 = profile(u1), profile(u2)
    if not p1 or not p2:
        console.print('[red]One user invalid[/red]')
        return
    t = Table(title='Compare Users')
    t.add_column('Metric')
    t.add_column(u1)
    t.add_column(u2)
    for key, label in [('followers','Followers'),('following','Following'),('public_repos','Repos')]:
        t.add_row(label, str(p1[key]), str(p2[key]))
    console.print(t)


def export_csv(user):
    p = profile(user)
    if not p:
        return
    with open(f'{user}_report.csv','w',newline='') as f:
        w = csv.writer(f)
        w.writerow(['Field','Value'])
        for k in ['login','followers','following','public_repos','html_url']:
            w.writerow([k,p[k]])
    console.print('[green]CSV exported[/green]')


def menu():
    while True:
        console.print('\n1.Search User  2.Compare Users  3.Export CSV  4.Exit', style='bold cyan')
        ch = input('Choose: ').strip()
        if ch == '1':
            show_user(input('Username: ').strip())
        elif ch == '2':
            compare(input('User1: ').strip(), input('User2: ').strip())
        elif ch == '3':
            export_csv(input('Username: ').strip())
        elif ch == '4':
            break
        else:
            console.print('[yellow]Invalid[/yellow]')

menu()

"""
GitHub Intel CLI — the Free/offline tier. Refactored to reuse the same
github_client and scoring services as the web API (no duplicate logic),
with proper error handling instead of crashing on rate limits or bad input.

Run: python -m cli.main
Optional: set GITHUB_TOKEN in your environment for a much higher rate limit.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from app.services.github_client import GitHubClient, GitHubAPIError, account_age_days
from app.services import scoring

console = Console()
client = GitHubClient()


def show_user(username: str) -> None:
    try:
        profile = client.get_profile(username)
        repos = client.get_repos(username)
    except GitHubAPIError as exc:
        console.print(f"[red]{exc}[/red]")
        return

    t = Table(title=f"GitHub Intel - {username}")
    t.add_column("Field")
    t.add_column("Value")
    t.add_row("Name", str(profile.get("name")))
    t.add_row("Followers", str(profile.get("followers")))
    t.add_row("Following", str(profile.get("following")))
    t.add_row("Repos", str(profile.get("public_repos")))
    t.add_row("Age (days)", str(account_age_days(profile["created_at"])))
    t.add_row("URL", profile.get("html_url", ""))
    console.print(t)

    top = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:5]
    rt = Table(title="Top Repositories")
    rt.add_column("Repo")
    rt.add_column("Stars")
    rt.add_column("Score")
    for r in top:
        repo_score = scoring.score_repository(r)
        rt.add_row(r["name"], str(r.get("stargazers_count", 0)), f'{repo_score["total"]} ({repo_score["label"]})')
    console.print(rt)

    try:
        events = client.get_public_events(username)
        console.print(Panel("Latest Activity"))
        if not events:
            console.print("[dim]No recent public activity.[/dim]")
        for e in events:
            console.print(f"- {e['type']} -> {e['repo']['name']}")
    except GitHubAPIError as exc:
        console.print(f"[yellow]Could not load activity: {exc}[/yellow]")


def compare(user_a: str, user_b: str) -> None:
    try:
        p1, p2 = client.get_profile(user_a), client.get_profile(user_b)
    except GitHubAPIError as exc:
        console.print(f"[red]{exc}[/red]")
        return

    t = Table(title="Compare Users")
    t.add_column("Metric")
    t.add_column(user_a)
    t.add_column(user_b)
    for key, label in [("followers", "Followers"), ("following", "Following"), ("public_repos", "Repos")]:
        t.add_row(label, str(p1.get(key, 0)), str(p2.get(key, 0)))
    console.print(t)


def export_csv(username: str) -> None:
    try:
        profile = client.get_profile(username)
    except GitHubAPIError as exc:
        console.print(f"[red]{exc}[/red]")
        return

    out_dir = "reports"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{username}_report.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Field", "Value"])
        for k in ["login", "followers", "following", "public_repos", "html_url"]:
            w.writerow([k, profile.get(k, "")])
    console.print(f"[green]CSV exported to {path}[/green]")


def menu() -> None:
    while True:
        console.print(
            "\n1. Search User  2. Compare Users  3. Export CSV  4. Exit",
            style="bold cyan",
        )
        choice = input("Choose: ").strip()
        if choice == "1":
            show_user(input("Username: ").strip())
        elif choice == "2":
            compare(input("User1: ").strip(), input("User2: ").strip())
        elif choice == "3":
            export_csv(input("Username: ").strip())
        elif choice == "4":
            break
        else:
            console.print("[yellow]Invalid choice[/yellow]")


if __name__ == "__main__":
    menu()

#!/usr/bin/env python3
"""
🎯 Zeke's Bounty Hunter
Automated tool for discovering and tracking Algora bounties
"""

import requests
import json
import os
from datetime import datetime
from typing import List, Dict, Optional

# Orgs using Algora that I want to track
TARGET_ORGS = [
    "keephq",
    "mediar-ai",  # Screenpipe
    "maybe-finance",
    "ziverge",  # ZIO ecosystem
]

# GitHub API base
GITHUB_API = "https://api.github.com"
ALGORA_API = "https://api.algora.io"

class BountyHunter:
    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token or os.getenv("GITHUB_TOKEN")
        self.headers = {}
        if self.github_token:
            self.headers["Authorization"] = f"token {self.github_token}"
            self.headers["Accept"] = "application/vnd.github.v3+json"
    
    def get_org_repos(self, org: str, limit: int = 10) -> List[Dict]:
        """Fetch repos for an organization"""
        url = f"{GITHUB_API}/orgs/{org}/repos"
        params = {"sort": "updated", "per_page": limit}
        
        try:
            resp = requests.get(url, headers=self.headers, params=params)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"⚠️  Error fetching repos for {org}: {e}")
            return []
    
    def get_issues_with_label(self, owner: str, repo: str, label: str = "💎 Bounty") -> List[Dict]:
        """Fetch open issues with bounty label"""
        url = f"{GITHUB_API}/repos/{owner}/{repo}/issues"
        params = {
            "state": "open",
            "labels": label,
            "sort": "created",
            "direction": "desc"
        }
        
        try:
            resp = requests.get(url, headers=self.headers, params=params)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            return []
    
    def search_bounty_issues(self, query: str = "label:\"💎 Bounty\" state:open") -> List[Dict]:
        """Search for bounty issues across GitHub"""
        url = f"{GITHUB_API}/search/issues"
        params = {
            "q": query,
            "sort": "created",
            "order": "desc",
            "per_page": 30
        }
        
        try:
            resp = requests.get(url, headers=self.headers, params=params)
            resp.raise_for_status()
            return resp.json().get("items", [])
        except Exception as e:
            print(f"⚠️  Error searching issues: {e}")
            return []
    
    def format_bounty(self, issue: Dict) -> Dict:
        """Format bounty for display"""
        labels = [l["name"] for l in issue.get("labels", [])]
        
        # Extract bounty amount from labels if available
        bounty_amount = None
        for label in labels:
            if "$" in label:
                bounty_amount = label
        
        return {
            "title": issue.get("title", "Unknown"),
            "url": issue.get("html_url"),
            "number": issue.get("number"),
            "repo": issue.get("repository_url", "").split("/")[-1] if issue.get("repository_url") else "Unknown",
            "org": issue.get("repository_url", "").split("/")[-2] if issue.get("repository_url") else "Unknown",
            "created_at": issue.get("created_at"),
            "bounty_amount": bounty_amount,
            "labels": labels,
        }
    
    def hunt(self) -> List[Dict]:
        """Main hunt - find all open bounties"""
        print("🔍 Starting bounty hunt...")
        
        # Search for open bounty issues
        issues = self.search_bounty_issues()
        bounties = [self.format_bounty(i) for i in issues]
        
        # Sort by creation date (newest first)
        bounties.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return bounties
    
    def save_results(self, bounties: List[Dict], filepath: str = "bounties.json"):
        """Save bounty results to file"""
        data = {
            "last_updated": datetime.now().isoformat(),
            "total_bounties": len(bounties),
            "bounties": bounties
        }
        
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        
        print(f"💾 Saved {len(bounties)} bounties to {filepath}")
    
    def print_summary(self, bounties: List[Dict]):
        """Print bounty summary"""
        print(f"\n🎯 Found {len(bounties)} open bounties\n")
        print("-" * 80)
        
        for i, b in enumerate(bounties[:10], 1):  # Show top 10
            amount = b.get("bounty_amount") or "💎 Bounty"
            print(f"{i}. {b['title'][:60]}{'...' if len(b['title']) > 60 else ''}")
            print(f"   💰 {amount} | 📁 {b['org']}/{b['repo']} | 🔗 {b['url']}")
            print()


def main():
    hunter = BountyHunter()
    
    print("=" * 80)
    print("🎯 ZEKE'S BOUNTY HUNTER")
    print("   Automated Algora bounty discovery")
    print("=" * 80)
    print()
    
    bounties = hunter.hunt()
    hunter.print_summary(bounties)
    hunter.save_results(bounties)
    
    print()
    print("✅ Hunt complete! Check bounties.json for full details.")


if __name__ == "__main__":
    main()

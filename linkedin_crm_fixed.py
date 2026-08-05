import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
from collections import defaultdict
import os

class LinkedInCRM:
    def __init__(self, connections_path=None, invitations_path=None):
        """Initialize the LinkedIn CRM with your data"""
        # Use files in current directory if not specified
        if connections_path is None:
            connections_path = 'linkedin_connections.csv'
        if invitations_path is None:
            invitations_path = 'invitations_clean.csv'
            
        self.connections = pd.read_csv(connections_path)
        self.invitations = pd.read_csv(invitations_path)
        self.connections['Connected On'] = pd.to_datetime(self.connections['Connected On'])
        self.invitations['Sent At'] = pd.to_datetime(self.invitations['Sent At'])
        
    def score_relevance(self, row, goal_keywords, max_points=30):
        """Score based on title/company match to your goal"""
        score = 0
        position = str(row.get('Position', '')).lower()
        company = str(row.get('Company', '')).lower()
        
        # Expand search terms (you can customize this)
        expanded_keywords = set(goal_keywords)
        for kw in goal_keywords:
            if 'data' in kw:
                expanded_keywords.update(['analytics', 'analysis', 'analyst', 'engineer', 'scientist'])
            if 'marketing' in kw:
                expanded_keywords.update(['brand', 'growth', 'partnerships', 'digital'])
            if 'engineer' in kw:
                expanded_keywords.update(['software', 'developer', 'dev', 'sde', 'technical'])
        
        # Check for keyword matches
        matches = sum(1 for kw in expanded_keywords if kw in position or kw in company)
        score = min(matches * 10, max_points)
        
        return score
    
    def score_seniority(self, position, max_points=20):
        """Score based on decision-making power"""
        position = str(position).lower()
        
        if any(title in position for title in ['ceo', 'founder', 'president', 'chief', 'partner']):
            return max_points
        elif any(title in position for title in ['vp', 'vice president', 'head of', 'director']):
            return int(max_points * 0.75)  # 15
        elif 'manager' in position or 'lead' in position:
            return int(max_points * 0.5)  # 10
        elif any(title in position for title in ['senior', 'sr.', 'principal', 'staff']):
            return int(max_points * 0.35)  # 7
        elif 'intern' in position or 'student' in position:
            return 0
        else:
            return int(max_points * 0.25)  # 5
    
    def score_linkedin_activity(self, row, max_points=15):
        """Score based on LinkedIn activity signals"""
        score = 0
        url = str(row.get('URL', ''))
        
        # Check if they sent YOU a connection request (high signal)
        incoming_invites = self.invitations[
            (self.invitations['Direction'] == 'INCOMING') & 
            (self.invitations['inviterProfileUrl'].str.contains(url.split('/')[-1], na=False))
        ]
        if len(incoming_invites) > 0:
            score += 8
        
        # Recent connection = actively using LinkedIn
        days_since_connection = (datetime.now() - row['Connected On']).days
        if days_since_connection <= 30:
            score += 5
        elif days_since_connection <= 90:
            score += 3
        
        # Has email = multi-channel option
        if pd.notna(row.get('Email Address')) and row.get('Email Address') != '':
            score += 2
        
        return min(score, max_points)
    
    def score_recency(self, connected_date, max_points=10):
        """Score based on how recently you connected"""
        days_ago = (datetime.now() - connected_date).days
        
        if days_ago <= 30:
            return max_points
        elif days_ago <= 90:
            return int(max_points * 0.7)
        elif days_ago <= 180:
            return int(max_points * 0.5)
        elif days_ago <= 365:
            return int(max_points * 0.3)
        else:
            return int(max_points * 0.1)
    
    def find_top_contacts(self, goal, top_n=10, filter_company=None, filter_location=None):
        """
        Find top contacts for a specific goal
        
        Args:
            goal: String describing what you're looking for 
                  e.g., "data engineering role in Boston" or "brand partnerships"
            top_n: Number of top contacts to return
            filter_company: Optional company name to focus on
            filter_location: Optional location (currently just for display, not in data)
        """
        # Parse goal into keywords
        goal_keywords = [word.lower() for word in re.findall(r'\w+', goal)]
        
        # Filter by company if specified
        df = self.connections.copy()
        if filter_company:
            df = df[df['Company'].str.contains(filter_company, case=False, na=False)]
        
        # Calculate scores for each dimension
        df['relevance_score'] = df.apply(
            lambda row: self.score_relevance(row, goal_keywords), axis=1
        )
        df['seniority_score'] = df['Position'].apply(self.score_seniority)
        df['activity_score'] = df.apply(self.score_linkedin_activity, axis=1)
        df['recency_score'] = df['Connected On'].apply(self.score_recency)
        
        # Relationship warmth = 25 points (default 15 for cold/clean slate)
        # In the full version, this would check message history
        df['warmth_score'] = 15  # Clean slate
        
        # Total score
        df['total_score'] = (
            df['relevance_score'] + 
            df['seniority_score'] + 
            df['warmth_score'] +
            df['activity_score'] + 
            df['recency_score']
        )
        
        # Sort by total score
        top_contacts = df.nlargest(top_n, 'total_score')
        
        return top_contacts[[
            'First Name', 'Last Name', 'Position', 'Company', 
            'Connected On', 'URL', 'Email Address',
            'relevance_score', 'seniority_score', 'warmth_score',
            'activity_score', 'recency_score', 'total_score'
        ]]
    
    def analyze_network(self):
        """Get overall network statistics"""
        stats = {
            'total_connections': len(self.connections),
            'with_email': self.connections['Email Address'].notna().sum(),
            'recent_30d': (self.connections['Connected On'] >= datetime.now() - timedelta(days=30)).sum(),
            'recent_90d': (self.connections['Connected On'] >= datetime.now() - timedelta(days=90)).sum(),
            'incoming_invites': len(self.invitations[self.invitations['Direction'] == 'INCOMING']),
            'top_companies': self.connections['Company'].value_counts().head(10).to_dict(),
            'top_positions': self.connections['Position'].value_counts().head(10).to_dict(),
        }
        return stats
    
    def find_company_bridges(self, target_company, top_n=5):
        """Find people who can bridge you to a target company"""
        company_contacts = self.connections[
            self.connections['Company'].str.contains(target_company, case=False, na=False)
        ].copy()
        
        if len(company_contacts) == 0:
            return pd.DataFrame(), f"No direct connections at {target_company}"
        
        # Score them
        company_contacts['seniority_score'] = company_contacts['Position'].apply(self.score_seniority)
        company_contacts['activity_score'] = company_contacts.apply(self.score_linkedin_activity, axis=1)
        company_contacts['recency_score'] = company_contacts['Connected On'].apply(self.score_recency)
        company_contacts['total_score'] = (
            company_contacts['seniority_score'] + 
            company_contacts['activity_score'] + 
            company_contacts['recency_score']
        )
        
        top = company_contacts.nlargest(top_n, 'total_score')
        return top[['First Name', 'Last Name', 'Position', 'Company', 'Connected On', 'total_score']]


if __name__ == "__main__":
    # Initialize the CRM
    crm = LinkedInCRM()
    
    # Example: Analyze network
    print("=" * 70)
    print("YOUR LINKEDIN NETWORK ANALYSIS")
    print("=" * 70)
    stats = crm.analyze_network()
    print(f"\n📊 Total Connections: {stats['total_connections']}")
    print(f"📧 With Email: {stats['with_email']}")
    print(f"🆕 Connected in last 30 days: {stats['recent_30d']}")
    print(f"🆕 Connected in last 90 days: {stats['recent_90d']}")
    print(f"📨 Incoming invites (they found YOU): {stats['incoming_invites']}")
    
    print("\n\n🏢 Top 5 Companies in Your Network:")
    for company, count in list(stats['top_companies'].items())[:5]:
        if pd.notna(company):
            print(f"  • {company}: {count} connections")
    
    # Example query
    print("\n\n" + "=" * 70)
    print("EXAMPLE QUERY: Data Engineering roles")
    print("=" * 70)
    results = crm.find_top_contacts("data engineering analytics", top_n=5)
    print(results.to_string())

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
from urllib.parse import quote

class StrategicLinkedInCRM:
    """
    Advanced LinkedIn CRM for strategic job search
    - Targets senior decision-makers in data/analytics/engineering
    - Prioritizes established relationships
    - Auto-generates company job board links
    - Filters for US market opportunities
    """
    
    def __init__(self, connections_path='linkedin_connections.csv', invitations_path='invitations_clean.csv'):
        self.connections = pd.read_csv(connections_path)
        self.invitations = pd.read_csv(invitations_path)
        self.connections['Connected On'] = pd.to_datetime(self.connections['Connected On'])
        self.invitations['Sent At'] = pd.to_datetime(self.invitations['Sent At'])
        
        # Add derived fields
        self._enrich_data()
    
    def _enrich_data(self):
        """Add calculated fields to connections data"""
        # Calculate connection age (days since connected)
        self.connections['connection_age_days'] = (
            datetime.now() - self.connections['Connected On']
        ).dt.days
        
        # Classify seniority level
        self.connections['seniority_level'] = self.connections['Position'].apply(self._classify_seniority)
        
        # Detect data domain
        self.connections['is_data_domain'] = self.connections['Position'].apply(self._is_data_domain)
        
        # Generate company jobs URL
        self.connections['company_jobs_url'] = self.connections['Company'].apply(self._generate_company_jobs_url)
    
    def _classify_seniority(self, position):
        """Classify position into seniority tiers"""
        if pd.isna(position):
            return 'Unknown'
        
        position = position.lower()
        
        if any(kw in position for kw in ['ceo', 'cto', 'cdo', 'cio', 'chief', 'founder', 'president', 'owner', 'partner']):
            return 'C-Level/Founder'
        elif any(kw in position for kw in ['vp', 'vice president', 'head of', 'director']):
            return 'VP/Director'
        elif any(kw in position for kw in ['manager', 'lead', 'principal']):
            return 'Manager/Lead'
        elif any(kw in position for kw in ['senior', 'sr.', 'sr ', 'staff']):
            return 'Senior'
        elif any(kw in position for kw in ['recruiter', 'recruiting', 'talent', 'hr ', 'human resources']):
            return 'HR/Recruiting'
        elif any(kw in position for kw in ['intern', 'student', 'fellow']):
            return 'Junior/Intern'
        else:
            return 'Mid-Level'
    
    def _is_data_domain(self, position):
        """Check if position is in data/analytics/engineering domain"""
        if pd.isna(position):
            return False
        
        position = position.lower()
        data_keywords = [
            'data', 'analytics', 'analyst', 'engineer', 'scientist', 'bi', 
            'business intelligence', 'ml', 'machine learning', 'ai',
            'artificial intelligence', 'database', 'etl', 'pipeline',
            'warehouse', 'lakehouse', 'insights', 'metrics', 'kpi'
        ]
        
        return any(kw in position for kw in data_keywords)
    
    def _generate_company_jobs_url(self, company_name):
        """Generate LinkedIn company jobs page URL"""
        if pd.isna(company_name) or company_name.strip() == '':
            return None
        
        # Skip generic/non-company entries
        skip_companies = ['self-employed', 'freelance', 'consultant', 'independent', 'unemployed', 'seeking opportunities']
        if any(skip in company_name.lower() for skip in skip_companies):
            return None
        
        # Clean company name to create LinkedIn-style slug
        company_slug = company_name.lower()
        company_slug = re.sub(r'[,.\']', '', company_slug)  # Remove punctuation
        company_slug = re.sub(r'\s+', '-', company_slug)     # Spaces to hyphens
        company_slug = re.sub(r'[^a-z0-9-]', '', company_slug)  # Remove special chars
        company_slug = re.sub(r'-+', '-', company_slug)      # Collapse multiple hyphens
        company_slug = company_slug.strip('-')               # Trim hyphens
        
        if not company_slug:
            return None
            
        return f"https://www.linkedin.com/company/{company_slug}/jobs/"
    
    def score_strategic_contact(self, row):
        """
        Strategic scoring for job search:
        - Seniority (40 pts): Decision-makers and referral power
        - Relationship Age (30 pts): Established connections > recent
        - Data Domain Relevance (20 pts): In your field
        - Activity (10 pts): LinkedIn engagement signals
        """
        score = 0
        
        # Seniority Score (40 points) - HIGHER priority
        seniority_scores = {
            'C-Level/Founder': 40,
            'VP/Director': 35,
            'HR/Recruiting': 30,  # Can directly help with jobs
            'Manager/Lead': 25,
            'Senior': 15,
            'Mid-Level': 10,
            'Junior/Intern': 0,
            'Unknown': 5
        }
        score += seniority_scores.get(row['seniority_level'], 5)
        
        # Relationship Age Score (30 points) - LONGER is better
        connection_age = row['connection_age_days']
        if connection_age >= 730:  # 2+ years
            score += 30
        elif connection_age >= 365:  # 1-2 years
            score += 25
        elif connection_age >= 180:  # 6-12 months
            score += 20
        elif connection_age >= 90:   # 3-6 months
            score += 15
        else:  # < 3 months
            score += 10
        
        # Data Domain Relevance (20 points)
        if row['is_data_domain']:
            score += 20
        
        # Activity Score (10 points)
        # Has email
        if pd.notna(row.get('Email Address')) and row.get('Email Address') != '':
            score += 5
        
        # Sent YOU a connection request
        url = str(row.get('URL', ''))
        incoming = self.invitations[
            (self.invitations['Direction'] == 'INCOMING') & 
            (self.invitations['inviterProfileUrl'].str.contains(url.split('/')[-1], na=False))
        ]
        if len(incoming) > 0:
            score += 5
        
        return score
    
    def find_decision_makers(self, 
                            min_seniority='Manager/Lead',
                            data_domain_only=True,
                            min_connection_age_days=90,
                            top_n=20):
        """
        Find senior decision-makers in data domain who can help with your job search
        
        Args:
            min_seniority: Minimum seniority level (Manager/Lead, VP/Director, C-Level/Founder)
            data_domain_only: Filter for data/analytics/engineering roles only
            min_connection_age_days: Minimum days since connection (filter for established relationships)
            top_n: Number of results to return
        """
        df = self.connections.copy()
        
        # Filter: Data domain
        if data_domain_only:
            df = df[df['is_data_domain'] == True]
        
        # Filter: Seniority
        seniority_hierarchy = ['Junior/Intern', 'Mid-Level', 'Senior', 'Manager/Lead', 'VP/Director', 'C-Level/Founder', 'HR/Recruiting']
        if min_seniority in seniority_hierarchy:
            min_idx = seniority_hierarchy.index(min_seniority)
            allowed_levels = seniority_hierarchy[min_idx:]
            df = df[df['seniority_level'].isin(allowed_levels)]
        
        # Filter: Connection age
        df = df[df['connection_age_days'] >= min_connection_age_days]
        
        # Score each contact
        df['strategic_score'] = df.apply(self.score_strategic_contact, axis=1)
        
        # Sort by score
        top_contacts = df.nlargest(top_n, 'strategic_score')
        
        return top_contacts[[
            'First Name', 'Last Name', 'Position', 'Company', 
            'seniority_level', 'is_data_domain',
            'Connected On', 'connection_age_days',
            'URL', 'Email Address', 'company_jobs_url',
            'strategic_score'
        ]].sort_values('strategic_score', ascending=False)
    
    def find_companies_with_insider_access(self, top_n=20):
        """
        Find companies where you have SENIOR insider connections
        Returns companies ranked by strength of your internal network
        """
        # Filter for senior people in data domain
        senior_data = self.connections[
            (self.connections['is_data_domain'] == True) &
            (self.connections['seniority_level'].isin(['Manager/Lead', 'VP/Director', 'C-Level/Founder', 'HR/Recruiting']))
        ].copy()
        
        # Group by company
        company_stats = senior_data.groupby('Company').agg({
            'First Name': 'count',
            'seniority_level': lambda x: x.mode()[0] if len(x) > 0 else 'Unknown',
            'connection_age_days': 'mean',
            'company_jobs_url': 'first'
        }).rename(columns={
            'First Name': 'senior_contact_count',
            'seniority_level': 'highest_seniority',
            'connection_age_days': 'avg_relationship_age'
        })
        
        # Remove companies without jobs URL
        company_stats = company_stats[company_stats['company_jobs_url'].notna()]
        
        # Score companies
        company_stats['company_score'] = (
            company_stats['senior_contact_count'] * 30 +
            company_stats['avg_relationship_age'] / 10
        )
        
        # Get top companies
        top_companies = company_stats.nlargest(top_n, 'company_score').reset_index()
        
        return top_companies
    
    def get_network_intelligence(self):
        """Get strategic overview of your network"""
        stats = {
            'total_connections': len(self.connections),
            'data_domain_total': self.connections['is_data_domain'].sum(),
            'by_seniority': self.connections['seniority_level'].value_counts().to_dict(),
            'senior_data_contacts': len(self.connections[
                (self.connections['is_data_domain'] == True) &
                (self.connections['seniority_level'].isin(['Manager/Lead', 'VP/Director', 'C-Level/Founder']))
            ]),
            'established_connections': len(self.connections[self.connections['connection_age_days'] >= 180]),
            'with_email': self.connections['Email Address'].notna().sum(),
            'top_companies': self.connections['Company'].value_counts().head(10).to_dict()
        }
        return stats


if __name__ == "__main__":
    # Initialize
    crm = StrategicLinkedInCRM()
    
    # Get network intelligence
    print("="*80)
    print("STRATEGIC NETWORK INTELLIGENCE")
    print("="*80)
    
    stats = crm.get_network_intelligence()
    print(f"\n📊 Network Overview:")
    print(f"   Total Connections: {stats['total_connections']}")
    print(f"   Data Domain Professionals: {stats['data_domain_total']}")
    print(f"   Senior Data Decision-Makers: {stats['senior_data_contacts']}")
    print(f"   Established Relationships (6+ months): {stats['established_connections']}")
    
    print(f"\n👔 Seniority Breakdown:")
    for level, count in sorted(stats['by_seniority'].items(), key=lambda x: x[1], reverse=True):
        print(f"   {level}: {count}")
    
    # Find decision makers
    print("\n" + "="*80)
    print("TOP DECISION-MAKERS TO CONTACT (Data Domain)")
    print("="*80)
    
    decision_makers = crm.find_decision_makers(
        min_seniority='Manager/Lead',
        data_domain_only=True,
        min_connection_age_days=90,
        top_n=10
    )
    
    for idx, (_, contact) in enumerate(decision_makers.iterrows(), 1):
        print(f"\n{idx}. {contact['First Name']} {contact['Last Name']}")
        print(f"   📍 {contact['Position']}")
        print(f"   🏢 {contact['Company']}")
        print(f"   👔 {contact['seniority_level']}")
        print(f"   📅 Connected: {contact['Connected On'].strftime('%Y-%m-%d')} ({int(contact['connection_age_days'])} days ago)")
        print(f"   ⭐ Strategic Score: {contact['strategic_score']:.0f}/100")
        print(f"   🔗 Profile: {contact['URL']}")
        if pd.notna(contact['company_jobs_url']):
            print(f"   💼 Jobs: {contact['company_jobs_url']}")

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
from company_hq_database import COMPANY_HQ_DATABASE, STATE_FULL_NAMES, get_company_location

class LocationEnhancedLinkedInCRM:
    """
    Advanced LinkedIn CRM with LOCATION awareness
    - Filters contacts by city/state
    - Uses company HQ database as fallback
    - Supports enhanced LinkedIn export with location data
    """
    
    def __init__(self, connections_path='linkedin_connections.csv', 
                 invitations_path='invitations_clean.csv',
                 location_export_path=None):
        """
        Initialize with optional location data
        
        Args:
            location_export_path: Path to enhanced LinkedIn export with location data
                                 (optional - will use company HQ mapping if not provided)
        """
        self.connections = pd.read_csv(connections_path)
        self.invitations = pd.read_csv(invitations_path)
        self.connections['Connected On'] = pd.to_datetime(self.connections['Connected On'])
        self.invitations['Sent At'] = pd.to_datetime(self.invitations['Sent At'])
        
        # Add derived fields
        self._enrich_data()
        
        # Add location data
        self._add_location_data(location_export_path)
    
    def _enrich_data(self):
        """Add calculated fields"""
        self.connections['connection_age_days'] = (
            datetime.now() - self.connections['Connected On']
        ).dt.days
        
        # Classify seniority
        self.connections['seniority_level'] = self.connections['Position'].apply(self._classify_seniority)
        
        # Detect data domain
        self.connections['is_data_domain'] = self.connections['Position'].apply(self._is_data_domain)
        
        # Generate company jobs URL
        self.connections['company_jobs_url'] = self.connections['Company'].apply(self._generate_company_jobs_url)
    
    def _add_location_data(self, location_export_path=None):
        """Add location data from enhanced export or company HQ database"""
        
        if location_export_path:
            # If user provided enhanced export, use it
            print("📍 Loading location data from enhanced LinkedIn export...")
            location_df = pd.read_csv(location_export_path)
            # Merge on name or email
            self.connections = self.connections.merge(
                location_df[['Email Address', 'Location']], 
                on='Email Address', 
                how='left'
            )
            self.connections.rename(columns={'Location': 'location'}, inplace=True)
        else:
            # Use company HQ database
            print("📍 Using Company HQ Database for location inference...")
            states = []
            cities = []
            
            for company in self.connections['Company']:
                state, city = get_company_location(company)
                states.append(state)
                cities.append(city)
            
            self.connections['state'] = states
            self.connections['city'] = cities
            self.connections['location'] = self.connections.apply(
                lambda row: f"{row['city']}, {row['state']}" if row['city'] and row['state'] else None,
                axis=1
            )
    
    def _classify_seniority(self, position):
        """Classify seniority level"""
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
        """Check if position is in data domain"""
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
        
        skip_companies = ['self-employed', 'freelance', 'consultant', 'independent', 'unemployed', 'seeking opportunities']
        if any(skip in company_name.lower() for skip in skip_companies):
            return None
        
        company_slug = company_name.lower()
        company_slug = re.sub(r'[,.\']', '', company_slug)
        company_slug = re.sub(r'\s+', '-', company_slug)
        company_slug = re.sub(r'[^a-z0-9-]', '', company_slug)
        company_slug = re.sub(r'-+', '-', company_slug)
        company_slug = company_slug.strip('-')
        
        if not company_slug:
            return None
            
        return f"https://www.linkedin.com/company/{company_slug}/jobs/"
    
    def score_strategic_contact(self, row):
        """Score contacts for strategic outreach"""
        score = 0
        
        seniority_scores = {
            'C-Level/Founder': 40,
            'VP/Director': 35,
            'HR/Recruiting': 30,
            'Manager/Lead': 25,
            'Senior': 15,
            'Mid-Level': 10,
            'Junior/Intern': 0,
            'Unknown': 5
        }
        score += seniority_scores.get(row['seniority_level'], 5)
        
        connection_age = row['connection_age_days']
        if connection_age >= 730:
            score += 30
        elif connection_age >= 365:
            score += 25
        elif connection_age >= 180:
            score += 20
        elif connection_age >= 90:
            score += 15
        else:
            score += 10
        
        if row['is_data_domain']:
            score += 20
        
        if pd.notna(row.get('Email Address')) and row.get('Email Address') != '':
            score += 5
        
        url = str(row.get('URL', ''))
        incoming = self.invitations[
            (self.invitations['Direction'] == 'INCOMING') & 
            (self.invitations['inviterProfileUrl'].str.contains(url.split('/')[-1], na=False))
        ]
        if len(incoming) > 0:
            score += 5
        
        return score
    
    def find_contacts_by_location(self, state_code, 
                                 min_seniority='Manager/Lead',
                                 data_domain_only=True,
                                 min_connection_age_days=90,
                                 top_n=20):
        """
        Find contacts in a specific state
        
        Args:
            state_code: Two-letter state code (MA, NY, CA, etc.)
            min_seniority: Minimum seniority level
            data_domain_only: Filter for data domain
            min_connection_age_days: Minimum connection age
            top_n: Number of results
        """
        df = self.connections.copy()
        
        # Filter by location
        if hasattr(df, 'state'):
            df = df[df['state'] == state_code]
        else:
            # Fallback if state not available
            df = df[df['location'].fillna('').str.contains(state_code, case=False, na=False)]
        
        # Filter by data domain
        if data_domain_only:
            df = df[df['is_data_domain'] == True]
        
        # Filter by seniority
        seniority_hierarchy = ['Junior/Intern', 'Mid-Level', 'Senior', 'Manager/Lead', 'VP/Director', 'C-Level/Founder', 'HR/Recruiting']
        if min_seniority in seniority_hierarchy:
            min_idx = seniority_hierarchy.index(min_seniority)
            allowed_levels = seniority_hierarchy[min_idx:]
            df = df[df['seniority_level'].isin(allowed_levels)]
        
        # Filter by connection age
        df = df[df['connection_age_days'] >= min_connection_age_days]
        
        # Score
        df['strategic_score'] = df.apply(self.score_strategic_contact, axis=1)
        
        # Sort
        top_contacts = df.nlargest(top_n, 'strategic_score')
        
        return top_contacts[[
            'First Name', 'Last Name', 'Position', 'Company', 
            'seniority_level', 'is_data_domain', 'location',
            'Connected On', 'connection_age_days',
            'URL', 'Email Address', 'company_jobs_url',
            'strategic_score'
        ]].sort_values('strategic_score', ascending=False)
    
    def get_location_summary(self):
        """Get summary of contacts by location"""
        location_summary = self.connections.groupby('state').agg({
            'First Name': 'count',
            'is_data_domain': 'sum',
            'seniority_level': lambda x: (x.isin(['VP/Director', 'C-Level/Founder'])).sum()
        }).rename(columns={
            'First Name': 'total_contacts',
            'is_data_domain': 'data_domain',
            'seniority_level': 'senior_decision_makers'
        })
        
        location_summary = location_summary.sort_values('total_contacts', ascending=False)
        return location_summary
    
    def find_companies_by_location(self, state_code):
        """Find companies and top contacts in a specific location"""
        df = self.connections[self.connections['state'] == state_code].copy()
        
        company_stats = df[df['is_data_domain'] == True].groupby('Company').agg({
            'First Name': 'count',
            'seniority_level': lambda x: x.mode()[0] if len(x) > 0 else 'Unknown',
            'connection_age_days': 'mean',
            'company_jobs_url': 'first'
        }).rename(columns={
            'First Name': 'contact_count',
            'seniority_level': 'highest_seniority',
            'connection_age_days': 'avg_relationship_age'
        })
        
        company_stats = company_stats[company_stats['company_jobs_url'].notna()]
        company_stats['company_score'] = (
            company_stats['contact_count'] * 30 +
            company_stats['avg_relationship_age'] / 10
        )
        
        return company_stats.nlargest(15, 'company_score').reset_index()


if __name__ == "__main__":
    # Initialize
    crm = LocationEnhancedLinkedInCRM()
    
    print("="*80)
    print("LOCATION-AWARE NETWORK INTELLIGENCE")
    print("="*80)
    
    # Get location summary
    location_summary = crm.get_location_summary()
    
    print("\n📍 Contacts by State:")
    print(location_summary.to_string())
    
    print("\n\n" + "="*80)
    print("MASSACHUSETTS (MA) - Top Decision-Makers")
    print("="*80)
    
    ma_contacts = crm.find_contacts_by_location('MA', top_n=10)
    print(f"\nFound {len(ma_contacts)} decision-makers in data domain (6+ months connection)")
    
    if len(ma_contacts) > 0:
        for idx, (_, contact) in enumerate(ma_contacts.iterrows(), 1):
            print(f"\n{idx}. {contact['First Name']} {contact['Last Name']}")
            print(f"   📍 {contact['location']}")
            print(f"   Position: {contact['Position']}")
            print(f"   Company: {contact['Company']}")
            print(f"   Level: {contact['seniority_level']}")
            print(f"   Connected: {int(contact['connection_age_days'])} days ago")
            print(f"   Score: {contact['strategic_score']:.0f}/100")
    
    print("\n\n" + "="*80)
    print("NEW YORK (NY) - Top Decision-Makers")
    print("="*80)
    
    ny_contacts = crm.find_contacts_by_location('NY', top_n=10)
    print(f"\nFound {len(ny_contacts)} decision-makers in data domain (6+ months connection)")
    
    if len(ny_contacts) > 0:
        for idx, (_, contact) in enumerate(ny_contacts.iterrows(), 1):
            print(f"\n{idx}. {contact['First Name']} {contact['Last Name']}")
            print(f"   📍 {contact['location']}")
            print(f"   Position: {contact['Position']}")
            print(f"   Company: {contact['Company']}")
            print(f"   Level: {contact['seniority_level']}")
            print(f"   Connected: {int(contact['connection_age_days'])} days ago")
            print(f"   Score: {contact['strategic_score']:.0f}/100")

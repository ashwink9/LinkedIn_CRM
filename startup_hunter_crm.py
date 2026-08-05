import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
from startup_intelligence_database import (
    STARTUP_COMPANIES_TO_TARGET,
    STARTUP_HIRING_VELOCITY,
    HIRING_SIGNALS
)

class StartupHunterCRM:
    """
    Strategic Startup Hiring Intelligence System
    
    Combines:
    1. Your LinkedIn connections data
    2. Startup funding/hiring signals
    3. Recruiter identification
    4. Profile matching (did they hire someone like you?)
    """
    
    def __init__(self, connections_path='linkedin_connections.csv', 
                 invitations_path='invitations_clean.csv'):
        
        self.connections = pd.read_csv(connections_path)
        self.invitations = pd.read_csv(invitations_path)
        self.connections['Connected On'] = pd.to_datetime(self.connections['Connected On'])
        
        # Load startup database FIRST
        self.target_startups = STARTUP_COMPANIES_TO_TARGET
        
        # Enrich data AFTER loading startups
        self._enrich_connections()
    
    def _enrich_connections(self):
        """Add classification fields"""
        
        # Connection age
        self.connections['connection_age_days'] = (
            datetime.now() - self.connections['Connected On']
        ).dt.days
        
        # Identify startup employees
        self.connections['works_at_startup'] = self.connections['Company'].apply(
            lambda x: any(startup in str(x).lower() for startup in self.target_startups.keys()) 
            if pd.notna(x) else False
        )
        
        # Identify recruiters
        self.connections['is_recruiter'] = self.connections['Position'].apply(
            lambda x: any(kw in str(x).lower() for kw in 
                         ['recruiter', 'recruiting', 'talent', 'sourcing', 'hr specialist'])
            if pd.notna(x) else False
        )
        
        # Identify data domain
        self.connections['is_data_domain'] = self.connections['Position'].apply(
            lambda x: any(kw in str(x).lower() for kw in 
                         ['data', 'analytics', 'engineer', 'scientist', 'ml', 'ai', 'bi'])
            if pd.notna(x) else False
        )
        
        # Identify seniority
        self.connections['seniority_level'] = self.connections['Position'].apply(self._classify_seniority)
    
    def _classify_seniority(self, position):
        """Classify position seniority"""
        if pd.isna(position):
            return 'Unknown'
        
        position = position.lower()
        
        if any(kw in position for kw in ['ceo', 'founder', 'chief', 'president', 'vp', 'director', 'head of']):
            return 'Leadership'
        elif any(kw in position for kw in ['manager', 'lead', 'principal', 'senior']):
            return 'Senior'
        elif any(kw in position for kw in ['engineer', 'analyst', 'scientist', 'developer']):
            return 'Individual Contributor'
        else:
            return 'Other'
    
    # ========================================================================
    # STRATEGY 1: Find Your Connections at Target Startups
    # ========================================================================
    
    def find_connections_at_target_startups(self, data_domain_only=True, top_n=50):
        """
        Find people you know working at startups we should target
        These are your INSIDER PATHS into high-growth companies
        """
        
        results = []
        
        for startup_name, startup_data in self.target_startups.items():
            # Find connections at this startup
            startup_employees = self.connections[
                self.connections['Company'].fillna('').str.contains(startup_name, case=False, na=False)
            ].copy()
            
            if len(startup_employees) == 0:
                continue
            
            # Filter for data domain if requested
            if data_domain_only:
                startup_employees = startup_employees[startup_employees['is_data_domain'] == True]
            
            if len(startup_employees) == 0:
                continue
            
            # Add startup info
            startup_employees['startup_name'] = startup_name
            startup_employees['funding_stage'] = startup_data.get('stage', 'Unknown')
            startup_employees['startup_location'] = startup_data.get('location', 'Unknown')
            startup_employees['careers_url'] = startup_data.get('careers_url', '')
            startup_employees['crunchbase_url'] = startup_data.get('crunchbase', '')
            
            results.append(startup_employees)
        
        # Combine all
        if results:
            combined = pd.concat(results, ignore_index=True)
            
            # Score them (leadership + seniority + relationship age)
            combined['startup_insider_score'] = combined.apply(
                lambda row: self._score_startup_insider(row), axis=1
            )
            
            combined = combined.nlargest(top_n, 'startup_insider_score')
            
            return combined[[
                'First Name', 'Last Name', 'Position', 'Company', 'startup_name',
                'funding_stage', 'startup_location', 'seniority_level', 'is_data_domain',
                'connection_age_days', 'startup_insider_score', 'URL', 'careers_url',
                'crunchbase_url'
            ]].sort_values('startup_insider_score', ascending=False)
        
        return pd.DataFrame()
    
    def _score_startup_insider(self, row):
        """Score how valuable this connection is for startup access"""
        score = 0
        
        # Leadership = direct hiring authority (40 points)
        if row['seniority_level'] == 'Leadership':
            score += 40
        elif row['seniority_level'] == 'Senior':
            score += 25
        else:
            score += 10
        
        # Relationship age = established credibility (30 points)
        connection_age = row['connection_age_days']
        if connection_age >= 730:  # 2+ years
            score += 30
        elif connection_age >= 365:
            score += 20
        elif connection_age >= 180:
            score += 15
        else:
            score += 5
        
        # Data domain match (20 points)
        if row['is_data_domain']:
            score += 20
        
        # Email availability (10 points)
        if pd.notna(row.get('Email Address')) and row.get('Email Address') != '':
            score += 10
        
        return min(score, 100)
    
    # ========================================================================
    # STRATEGY 2: Find Startup Recruiters in Your Network
    # ========================================================================
    
    def find_startup_recruiters(self, top_n=20):
        """
        Find recruiters who specialize in startup hiring
        They often have exclusive access to pre-announcement roles
        """
        
        recruiters = self.connections[self.connections['is_recruiter'] == True].copy()
        
        # Score them by seniority and activity
        recruiters['recruiter_score'] = recruiters.apply(
            lambda row: self._score_recruiter(row), axis=1
        )
        
        top_recruiters = recruiters.nlargest(top_n, 'recruiter_score')
        
        return top_recruiters[[
            'First Name', 'Last Name', 'Position', 'Company',
            'seniority_level', 'connection_age_days', 'recruiter_score',
            'URL', 'Email Address'
        ]]
    
    def _score_recruiter(self, row):
        """Score recruiter value"""
        score = 0
        
        # Seniority
        seniority_scores = {
            'Leadership': 40,
            'Senior': 30,
            'Individual Contributor': 20,
            'Other': 10,
            'Unknown': 5
        }
        score += seniority_scores.get(row['seniority_level'], 5)
        
        # Relationship age
        connection_age = row['connection_age_days']
        if connection_age >= 365:
            score += 30
        elif connection_age >= 180:
            score += 20
        else:
            score += 10
        
        # Email available
        if pd.notna(row.get('Email Address')):
            score += 20
        
        return min(score, 100)
    
    # ========================================================================
    # STRATEGY 3: Find Recently Hired People (Like You) at Startups
    # ========================================================================
    
    def find_recent_hires_at_startups(self):
        """
        Find people hired at startups in the last 6 months
        If they hired someone with YOUR profile, the role likely still needs to be filled
        or the startup is actively growing the team
        
        This is a TIMING signal - shows urgency
        """
        
        startup_employees = self.find_connections_at_target_startups(data_domain_only=True)
        
        if len(startup_employees) == 0:
            return pd.DataFrame()
        
        # Filter for relatively recent connections (likely recent hires)
        recent = startup_employees[startup_employees['connection_age_days'] <= 365].copy()
        
        recent['hiring_signal_strength'] = 'STRONG - Similar hire in last 12 months'
        recent['recommended_action'] = 'Apply immediately + Contact the recent hire'
        
        return recent[[
            'First Name', 'Last Name', 'Position', 'startup_name',
            'connection_age_days', 'seniority_level', 'hiring_signal_strength',
            'recommended_action', 'URL', 'careers_url'
        ]]
    
    # ========================================================================
    # STRATEGY 4: Recruiting Pipeline Analysis
    # ========================================================================
    
    def analyze_startup_coverage(self):
        """
        Show which startups you have insider access to
        and which ones you should focus on
        """
        
        startup_connections = {}
        
        for startup_name, startup_data in self.target_startups.items():
            employees = self.connections[
                self.connections['Company'].fillna('').str.contains(startup_name, case=False, na=False)
            ]
            
            if len(employees) > 0:
                data_employees = employees[employees['is_data_domain'] == True]
                leadership = employees[employees['seniority_level'] == 'Leadership']
                
                startup_connections[startup_name] = {
                    'total_connections': len(employees),
                    'data_domain': len(data_employees),
                    'leadership': len(leadership),
                    'stage': startup_data.get('stage', 'Unknown'),
                    'location': startup_data.get('location', 'Unknown'),
                    'data_hiring_relevant': startup_data.get('data_hiring_profile', False),
                    'access_score': (len(leadership) * 40) + (len(data_employees) * 20) + (len(employees) * 5)
                }
        
        if startup_connections:
            df = pd.DataFrame(startup_connections).T
            df = df.sort_values('access_score', ascending=False)
            return df
        
        return pd.DataFrame()
    
    # ========================================================================
    # STRATEGY 5: Location-Based Startup Hunting
    # ========================================================================
    
    def find_startups_by_location(self, location='Boston, MA'):
        """
        Filter target startups by location
        Focus on Boston, SF, NYC first
        """
        
        startups_in_loc = {
            name: data for name, data in self.target_startups.items()
            if location.lower() in data.get('location', '').lower()
        }
        
        # Get connections at these startups
        results = []
        for startup_name, startup_data in startups_in_loc.items():
            employees = self.connections[
                self.connections['Company'].fillna('').str.contains(startup_name, case=False, na=False)
            ].copy()
            
            if len(employees) > 0:
                employees['startup_name'] = startup_name
                employees['startup_stage'] = startup_data.get('stage')
                employees['careers_url'] = startup_data.get('careers_url')
                results.append(employees)
        
        if results:
            return pd.concat(results, ignore_index=True)
        
        return pd.DataFrame()
    
    # ========================================================================
    # NETWORKING STRATEGY: Build a Startup Outreach List
    # ========================================================================
    
    def generate_startup_outreach_strategy(self):
        """
        Generate a comprehensive startup hunting strategy
        """
        
        strategy = {
            'your_startup_insiders': self.find_connections_at_target_startups(top_n=15),
            'your_recruiters': self.find_startup_recruiters(top_n=10),
            'recent_hires_signal': self.find_recent_hires_at_startups(),
            'startup_coverage': self.analyze_startup_coverage(),
        }
        
        return strategy


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    crm = StartupHunterCRM()
    
    print("\n" + "="*80)
    print("🚀 STARTUP HUNTER CRM - STRATEGIC ANALYSIS")
    print("="*80)
    
    # Strategy 1: Your insider connections at target startups
    print("\n" + "="*80)
    print("STRATEGY 1: YOUR INSIDER CONNECTIONS AT TARGET STARTUPS")
    print("="*80)
    print("(People you know who work at startups we should target)")
    print("(Use them to get referrals, learn about roles before they're posted)\n")
    
    insiders = crm.find_connections_at_target_startups(top_n=10)
    
    if len(insiders) > 0:
        print(f"✅ Found {len(insiders)} insider connections at startups\n")
        
        for idx, (_, person) in enumerate(insiders.iterrows(), 1):
            print(f"{idx}. {person['First Name']} {person['Last Name']}")
            print(f"   Position: {person['Position']}")
            print(f"   Startup: {person['startup_name']} ({person['funding_stage']})")
            print(f"   Location: {person['startup_location']}")
            print(f"   Connected: {int(person['connection_age_days'])} days ago")
            print(f"   Insider Score: {person['startup_insider_score']:.0f}/100")
            print(f"   LinkedIn: {person['URL']}")
            print(f"   Apply: {person['careers_url']}\n")
    else:
        print("❌ No direct connections at target startups yet")
        print("   But don't worry - see Strategy 2 (recruiters) to find openings\n")
    
    # Strategy 2: Recruiter network
    print("\n" + "="*80)
    print("STRATEGY 2: STARTUP RECRUITERS IN YOUR NETWORK")
    print("="*80)
    print("(Recruiters often know about roles before they're publicly posted)\n")
    
    recruiters = crm.find_startup_recruiters(top_n=8)
    
    if len(recruiters) > 0:
        print(f"✅ Found {len(recruiters)} recruiters in your network\n")
        
        for idx, (_, person) in enumerate(recruiters.iterrows(), 1):
            print(f"{idx}. {person['First Name']} {person['Last Name']}")
            print(f"   Position: {person['Position']}")
            print(f"   Company: {person['Company']}")
            print(f"   Score: {person['recruiter_score']:.0f}/100")
            print(f"   Profile: {person['URL']}")
            if pd.notna(person['Email Address']):
                print(f"   Email: {person['Email Address']}\n")
            else:
                print()
    else:
        print("❌ No recruiters found")
        print("   Action: Search for 'Recruiter' + 'Startup' on LinkedIn\n")
    
    # Strategy 3: Recent hires signal
    print("\n" + "="*80)
    print("STRATEGY 3: RECENT HIRES AT STARTUPS (TIMING SIGNAL)")
    print("="*80)
    print("(If they hired someone like you recently, they're likely hiring for similar roles)\n")
    
    recent_hires = crm.find_recent_hires_at_startups()
    
    if len(recent_hires) > 0:
        print(f"✅ Found {len(recent_hires)} recent hires (timing signals)\n")
        
        for idx, (_, person) in enumerate(recent_hires.head(5).iterrows(), 1):
            print(f"{idx}. {person['First Name']} {person['Last Name']}")
            print(f"   Position: {person['Position']}")
            print(f"   Startup: {person['startup_name']}")
            print(f"   Hired: {int(person['connection_age_days'])} days ago")
            print(f"   Signal: {person['hiring_signal_strength']}")
            print(f"   Action: {person['recommended_action']}\n")
    else:
        print("No recent hires found in target startups")
    
    # Strategy 4: Startup coverage
    print("\n" + "="*80)
    print("STRATEGY 4: YOUR STARTUP COVERAGE ANALYSIS")
    print("="*80)
    print("(Which startups you have the most insider access to)\n")
    
    coverage = crm.analyze_startup_coverage()
    
    if len(coverage) > 0:
        print(coverage[['total_connections', 'data_domain', 'leadership', 'stage', 'access_score']].head(10).to_string())

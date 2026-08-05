import pandas as pd
import os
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
        self.connections['Connected On'] = pd.to_datetime(self.connections['Connected On'], format='mixed')
        self.invitations['Sent At'] = pd.to_datetime(self.invitations['Sent At'], format='mixed')
        
        # Load H1B filings database
        self._load_h1b_filings()
        
        # Add derived fields
        self._enrich_data()
        
        # Add location data
        self._add_location_data(location_export_path)
    
    def _enrich_data(self):
        """Add calculated fields"""
        self.connections['connection_age_days'] = (
            datetime.now() - self.connections['Connected On']
        ).dt.days
        
        # Check H1B status
        self.connections['h1b_2025'] = self.connections['Company'].apply(self.has_h1b_filing)
        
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
    
    def _normalize_company_name_h1b(self, name):
        if not isinstance(name, str) or not name.strip():
            return ""
        n = name.lower()
        n = re.sub(r"\(.*?\)", " ", n)
        n = re.sub(r"[^a-z0-9 ]", " ", n)
        suffixes = ["inc", "llc", "ltd", "limited", "corp", "corporation", "co", "company", "plc", "lp", "llp", "gmbh", "pvt", "private", "global tech", "technologies", "technology", "labs", "the", "usa", "us"]
        tokens = [t for t in n.split() if t and t not in suffixes]
        return " ".join(tokens).strip()

    def _load_h1b_filings(self):
        self.h1b_companies = set()
        self.h1b_mapped_companies = set()
        h1b_norm = {}
        
        # 1. Load official filings
        filings_path = '2025 H1b - H1B Filings 2025.csv'
        if os.path.exists(filings_path):
            try:
                h1b_df = pd.read_csv(filings_path)
                h1b_names = h1b_df['Employer (Petitioner) Name'].dropna().unique()
                for hn in h1b_names:
                    norm = self._normalize_company_name_h1b(hn)
                    if norm:
                        if norm not in h1b_norm:
                            h1b_norm[norm] = []
                        h1b_norm[norm].append(hn)
            except Exception as e:
                print(f"⚠️ Error loading H1B filings in Location CRM: {e}")
                
        # 2. Load H1b startups list
        startups_path = 'H1b_Startups.csv'
        if os.path.exists(startups_path):
            try:
                startups_df = pd.read_csv(startups_path, skiprows=2)
                startup_names = startups_df['Company'].dropna().unique()
                for sn in startup_names:
                    norm = self._normalize_company_name_h1b(sn)
                    if norm:
                        if norm not in h1b_norm:
                            h1b_norm[norm] = []
                        h1b_norm[norm].append(sn)
            except Exception as e:
                print(f"⚠️ Error loading H1B startups in Location CRM: {e}")
                
        # 3. Match against connections
        try:
            conn_companies = self.connections['Company'].dropna().unique()
            for cc in conn_companies:
                nc = self._normalize_company_name_h1b(cc)
                if not nc:
                    continue
                # Exact normalized match
                if nc in h1b_norm:
                    self.h1b_mapped_companies.add(cc.lower().strip())
                    continue
                # Strict prefix/suffix match
                if len(nc) >= 4 and len(nc.split()) >= 2:
                    found = False
                    for nh in h1b_norm.keys():
                        if nh.startswith(nc) or nh.endswith(nc):
                            self.h1b_mapped_companies.add(cc.lower().strip())
                            found = True
                            break
                    if found:
                        continue
        except Exception as e:
            print(f"⚠️ Error mapping connections in Location CRM: {e}")

    def has_h1b_filing(self, company):
        if not company or pd.isna(company):
            return False
        return company.lower().strip() in self.h1b_mapped_companies

    def _is_small_medium_or_startup(self, company):
        if pd.isna(company) or company.strip() == '':
            return True
        
        comp_lower = str(company).lower()
        skip_companies = ['self-employed', 'freelance', 'consultant', 'independent', 'unemployed', 'seeking opportunities']
        if any(skip in comp_lower for skip in skip_companies):
            return True
            
        mncs = [
            'google', 'amazon', 'microsoft', 'meta', 'apple', 'netflix', 'salesforce',
            'oracle', 'ibm', 'accenture', 'deloitte', 'ey', 'pwc', 'kpmg', 'cognizant',
            'infosys', 'tcs', 'wipro', 'capgemini', 'fidelity', 'mckinsey', 'boston consulting group',
            'bcg', 'bain', 'goldman sachs', 'jpmorgan', 'chase', 'morgan stanley', 'citi',
            'bank of america', 'wells fargo', 'walmart', 'target', 'cvs', 'walgreens',
            'unitedhealth', 'optum', 'cigna', 'humana', 'blue cross', 'blue shield',
            'tesla', 'spacex', 'ford', 'general motors', 'gm', 'toyota', 'honda',
            'uber', 'lyft', 'airbnb', 'stripe', 'shopify', 'snowflake', 'databricks'
        ]
        return not any(m in comp_lower for m in mncs)

    def score_strategic_contact(self, row, weights=None, custom_keywords=None):
        """
        Score contacts for strategic outreach using identical rules to Base CRM.
        """
        if weights is None:
            weights = {'relevance': 30, 'seniority': 25, 'age': 25, 'h1b': 20}
            
        w_rel = weights.get('relevance', 30)
        w_sen = weights.get('seniority', 25)
        w_age = weights.get('age', 25)
        w_h1b = weights.get('h1b', 20)
        
        # 1. Relevance Factor
        position = str(row.get('Position', '')).lower()
        company = str(row.get('Company', '')).lower()
        if custom_keywords:
            matches = sum(1 for kw in custom_keywords if kw.lower() in position or kw.lower() in company)
            rel_factor = min(matches * 0.5, 1.0)
        else:
            rel_factor = 1.0 if row.get('is_data_domain', False) else 0.0
        
        # 2. Seniority Factor
        pos_lower = position
        is_founder = 'founder' in pos_lower or 'co-founder' in pos_lower or 'co founder' in pos_lower
        seniority = row.get('seniority_level', 'Mid-Level')
            
        if is_founder:
            if self._is_small_medium_or_startup(row.get('Company')):
                s_factor = 1.0
            else:
                s_factor = 0.0
        else:
            if seniority in ['VP/Director', 'HR/Recruiting', 'C-Level/Founder']:
                s_factor = 1.0
            elif seniority in ['Manager/Lead', 'Senior']:
                s_factor = 0.7
            elif seniority in ['Mid-Level', 'Unknown']:
                s_factor = 0.3
            else:
                s_factor = 0.1
                
        # 3. Connection Age Factor
        conn_date = row.get('Connected On')
        if pd.notna(conn_date):
            if isinstance(conn_date, str):
                try:
                    conn_date = pd.to_datetime(conn_date)
                    year = conn_date.year
                except:
                    year = datetime.now().year
            else:
                year = conn_date.year
        else:
            year = datetime.now().year
        age_factor = 1.0 if year >= 2020 else 0.6
        
        # 4. H1B Factor
        has_h1b = self.has_h1b_filing(row.get('Company'))
        h1b_factor = 0.75 if has_h1b else 0.25
        
        # Calculate component score values (scaled relative to weights)
        total_w = w_rel + w_sen + w_age + w_h1b
        score_val = 0.0
        if total_w > 0:
            rel_val = (rel_factor * w_rel)
            sen_val = (s_factor * w_sen)
            age_val = (age_factor * w_age)
            h1b_val = (h1b_factor * w_h1b)
            score_val = (rel_val + sen_val + age_val + h1b_val) * (100.0 / total_w)
            
        return score_val
    
    def find_contacts_by_location(self, state_code, 
                                 min_seniority='Manager/Lead',
                                 data_domain_only=True,
                                 min_connection_age_days=90,
                                 top_n=20,
                                 skip_n_top=0,
                                 weights=None,
                                 custom_keywords=None,
                                 target_companies=None,
                                 exclude_contacted=False,
                                 allowed_seniority_levels=None,
                                 h1b_status=None):
        """
        Find contacts in a specific state with advanced sorting, filtering, and pagination.
        """
        df = self.connections.copy()
        
        # Filter by location
        if state_code and str(state_code).strip().upper() not in ['', 'ALL']:
            sc = str(state_code).strip().upper()
            if hasattr(df, 'state'):
                df = df[df['state'] == sc]
            else:
                df = df[df['location'].fillna('').str.contains(sc, case=False, na=False)]
        
        # Filter by H1B Sponsorship
        if h1b_status == 'yes':
            df = df[df['Company'].apply(self.has_h1b_filing) == True]
        elif h1b_status == 'no':
            df = df[df['Company'].apply(self.has_h1b_filing) == False]
        
        # Filter by data domain
        if data_domain_only:
            df = df[df['is_data_domain'] == True]
        
        # Filter by seniority
        if allowed_seniority_levels:
            df = df[df['seniority_level'].isin(allowed_seniority_levels)]
        else:
            seniority_hierarchy = ['Junior/Intern', 'Mid-Level', 'Senior', 'Manager/Lead', 'VP/Director', 'C-Level/Founder', 'HR/Recruiting']
            if min_seniority in seniority_hierarchy:
                min_idx = seniority_hierarchy.index(min_seniority)
                allowed_levels = seniority_hierarchy[min_idx:]
                df = df[df['seniority_level'].isin(allowed_levels)]
        
        # Filter by connection age
        df = df[df['connection_age_days'] >= min_connection_age_days]
        
        # Filter by target companies
        if target_companies:
            comp_lower = [c.lower().strip() for c in target_companies if c.strip()]
            if comp_lower:
                df = df[df['Company'].str.lower().fillna('').apply(lambda x: any(target in x for target in comp_lower))]
                
        # Filter by exclude contacted
        if exclude_contacted:
            outgoing_urls = set()
            if 'Direction' in self.invitations.columns and 'inviteeProfileUrl' in self.invitations.columns:
                outgoing = self.invitations[self.invitations['Direction'] == 'OUTGOING']
                outgoing_urls = set(outgoing['inviteeProfileUrl'].dropna().str.lower().str.rstrip('/'))
            def clean_url(u):
                if pd.isna(u):
                    return ''
                return str(u).lower().strip().rstrip('/')
            df = df[~df['URL'].apply(clean_url).isin(outgoing_urls)]
        
        # Score
        df['strategic_score'] = df.apply(
            lambda r: self.score_strategic_contact(r, weights=weights, custom_keywords=custom_keywords),
            axis=1
        )
        
        # Sort and return subset
        sorted_df = df.sort_values('strategic_score', ascending=False)
        paginated_df = sorted_df.iloc[skip_n_top : skip_n_top + top_n]
        
        return paginated_df[[
            'First Name', 'Last Name', 'Position', 'Company', 
            'seniority_level', 'is_data_domain', 'location', 'h1b_2025',
            'Connected On', 'connection_age_days',
            'URL', 'Email Address', 'company_jobs_url',
            'strategic_score'
        ]]
    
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

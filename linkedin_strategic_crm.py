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
        self.connections['Connected On'] = pd.to_datetime(self.connections['Connected On'], format='mixed')
        self.invitations['Sent At'] = pd.to_datetime(self.invitations['Sent At'], format='mixed')
        
        # Load H1B filings database first
        self._load_h1b_filings()
        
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
        
        # Classify industry domain
        self.connections['industry_domain'] = self.connections.apply(
            lambda r: self._classify_industry(r['Position'], r['Company']), axis=1
        )
        
        # Check H1B status
        self.connections['h1b_2025'] = self.connections['Company'].apply(self.has_h1b_filing)
    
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
        import os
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
                print(f"⚠️ Error loading H1B filings in Strategic CRM: {e}")
                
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
                print(f"⚠️ Error loading H1B startups in Strategic CRM: {e}")
                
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
            print(f"⚠️ Error mapping connections in Strategic CRM: {e}")

    def has_h1b_filing(self, company):
        if not company or pd.isna(company):
            return False
        return company.lower().strip() in self.h1b_mapped_companies
    
    def _is_small_medium_or_startup(self, company):
        if pd.isna(company) or company.strip() == '':
            return True
        
        comp_lower = str(company).lower()
        
        # Generic keywords for non-companies
        skip_companies = ['self-employed', 'freelance', 'consultant', 'independent', 'unemployed', 'seeking opportunities']
        if any(skip in comp_lower for skip in skip_companies):
            return True
            
        # Known huge MNCs in this network or globally
        known_mncs = {
            'abbott', 'google', 'amazon', 'deloitte', 'meta', 'apple', 'microsoft', 'netflix', 
            'salesforce', 'jpmorgan chase', 'jpmorganchase', 'tata consultancy services', 'cognizant', 
            'infosys', 'wipro', 'accenture', 'capgemini', 'oracle', 'cisco', 'ibm', 'intel', 'nvidia',
            'walmart', 'target', 'starbucks', 'mcdonald\'s', 'nike', 'ford', 'general motors', 'boeing',
            'tesla', 'spacex', 'uber', 'lyft', 'airbnb', 'stripe', 'zoom', 'slack', 'shopify', 'hubspot',
            'salesforce', 'adobe', 'sap', 'workday', 'servicenow', 'snowflake', 'databricks', 'scale ai'
        }
        if any(mnc in comp_lower for mnc in known_mncs):
            return False
            
        # Count connections at this company in the user's network
        company_network_size = self.connections['Company'].str.lower().fillna('').eq(comp_lower).sum()
        if company_network_size >= 8:
            return False  # Likely a larger company / MNC in this network context
            
        # Check for startup hints
        startup_hints = ['stealth', 'startup', 'seed', 'pre-seed', 'labs', 'yc', 'y combinator', 'ventures', 'studio', 'tech', 'technologies', 'io', '.ai', ' ai ']
        if any(hint in comp_lower for hint in startup_hints):
            return True
            
        # If network size is very small, classify as small-medium/startup
        if company_network_size <= 4:
            return True
            
        return False

    def _classify_industry(self, position, company):
        pos = str(position).lower() if pd.notna(position) else ''
        comp = str(company).lower() if pd.notna(company) else ''
        combined = pos + ' ' + comp
        
        # 1. AI/ML first
        ai_kws = ['ai', 'artificial intelligence', 'ml', 'machine learning', 'deep learning', 'computer vision', 
                  'nlp', 'neural', 'robot', 'robotics', 'generative', 'genai', 'llm', 'openai', 'anthropic', 'scale ai', 'tesslate', 'alai']
        if any(kw in pos for kw in ai_kws) or any(kw in comp for kw in ['openai', 'anthropic', 'scale ai', 'alai']):
            return 'AI'
            
        # 2. Healthcare/Bio
        health_kws = ['pharma', 'health', 'clinic', 'biotech', 'medical', 'care', 'medicine', 'therapeutics', 'hospital', 
                      'clinical', 'biology', 'chemistry', 'dental', 'patient', 'abbott', 'vertex', 'alexion']
        if any(kw in combined for kw in health_kws):
            return 'Healthcare'
            
        # 3. Retail/E-commerce
        retail_kws = ['retail', 'shop', 'store', 'commerce', 'e-commerce', 'ecommerce', 'market', 'fashion', 
                      'consumer', 'wayfair', 'chewy', 'amazon', 'flipkart', 'walmart', 'target', 'brand', 'optoro']
        if any(kw in combined for kw in retail_kws):
            return 'Retail'
            
        # 4. Finance/Insurance
        fin_kws = ['finance', 'financial', 'bank', 'banking', 'investment', 'venture', 'capital', 'wealth', 
                   'insurance', 'assurance', 'goldman', 'jpmorgan', 'chase', 'morgan stanley', 'citigroup', 
                   'credit', 'plymouth rock', 'trading', 'portfolio']
        if any(kw in combined for kw in fin_kws):
            return 'Finance'
            
        # 5. Consulting/Services
        cons_kws = ['consulting', 'consultant', 'advisory', 'service', 'services', 'solution', 'solutions', 'systems', 
                    'bcg', 'mckinsey', 'bain', 'pwc', 'ey', 'deloitte', 'kpmg', 'accenture', 'clearing house']
        if any(kw in combined for kw in cons_kws):
            return 'Consulting'
            
        # 6. Education/Research
        edu_kws = ['university', 'college', 'school', 'research', 'education', 'academy', 'harvard', 'mit', 
                   'northeastern', 'professor', 'student', 'fellow', 'academic', 'institute of technology', 'broad institute']
        if any(kw in combined for kw in edu_kws):
            return 'Education/Research'
            
        # 7. Manufacturing/Industrial
        man_kws = ['manufacturing', 'factory', 'industrial', 'hardware', 'automotive', 'aerospace', 'tesla', 'boeing', 
                   'energy', 'oil', 'gas', 'chemical', 'engineering scientific']
        if any(kw in combined for kw in man_kws):
            return 'Manufacturing'
            
        # 8. Software/Tech
        tech_kws = ['software', 'tech', 'technology', 'saas', 'cloud', 'digital', 'internet', 'google', 'microsoft', 
                    'apple', 'meta', 'hubspot', 'rapid7', 'constant contact', 'zipcar', 'retargetspark']
        if any(kw in combined for kw in tech_kws):
            return 'Software'
            
        return 'Other'

    def score_strategic_contact(self, row, weights=None, custom_keywords=None):
        """
        Strategic scoring for job search:
        - Seniority: Excludes founders at MNCs. VP/Director & HR/Recruiter at same weight (1.0). Manager & Senior at second highest (0.7).
        - Relationship Age: >= 2020 connection (1.0), < 2020 connection (0.6).
        - Relevance: In your field / match with custom keywords.
        
        Three-factor scoring, dynamic weights, auto-normalized to a 100-pt scale.
        Default weights: {'seniority': 50, 'age': 30, 'relevance': 20}
        """
        if weights is None:
            weights = {'seniority': 50, 'age': 30, 'relevance': 20}
            
        w_sen = weights.get('seniority', 50)
        w_age = weights.get('age', 30)
        w_rel = weights.get('relevance', 20)
        
        # 1. Seniority factor (0.0 to 1.0)
        seniority = row['seniority_level']
        position_lower = str(row.get('Position', '')).lower()
        is_founder = 'founder' in position_lower or 'co-founder' in position_lower or 'co founder' in position_lower
        
        if is_founder:
            if self._is_small_medium_or_startup(row['Company']):
                s_factor = 1.0  # Founder at startup/SME = highest weight
            else:
                s_factor = 0.0  # Excluded founder at MNC
        else:
            if seniority in ['VP/Director', 'HR/Recruiting', 'C-Level/Founder']:
                s_factor = 1.0
            elif seniority in ['Manager/Lead', 'Senior']:
                s_factor = 0.7
            elif seniority in ['Mid-Level', 'Unknown']:
                s_factor = 0.3
            else:  # Junior/Intern
                s_factor = 0.1
                
        score_sen = s_factor * w_sen
        
        # 2. Relationship Age factor (0.0 to 1.0)
        conn_date = row['Connected On']
        if pd.notna(conn_date):
            year = conn_date.year
        else:
            year = datetime.now().year
            
        if year >= 2020:
            age_factor = 1.0
        else:
            age_factor = 0.6
            
        score_age = age_factor * w_age
        
        # 3. Relevance factor (0.0 to 1.0)
        if custom_keywords:
            position = str(row.get('Position', '')).lower()
            company = str(row.get('Company', '')).lower()
            matches = sum(1 for kw in custom_keywords if kw.lower() in position or kw.lower() in company)
            rel_factor = min(matches * 0.5, 1.0)
        else:
            rel_factor = 1.0 if row['is_data_domain'] else 0.0
            
        score_rel = rel_factor * w_rel
        
        total_weight = w_sen + w_age + w_rel
        if total_weight > 0:
            return (score_sen + score_age + score_rel) * (100.0 / total_weight)
        return 0.0
    
    def find_decision_makers(self, 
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
                            target_industry=None,
                            h1b_status=None):
        """
        Find senior decision-makers with advanced filtering, dynamic weighting, industry filtering, H1B filtering, and pagination.
        
        Args:
            min_seniority: Minimum seniority level
            data_domain_only: Filter for data domain professionals
            min_connection_age_days: Minimum days since connection
            top_n: Number of results to return per page
            skip_n_top: Number of top results to skip (offset for pagination)
            weights: Dict overrides for scoring categories
            custom_keywords: List of search keywords for relevance matching
            target_companies: List of target company names (case-insensitive substring match)
            exclude_contacted: Exclude profiles with outgoing invitations in invitations file
            allowed_seniority_levels: List of exact seniority levels allowed (overrides min_seniority)
            target_industry: Filter by inferred industry domain (e.g. AI, Healthcare, Retail)
            h1b_status: 'yes' for H1B sponsors, 'no' for non-sponsors, None for all
        """
        df = self.connections.copy()
        
        # Filter: Data domain
        if data_domain_only:
            df = df[df['is_data_domain'] == True]
        
        # Filter: Industry
        if target_industry:
            df = df[df['industry_domain'] == target_industry]
            
        # Filter: H1B Sponsorship
        if h1b_status == 'yes':
            df = df[df['Company'].apply(self.has_h1b_filing) == True]
        elif h1b_status == 'no':
            df = df[df['Company'].apply(self.has_h1b_filing) == False]
        
        # Filter: Seniority
        if allowed_seniority_levels:
            df = df[df['seniority_level'].isin(allowed_seniority_levels)]
        else:
            seniority_hierarchy = ['Junior/Intern', 'Mid-Level', 'Senior', 'Manager/Lead', 'VP/Director', 'C-Level/Founder', 'HR/Recruiting']
            if min_seniority in seniority_hierarchy:
                min_idx = seniority_hierarchy.index(min_seniority)
                allowed_levels = seniority_hierarchy[min_idx:]
                df = df[df['seniority_level'].isin(allowed_levels)]
        
        # Filter: Connection age
        df = df[df['connection_age_days'] >= min_connection_age_days]
        
        # Filter: Target companies
        if target_companies:
            comp_lower = [c.lower().strip() for c in target_companies if c.strip()]
            if comp_lower:
                df = df[df['Company'].str.lower().fillna('').apply(lambda x: any(target in x for target in comp_lower))]
                
        # Filter: Exclude contacted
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
        
        # Score each contact
        df['strategic_score'] = df.apply(
            lambda r: self.score_strategic_contact(r, weights=weights, custom_keywords=custom_keywords),
            axis=1
        )
        
        # Sort and return subset
        sorted_df = df.sort_values('strategic_score', ascending=False)
        paginated_df = sorted_df.iloc[skip_n_top : skip_n_top + top_n]
        
        return paginated_df[[
            'First Name', 'Last Name', 'Position', 'Company', 
            'seniority_level', 'is_data_domain', 'industry_domain', 'h1b_2025',
            'Connected On', 'connection_age_days',
            'URL', 'Email Address', 'company_jobs_url',
            'strategic_score'
        ]]
    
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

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
        self.connections['Connected On'] = pd.to_datetime(self.connections['Connected On'], format='mixed')
        self.invitations['Sent At'] = pd.to_datetime(self.invitations['Sent At'], format='mixed')
        
        # Load H1B filings database
        self._load_h1b_filings()
        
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
                print(f"⚠️ Error loading H1B filings in Base CRM: {e}")
                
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
                print(f"⚠️ Error loading H1B startups in Base CRM: {e}")
                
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
            print(f"⚠️ Error mapping connections in Base CRM: {e}")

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

    def score_contact_strategic(self, row, goal_keywords, weights):
        w_rel = weights.get('relevance', 30)
        w_sen = weights.get('seniority', 25)
        w_age = weights.get('age', 25)
        w_h1b = weights.get('h1b', 20)
        
        # 1. Relevance Factor
        position = str(row.get('Position', '')).lower()
        company = str(row.get('Company', '')).lower()
        matches = sum(1 for kw in goal_keywords if kw in position or kw in company)
        rel_factor = min(matches * 0.5, 1.0)
        
        # 2. Seniority Factor
        pos_lower = position
        is_founder = 'founder' in pos_lower or 'co-founder' in pos_lower or 'co founder' in pos_lower
        
        if any(title in pos_lower for title in ['ceo', 'founder', 'president', 'chief', 'partner']):
            seniority = 'C-Level/Founder'
        elif any(title in pos_lower for title in ['vp', 'vice president', 'head of', 'director']):
            seniority = 'VP/Director'
        elif 'manager' in pos_lower or 'lead' in pos_lower or 'principal' in pos_lower:
            seniority = 'Manager/Lead'
        elif any(title in pos_lower for title in ['senior', 'sr.', 'staff']):
            seniority = 'Senior'
        elif any(title in pos_lower for title in ['recruiter', 'recruiting', 'talent', 'hr', 'human resources']):
            seniority = 'HR/Recruiting'
        elif any(title in pos_lower for title in ['intern', 'student', 'fellow']):
            seniority = 'Junior/Intern'
        else:
            seniority = 'Mid-Level'
            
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
        rel_val = 0.0
        sen_val = 0.0
        age_val = 0.0
        h1b_val = 0.0
        if total_w > 0:
            rel_val = (rel_factor * w_rel) * (100.0 / total_w)
            sen_val = (s_factor * w_sen) * (100.0 / total_w)
            age_val = (age_factor * w_age) * (100.0 / total_w)
            h1b_val = (h1b_factor * w_h1b) * (100.0 / total_w)
            score_val = rel_val + sen_val + age_val + h1b_val
            
        return pd.Series({
            'total_score': score_val,
            'relevance_score': rel_val,
            'seniority_score': sen_val,
            'age_score': age_val,
            'h1b_score': h1b_val
        })

    def find_top_contacts(self, goal, top_n=10, skip_n_top=0, weights=None, 
                          exclude_contacted=False, allowed_seniority_levels=None,
                          filter_company=None, filter_location=None):
        """
        Find top contacts with updated strategic scoring and H1B integration.
        """
        # Parse goal into keywords
        goal_keywords = [word.lower() for word in re.findall(r'\w+', goal)]
        
        df = self.connections.copy()
        
        # Filter by company if specified
        if filter_company:
            if isinstance(filter_company, str):
                comp_list = [c.lower().strip() for c in filter_company.split(',') if c.strip()]
            else:
                comp_list = [c.lower().strip() for c in filter_company if c.strip()]
            if comp_list:
                df = df[df['Company'].str.lower().fillna('').apply(lambda x: any(target in x for target in comp_list))]
        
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
            
        # Filter: Seniority
        if allowed_seniority_levels:
            def get_sen_tier(pos):
                pos = str(pos).lower()
                if any(title in pos for title in ['ceo', 'founder', 'president', 'chief', 'partner']):
                    return 'C-Level/Founder'
                elif any(title in pos for title in ['vp', 'vice president', 'head of', 'director']):
                    return 'VP/Director'
                elif any(title in pos for title in ['manager', 'lead', 'principal']):
                    return 'Manager/Lead'
                elif any(title in pos for title in ['recruiter', 'recruiting', 'talent', 'hr', 'human resources']):
                    return 'HR/Recruiting'
                elif any(title in pos for title in ['senior', 'sr.', 'sr ', 'staff']):
                    return 'Senior'
                elif any(title in pos for title in ['intern', 'student', 'fellow']):
                    return 'Junior/Intern'
                else:
                    return 'Mid-Level'
            df['temp_seniority_level'] = df['Position'].apply(get_sen_tier)
            df = df[df['temp_seniority_level'].isin(allowed_seniority_levels)]
            
        # Set default weights
        if weights is None:
            weights = {'relevance': 30, 'seniority': 25, 'age': 25, 'h1b': 20}
            
        # Apply score components
        scores_df = df.apply(lambda r: self.score_contact_strategic(r, goal_keywords, weights), axis=1)
        
        # Combine columns
        for col in ['total_score', 'relevance_score', 'seniority_score', 'age_score', 'h1b_score']:
            df[col] = scores_df[col]
            
        # Track H1B Boolean for display
        df['h1b_2025'] = df['Company'].apply(self.has_h1b_filing)
        
        # Sort and slice
        sorted_df = df.sort_values('total_score', ascending=False)
        paginated_df = sorted_df.iloc[skip_n_top : skip_n_top + top_n]
        
        return paginated_df[[
            'First Name', 'Last Name', 'Position', 'Company', 
            'Connected On', 'URL', 'Email Address', 'h1b_2025',
            'relevance_score', 'seniority_score', 'age_score', 'h1b_score', 'total_score'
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

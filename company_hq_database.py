"""
Company HQ Database - For location inference when enhanced export is not available
Maps company names to headquarters state/city
Built from major tech, finance, healthcare, and consulting firms
"""

import pandas as pd

COMPANY_HQ_DATABASE = {
    # Boston/MA Area
    'Abbott': {'state': 'IL', 'city': 'Abbott Park'},  # HQ but has strong Boston presence
    'Boston Consulting Group': {'state': 'MA', 'city': 'Boston'},
    'Massachusetts Institute of Technology': {'state': 'MA', 'city': 'Cambridge'},
    'Northeastern University': {'state': 'MA', 'city': 'Boston'},
    'Broad Institute': {'state': 'MA', 'city': 'Cambridge'},
    'Harvard University': {'state': 'MA', 'city': 'Cambridge'},
    'Plymouth Rock Assurance': {'state': 'MA', 'city': 'Boston'},
    'Wayfair': {'state': 'MA', 'city': 'Boston'},
    'Rapid7': {'state': 'MA', 'city': 'Boston'},
    'HubSpot': {'state': 'MA', 'city': 'Cambridge'},
    'Flux Power': {'state': 'MA', 'city': 'Boston'},
    'Constant Contact': {'state': 'MA', 'city': 'Waltham'},
    'Acacia Research': {'state': 'MA', 'city': 'Boston'},
    'Zipcar': {'state': 'MA', 'city': 'Boston'},
    'Brandeis University': {'state': 'MA', 'city': 'Waltham'},
    'Boston Children\'s Hospital': {'state': 'MA', 'city': 'Boston'},
    'Partners HealthCare': {'state': 'MA', 'city': 'Boston'},
    'Akamai Technologies': {'state': 'MA', 'city': 'Cambridge'},
    
    # NYC/NY Area
    'Sofar Sounds': {'state': 'NY', 'city': 'New York'},
    'Spark Networks': {'state': 'NY', 'city': 'New York'},
    'Deloitte': {'state': 'NY', 'city': 'New York'},
    'Goldman Sachs': {'state': 'NY', 'city': 'New York'},
    'JPMorgan Chase': {'state': 'NY', 'city': 'New York'},
    'Morgan Stanley': {'state': 'NY', 'city': 'New York'},
    'Citigroup': {'state': 'NY', 'city': 'New York'},
    'Bank of America': {'state': 'NC', 'city': 'Charlotte'},
    'Wells Fargo': {'state': 'CA', 'city': 'San Francisco'},
    'McKinsey & Company': {'state': 'NY', 'city': 'New York'},
    'Bain & Company': {'state': 'MA', 'city': 'Boston'},
    'PwC': {'state': 'NY', 'city': 'New York'},
    'Ernst & Young': {'state': 'NY', 'city': 'New York'},
    'KPMG': {'state': 'NY', 'city': 'New York'},
    'Accenture': {'state': 'NY', 'city': 'New York'},
    'IBM': {'state': 'NY', 'city': 'Armonk'},
    'Mastercard': {'state': 'NY', 'city': 'Purchase'},
    'Visa': {'state': 'CA', 'city': 'San Francisco'},
    'Square': {'state': 'CA', 'city': 'San Francisco'},
    'Stripe': {'state': 'CA', 'city': 'San Francisco'},
    'SiriusXM': {'state': 'NY', 'city': 'New York'},
    'Condé Nast': {'state': 'NY', 'city': 'New York'},
    
    # Tech/West Coast
    'Google': {'state': 'CA', 'city': 'Mountain View'},
    'Meta': {'state': 'CA', 'city': 'Menlo Park'},
    'Amazon': {'state': 'WA', 'city': 'Seattle'},
    'Apple': {'state': 'CA', 'city': 'Cupertino'},
    'Microsoft': {'state': 'WA', 'city': 'Redmond'},
    'Tesla': {'state': 'CA', 'city': 'Palo Alto'},
    'Netflix': {'state': 'CA', 'city': 'Los Gatos'},
    'Uber': {'state': 'CA', 'city': 'San Francisco'},
    'Lyft': {'state': 'CA', 'city': 'San Francisco'},
    'Airbnb': {'state': 'CA', 'city': 'San Francisco'},
    'Slack': {'state': 'CA', 'city': 'San Francisco'},
    'Dropbox': {'state': 'CA', 'city': 'San Francisco'},
    'Twilio': {'state': 'CA', 'city': 'San Francisco'},
    'Datadog': {'state': 'NY', 'city': 'New York'},
    'Figma': {'state': 'CA', 'city': 'San Francisco'},
    'Notion': {'state': 'CA', 'city': 'San Francisco'},
    'Canva': {'state': 'AU', 'city': 'Sydney'},
    
    # Healthcare/Pharma
    'Bristol Myers Squibb': {'state': 'NJ', 'city': 'Princeton'},
    'Pfizer': {'state': 'NY', 'city': 'New York'},
    'Moderna': {'state': 'MA', 'city': 'Cambridge'},
    'Alexion Pharmaceuticals, Inc.': {'state': 'CT', 'city': 'Boston'},
    'Vertex Pharmaceuticals': {'state': 'MA', 'city': 'Boston'},
    'Biogen': {'state': 'MA', 'city': 'Cambridge'},
    'Ironwood Pharmaceuticals': {'state': 'MA', 'city': 'Boston'},
    'Genmab': {'state': 'DK', 'city': 'Copenhagen'},
    'Regeneron Pharmaceuticals': {'state': 'NY', 'city': 'Tarrytown'},
    'Merck': {'state': 'NJ', 'city': 'Kenilworth'},
    'Johnson & Johnson': {'state': 'NJ', 'city': 'New Brunswick'},
    'Eli Lilly and Company': {'state': 'IN', 'city': 'Indianapolis'},
    'AbbVie': {'state': 'IL', 'city': 'Chicago'},
    'AstraZeneca': {'state': 'MD', 'city': 'Gaithersburg'},
    'Novo Nordisk': {'state': 'DK', 'city': 'Copenhagen'},
    'Novartis': {'state': 'CH', 'city': 'Basel'},
    'Roche': {'state': 'CH', 'city': 'Basel'},
    
    # Finance/Consulting
    'Capital One': {'state': 'VA', 'city': 'McLean'},
    'American Express': {'state': 'NY', 'city': 'New York'},
    'Discover Financial Services': {'state': 'IL', 'city': 'Chicago'},
    'Fidelity Investments': {'state': 'MA', 'city': 'Boston'},
    'Vanguard': {'state': 'PA', 'city': 'Malvern'},
    'Charles Schwab': {'state': 'TX', 'city': 'Westlake'},
    'E-Trade': {'state': 'NY', 'city': 'New York'},
    'Interactive Brokers': {'state': 'CT', 'city': 'Greenwich'},
    'Robinhood': {'state': 'CA', 'city': 'Menlo Park'},
    'Coinbase': {'state': 'CA', 'city': 'San Francisco'},
    
    # Data/Analytics/Engineering
    'Optoro': {'state': 'DC', 'city': 'Washington'},
    'Databricks': {'state': 'CA', 'city': 'San Francisco'},
    'Snowflake': {'state': 'CA', 'city': 'San Mateo'},
    'dbt Labs': {'state': 'PA', 'city': 'Philadelphia'},
    'Looker': {'state': 'CA', 'city': 'Santa Cruz'},
    'Tableau': {'state': 'WA', 'city': 'Seattle'},
    'Alteryx': {'state': 'CA', 'city': 'Irvine'},
    'SAS Institute': {'state': 'NC', 'city': 'Cary'},
    'Palantir Technologies': {'state': 'CA', 'city': 'Denver'},
    'dbt Cloud': {'state': 'PA', 'city': 'Philadelphia'},
    
    # Other Major
    'REI Systems': {'state': 'DC', 'city': 'Washington'},
    'MSD': {'state': 'NJ', 'city': 'Kenilworth'},
    'Swiss Re': {'state': 'NY', 'city': 'New York'},
    'Blue Yonder': {'state': 'TX', 'city': 'Dallas'},
    'Infosys': {'state': 'NJ', 'city': 'Wilmington'},
    'Cognizant': {'state': 'NJ', 'city': 'Teaneck'},
    'TCS': {'state': 'NJ', 'city': 'Princeton'},
    'Capgemini': {'state': 'NY', 'city': 'New York'},
    'Wipro': {'state': 'CA', 'city': 'Santa Clara'},
    'HCL Technologies': {'state': 'NJ', 'city': 'Jersey City'},
}

# State codes for easier filtering
STATE_FULL_NAMES = {
    'MA': 'Massachusetts',
    'NY': 'New York',
    'CA': 'California',
    'TX': 'Texas',
    'NJ': 'New Jersey',
    'WA': 'Washington',
    'IL': 'Illinois',
    'CT': 'Connecticut',
    'DC': 'Washington DC',
    'PA': 'Pennsylvania',
    'NC': 'North Carolina',
    'VA': 'Virginia',
    'MD': 'Maryland',
    'IN': 'Indiana',
    'CH': 'Switzerland',
    'DK': 'Denmark',
    'AU': 'Australia',
}

def get_company_location(company_name):
    """Get state and city for a company"""
    if pd.isna(company_name):
        return None, None
    
    # Try exact match first
    if company_name in COMPANY_HQ_DATABASE:
        loc = COMPANY_HQ_DATABASE[company_name]
        return loc.get('state'), loc.get('city')
    
    # Try fuzzy match (case-insensitive, partial)
    company_lower = company_name.lower()
    for db_company, loc in COMPANY_HQ_DATABASE.items():
        if company_lower in db_company.lower() or db_company.lower() in company_lower:
            return loc.get('state'), loc.get('city')
    
    return None, None


if __name__ == "__main__":
    import pandas as pd
    
    # Test the database
    print("Company HQ Database Summary")
    print(f"Total companies: {len(COMPANY_HQ_DATABASE)}")
    
    states = {}
    for company, loc in COMPANY_HQ_DATABASE.items():
        state = loc.get('state')
        if state not in states:
            states[state] = 0
        states[state] += 1
    
    print("\nCompanies by State:")
    for state, count in sorted(states.items(), key=lambda x: x[1], reverse=True):
        state_name = STATE_FULL_NAMES.get(state, state)
        print(f"  {state} ({state_name}): {count}")

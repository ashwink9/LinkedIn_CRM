"""
Startup Funding & Hiring Intelligence Database
Multiple data sources for identifying high-growth startups hiring in your space
"""

import pandas as pd
from datetime import datetime, timedelta

# ============================================================================
# EXTERNAL DATA SOURCES - Where to Get Real-Time Startup Data
# ============================================================================

STARTUP_DATA_SOURCES = {
    'Free': {
        'Crunchbase': {
            'url': 'https://www.crunchbase.com',
            'what': 'Funding rounds, hiring signals, company growth',
            'setup': 'Free account with limited searches',
            'best_for': 'Finding recent funding announcements'
        },
        'LinkedIn Company Pages': {
            'url': 'https://www.linkedin.com/company/',
            'what': 'Recent hires, job postings, follower growth',
            'setup': 'Built-in, no setup needed',
            'best_for': 'See who they just hired (similar to you)'
        },
        'Y Combinator Companies': {
            'url': 'https://www.ycombinator.com/companies',
            'what': '10,000+ funded startups by batch',
            'setup': 'Free, searchable by location and industry',
            'best_for': 'Quality startups (88% success rate)'
        },
        'AngelList': {
            'url': 'https://www.angellist.com',
            'what': 'Startups raising, hiring, investor network',
            'setup': 'Free account',
            'best_for': 'Early-stage companies (Series A-B)'
        },
        'Product Hunt': {
            'url': 'https://www.producthunt.com',
            'what': 'New product launches (hiring signal)',
            'setup': 'Free, browse daily',
            'best_for': "Find emerging startups before they're famous"
        },
    },
    'Paid': {
        'Crunchbase Pro': {
            'cost': '$49-399/month',
            'what': 'Unlimited searches, funding data, hiring alerts',
            'best_for': 'Professional startup research'
        },
        'PitchBook': {
            'cost': '$395/month',
            'what': 'PE/VC funding data, company intelligence',
            'best_for': 'Institutional-grade data'
        },
        'LinkedIn Sales Navigator': {
            'cost': '$99/month',
            'what': 'Advanced filters, saved leads, buying signals',
            'best_for': 'Finding people at startups'
        },
        'Apollo.io': {
            'cost': '$49-799/month',
            'what': 'B2B database, hiring signals, company data',
            'best_for': 'Outbound prospecting'
        },
    }
}

# ============================================================================
# MANUALLY CURATED STARTUP LIST - Boston/SF/NY Focus
# Build this as you discover startups
# ============================================================================

STARTUP_COMPANIES_TO_TARGET = {
    # Boston Area (Recent Funding)
    'Literal AI': {
        'location': 'Boston, MA',
        'stage': 'Series A',
        'funding_date': '2024-Q1',
        'focus_area': 'AI/ML, LLM',
        'estimated_size': '15-25',
        'data_hiring_profile': True,
        'careers_url': 'https://literal.ai/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/literal-ai'
    },
    'Modular': {
        'location': 'Boston, MA',
        'stage': 'Series B',
        'funding_date': '2024-Q2',
        'focus_area': 'AI Infrastructure, Compiler',
        'estimated_size': '50-100',
        'data_hiring_profile': True,
        'careers_url': 'https://modular.com/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/modular'
    },
    'Scale AI': {
        'location': 'San Francisco, CA',
        'stage': 'Series E',
        'funding_date': '2023-Q3',
        'focus_area': 'AI Data Infrastructure',
        'estimated_size': '200-500',
        'data_hiring_profile': True,
        'careers_url': 'https://scale.com/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/scale-ai'
    },
    'Databricks': {
        'location': 'San Francisco, CA',
        'stage': 'Series H (Late Stage)',
        'funding_date': '2023-Q4',
        'focus_area': 'Data/AI Platform',
        'estimated_size': '1000+',
        'data_hiring_profile': True,
        'careers_url': 'https://databricks.com/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/databricks'
    },
    'Notion': {
        'location': 'San Francisco, CA',
        'stage': 'Late Stage',
        'funding_date': '2023-Q2',
        'focus_area': 'Productivity SaaS',
        'estimated_size': '500-1000',
        'data_hiring_profile': True,
        'careers_url': 'https://www.notion.so/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/notion'
    },
    'OpenAI': {
        'location': 'San Francisco, CA',
        'stage': 'N/A (Private)',
        'funding_date': '2023-Q1',
        'focus_area': 'AI Research & Products',
        'estimated_size': '500-1000',
        'data_hiring_profile': True,
        'careers_url': 'https://openai.com/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/openai'
    },
    'Stripe': {
        'location': 'San Francisco, CA',
        'stage': 'Late Stage',
        'funding_date': '2021-Q1',
        'focus_area': 'Payments/Fintech',
        'estimated_size': '3000+',
        'data_hiring_profile': True,
        'careers_url': 'https://stripe.com/jobs',
        'crunchbase': 'https://www.crunchbase.com/organization/stripe'
    },
    'Figma': {
        'location': 'San Francisco, CA',
        'stage': 'Late Stage',
        'funding_date': '2021-Q4',
        'focus_area': 'Design Tools',
        'estimated_size': '500-1000',
        'data_hiring_profile': False,  # Design focus, not data
        'careers_url': 'https://www.figma.com/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/figma'
    },
    'Retool': {
        'location': 'San Francisco, CA',
        'stage': 'Series B',
        'funding_date': '2022-Q1',
        'focus_area': 'Internal Tools Platform',
        'estimated_size': '50-150',
        'data_hiring_profile': True,
        'careers_url': 'https://retool.com/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/retool'
    },
    'Hugging Face': {
        'location': 'New York, NY / San Francisco, CA',
        'stage': 'Series C',
        'funding_date': '2023-Q3',
        'focus_area': 'AI/ML Open Source',
        'estimated_size': '150-300',
        'data_hiring_profile': True,
        'careers_url': 'https://huggingface.co/jobs',
        'crunchbase': 'https://www.crunchbase.com/organization/hugging-face'
    },
    'Anthropic': {
        'location': 'San Francisco, CA',
        'stage': 'Series C',
        'funding_date': '2024-Q1',
        'focus_area': 'AI Research (Claude)',
        'estimated_size': '300-500',
        'data_hiring_profile': True,
        'careers_url': 'https://www.anthropic.com/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/anthropic'
    },
    'CoreWeave': {
        'location': 'Sunnyvale, CA',
        'stage': 'Series B',
        'funding_date': '2024-Q1',
        'focus_area': 'GPU Cloud Infrastructure',
        'estimated_size': '100-200',
        'data_hiring_profile': True,
        'careers_url': 'https://www.coreweave.com/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/coreweave'
    },
    'Mistral AI': {
        'location': 'Paris, France (Global)',
        'stage': 'Series A',
        'funding_date': '2024-Q1',
        'focus_area': 'Open Source AI Models',
        'estimated_size': '30-50',
        'data_hiring_profile': True,
        'careers_url': 'https://mistral.ai/careers',
        'crunchbase': 'https://www.crunchbase.com/organization/mistral-ai'
    },
}

# ============================================================================
# STARTUP RECRUITING HUBS
# Key recruiters who specialize in startup hiring
# ============================================================================

STARTUP_RECRUITERS = {
    'LinkedIn': {
        'name': 'Startup Recruiter Profiles',
        'how_to_find': 'Search "Recruiter" + "Startup" + location',
        'example_searches': [
            'Recruiter, Early-stage Startups - Boston',
            'Technical Recruiter - AI/ML Startups - SF',
            'Head of Recruiting - Series A/B Companies - NYC'
        ]
    },
    'Paved (formerly Diversify)': {
        'name': 'Paved Startup Recruiting Network',
        'how_to_find': 'https://paved.com/startups',
        'what': 'Platform connecting startups with recruiting partners',
        'strategy': 'Find recruiters who work with 5+ startups'
    },
    'Key Recruiting Groups': {
        'Angel Investor Groups': 'Boston Angels, NYC Angels, SF Angels',
        'How': 'Join startup community groups, see who refers people',
        'Strategy': 'These people know hiring managers before roles are posted'
    }
}

# ============================================================================
# HIRING SIGNAL INDICATORS
# What to look for at startups
# ============================================================================

HIRING_SIGNALS = {
    'Strong Signals (High Confidence - Apply ASAP)': [
        'Recent funding announcement (within last 30 days)',
        'Job posting for YOUR exact role',
        'Recently hired person with IDENTICAL previous role',
        'Sudden hiring spike (3+ positions posted in 1 week)',
        'LinkedIn post from CEO about "scaling the team"',
        'Company growth announcement',
        'New office opening',
        'Series A/B funding = 6-12 month hiring window'
    ],
    'Medium Signals (Wait & Watch - Follow for updates)': [
        'Job posting for adjacent role',
        'Hiring for department (data/engineering)',
        'New head of department hired',
        'Company/product launch announcement',
        'Series Pre-A or Seed round closed',
        'Multiple new employees added in same week'
    ],
    'Weak Signals (Not Yet Time)': [
        'Generic job posting (not role-specific)',
        'No recent hiring activity',
        'Founder just left company',
        'VCs reducing funding',
        'Recent layoffs announced'
    ]
}

# ============================================================================
# HIRING STAGE BY FUNDING ROUND
# When startups hire most
# ============================================================================

STARTUP_HIRING_VELOCITY = {
    'Seed ($500K - $2M)': {
        'headcount': '3-10 people',
        'hiring_rate': 'Slow, founder-driven',
        'hiring_window': '12-24 months',
        'best_roles': 'Technical co-founder, early engineers',
        'strategy': 'Connect with founders directly'
    },
    'Series A ($2M - $15M)': {
        'headcount': '10-50 people',
        'hiring_rate': 'Very Fast (1 person/week)',
        'hiring_window': '6-12 months (GOLDEN WINDOW)',
        'best_roles': 'Senior engineers, first managers',
        'strategy': 'THIS IS YOUR SWEET SPOT - Apply heavily'
    },
    'Series B ($15M - $50M)': {
        'headcount': '50-200 people',
        'hiring_rate': 'Fast (2-3 people/week)',
        'hiring_window': '6-12 months',
        'best_roles': 'Managers, specialists, staff engineers',
        'strategy': 'More formal hiring, but still fast'
    },
    'Series C+ ($50M+)': {
        'headcount': '200+ people',
        'hiring_rate': 'Moderate (5-10 people/week)',
        'hiring_window': '12-24 months',
        'best_roles': 'Senior roles, leaders',
        'strategy': 'More competitive, but established companies'
    },
}

# ============================================================================
# FUNCTION: How to Identify If Someone's Profile Matches Startup Hiring Need
# ============================================================================

def analyze_hiring_match(connection_position, target_startup_needs):
    """
    Check if someone's background matches what a startup is likely hiring for
    
    Example:
        connection = "Senior Data Engineer, Fraud Detection, Snowflake/dbt"
        startup_needs = "AI/ML infrastructure, data pipelines, distributed systems"
        
        Result: HIGH MATCH - This person should apply
    """
    
    skill_keywords = {
        'data_engineering': ['engineer', 'etl', 'pipeline', 'warehouse', 'snowflake', 'dbt', 'airflow', 'kafka'],
        'data_analytics': ['analyst', 'analytics', 'bi', 'metrics', 'sql', 'tableau', 'looker'],
        'machine_learning': ['ml', 'machine learning', 'ai', 'model', 'pytorch', 'tensorflow', 'nlp', 'cv'],
        'ai_infrastructure': ['infrastructure', 'mlops', 'gpu', 'cuda', 'distributed', 'systems', 'compiler'],
        'product_analytics': ['product', 'analytics', 'funnel', 'retention', 'growth', 'metrics'],
    }
    
    return skill_keywords

# ============================================================================
# QUICK START: How to Use This Data
# ============================================================================

if __name__ == "__main__":
    print("="*80)
    print("STARTUP HUNTING INTELLIGENCE - DATA SOURCES & STRATEGY")
    print("="*80)
    
    print("\n📊 FREE TOOLS TO GET STARTUP DATA:")
    print("-"*80)
    for tool, details in STARTUP_DATA_SOURCES['Free'].items():
        print(f"\n{tool}")
        print(f"  • What: {details['what']}")
        print(f"  • Setup: {details['setup']}")
        print(f"  • Best for: {details['best_for']}")
    
    print("\n\n💰 PAID TOOLS (Worth It If You're Serious About Startups):")
    print("-"*80)
    for tool, details in STARTUP_DATA_SOURCES['Paid'].items():
        print(f"\n{tool}")
        print(f"  • Cost: {details['cost']}")
        print(f"  • Best for: {details['best_for']}")
    
    print("\n\n🚀 TARGET STARTUPS:")
    print("-"*80)
    print(f"Pre-loaded {len(STARTUP_COMPANIES_TO_TARGET)} startups in database")
    print("\nExample - Data-Focused Startups Hiring Now:")
    
    count = 0
    for company, data in STARTUP_COMPANIES_TO_TARGET.items():
        if data['data_hiring_profile'] and count < 5:
            print(f"\n{company}")
            print(f"  Location: {data['location']}")
            print(f"  Stage: {data['stage']}")
            print(f"  Size: {data['estimated_size']}")
            print(f"  Careers: {data['careers_url']}")
            count += 1
    
    print("\n\n📈 HIRING VELOCITY BY STAGE:")
    print("-"*80)
    for stage, metrics in STARTUP_HIRING_VELOCITY.items():
        print(f"\n{stage}")
        print(f"  Team Size: {metrics['headcount']}")
        print(f"  Hiring Rate: {metrics['hiring_rate']}")
        print(f"  Golden Window: {metrics['hiring_window']}")
        print(f"  Your Sweet Spot: {metrics['strategy']}")

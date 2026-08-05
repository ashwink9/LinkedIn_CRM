#!/usr/bin/env python3
"""
LinkedIn CRM - Interactive Query Interface
Your personal LinkedIn network analyzer for job search
"""

import pandas as pd
from linkedin_crm_fixed import LinkedInCRM
import sys

def generate_message_draft(contact, goal):
    """Generate a personalized message draft"""
    name = contact['First Name']
    position = contact['Position']
    company = contact['Company']
    
    # Classify the contact type
    position_lower = str(position).lower()
    
    # Determine message style based on role
    if any(x in position_lower for x in ['recruiter', 'recruiting', 'talent', 'hr']):
        message = f"""Hi {name},

I hope you're doing well! I'm currently exploring {goal} opportunities and would love to learn more about openings at {company}.

Given your work in talent acquisition, I thought you might be the right person to connect with. I have 9+ years of experience spanning data analytics, engineering, and AI/ML across e-commerce, healthcare, and martech.

Would you be open to a brief conversation about potential opportunities or could you point me to the right team?

Best regards,
Ashwin"""
    
    elif any(x in position_lower for x in ['founder', 'ceo', 'president', 'chief', 'vp', 'head of']):
        message = f"""Hi {name},

I've been following {company}'s work and am impressed by what you're building. I'm currently exploring {goal} opportunities where I can leverage my background in data analytics, AI/ML, and business strategy.

With 9 years of experience including work at Abbott, Sofar Sounds, and EmberTribe, I've built end-to-end analytics systems, ML pipelines, and data-driven decision frameworks.

Would you be open to a brief conversation about how I might contribute to {company}'s data/analytics initiatives?

Best,
Ashwin"""
    
    elif any(x in position_lower for x in ['data', 'analytics', 'engineer', 'scientist', 'ml', 'ai']):
        message = f"""Hi {name},

Hope you're doing well! I noticed you're working on data/analytics at {company}. I'm currently exploring {goal} roles and would love to learn more about the team's work.

I have 9 years across data analytics, engineering, and AI/ML - recently built RAG systems, automated agents, and modern data pipelines (dbt, Snowflake). Previously at Abbott, Sofar Sounds, and EmberTribe.

Would you be open to a quick chat about what you're working on and potential opportunities on your team? Happy to share more about my background.

Best,
Ashwin"""
    
    else:
        message = f"""Hi {name},

I hope you're doing well! I'm currently exploring {goal} opportunities and noticed you're at {company}.

I have 9 years of experience in data analytics, engineering, and AI/ML work across healthcare, e-commerce, and martech. I'm particularly interested in roles that combine technical execution with business strategy.

Would you be open to connecting about potential opportunities at {company} or could you point me to the right person?

Thanks,
Ashwin"""
    
    return message


def main():
    # Initialize CRM (using files in current directory)
    crm = LinkedInCRM()
    
    print("\n" + "="*80)
    print("🔍 LINKEDIN CRM - JOB SEARCH INTELLIGENCE")
    print("="*80)
    
    # Show network overview
    stats = crm.analyze_network()
    print(f"\n📊 Network Overview:")
    print(f"   • {stats['total_connections']} total connections")
    print(f"   • {stats['recent_30d']} connected in last 30 days (warm leads)")
    print(f"   • {stats['incoming_invites']} incoming invites (they found YOU - high engagement)")
    print(f"   • {stats['with_email']} with email addresses (multi-channel option)")
    
    print(f"\n🏢 Top Companies in Your Network:")
    for i, (company, count) in enumerate(list(stats['top_companies'].items())[:10], 1):
        if pd.notna(company):
            print(f"   {i:2}. {company}: {count} connections")
    
    print("\n\n" + "="*80)
    print("QUERY MODE - Find the right people to message")
    print("="*80)
    
    # Predefined queries based on Ashwin's job search
    queries = {
        '1': {
            'name': 'Senior Data Analyst roles',
            'goal': 'Senior Data Analyst or Analytics Engineer role',
            'keywords': 'data analyst analytics engineer'
        },
        '2': {
            'name': 'Data Engineering roles (modern stack)',
            'goal': 'Data Engineer role with Snowflake/dbt/Kafka',
            'keywords': 'data engineering snowflake dbt kafka'
        },
        '3': {
            'name': 'AI/ML roles (consulting or product)',
            'goal': 'AI/ML Consultant or ML Engineer role',
            'keywords': 'ai ml machine learning consultant'
        },
        '4': {
            'name': 'Marketing Analytics roles',
            'goal': 'Marketing Data Analyst or Consumer Insights role',
            'keywords': 'marketing analytics consumer insights'
        },
        '5': {
            'name': 'Find bridges to specific company',
            'goal': 'referral at target company',
            'keywords': 'referral'
        },
        '6': {
            'name': 'Custom search',
            'goal': 'custom',
            'keywords': 'custom'
        }
    }
    
    print("\nWhat are you looking for?")
    for key, query in queries.items():
        print(f"  {key}. {query['name']}")
    
    choice = input("\nEnter choice (1-6): ").strip()
    
    if choice == '5':
        company = input("Enter target company name: ").strip()
        print(f"\n🎯 Finding bridges to {company}...")
        bridges = crm.find_company_bridges(company, top_n=10)
        if len(bridges) > 0:
            print(f"\n✅ Found {len(bridges)} connections at {company}:\n")
            print(bridges.to_string(index=False))
            
            # Generate message for top contact
            top_contact = bridges.iloc[0]
            print("\n\n" + "="*80)
            print(f"📝 SUGGESTED MESSAGE for {top_contact['First Name']} {top_contact['Last Name']}")
            print("="*80)
            msg = generate_message_draft(top_contact, f"opportunities at {company}")
            print(msg)
        else:
            print(f"\n❌ No direct connections found at {company}")
            print("\nTIP: Try these alternatives:")
            print("  1. Search for companies in the same industry")
            print("  2. Look for VCs/investors who might know people there")
            print("  3. Search for alumni from your universities")
        return
        
    elif choice == '6':
        custom_goal = input("Describe what you're looking for: ").strip()
        selected_query = {
            'name': 'Custom search',
            'goal': custom_goal,
            'keywords': custom_goal
        }
    elif choice in ['1', '2', '3', '4']:
        selected_query = queries[choice]
    else:
        print("Invalid choice")
        return
        
    # Prompts for results count for role-based searches
    try:
        limit_input = input("\nEnter number of results to display (5-50) [Default: 10]: ").strip()
        if limit_input:
            num_results = int(limit_input)
            if num_results < 5:
                print("⚠️ Minimum is 5. Using 5.")
                num_results = 5
            elif num_results > 50:
                print("⚠️ Maximum is 50. Using 50.")
                num_results = 50
        else:
            num_results = 10
    except ValueError:
        print("⚠️ Invalid input. Using default (10).")
        num_results = 10
        
    print(f"\n🎯 Searching for: {selected_query['name']}")
    print(f"Goal: {selected_query['goal']}\n")
    
    # Run the query
    results = crm.find_top_contacts(selected_query['keywords'], top_n=num_results)
    
    print("\n" + "="*80)
    print(f"TOP {len(results)} CONTACTS TO MESSAGE")
    print("="*80)
    
    # Display results
    for idx, (_, contact) in enumerate(results.iterrows(), 1):
        print(f"\n{idx}. {contact['First Name']} {contact['Last Name']}")
        print(f"   📍 {contact['Position']}")
        print(f"   🏢 {contact['Company']}")
        print(f"   📅 Connected: {contact['Connected On'].strftime('%Y-%m-%d')} ({(pd.Timestamp.now() - contact['Connected On']).days} days ago)")
        print(f"   🔗 {contact['URL']}")
        if pd.notna(contact['Email Address']):
            print(f"   📧 {contact['Email Address']}")
        h1b_status = "Yes (Filed in 2025)" if contact.get('h1b_2025') else "No filings found for 2025"
        print(f"   🇺🇸 H1B Sponsor: {h1b_status}")
        print(f"   ⭐ Score: {contact['total_score']:.0f}/100 " +
              f"(Relevance: {contact['relevance_score']:.0f}, " +
              f"Seniority: {contact['seniority_score']:.0f}, " +
              f"Age: {contact['age_score']:.0f}, " +
              f"H1B: {contact['h1b_score']:.0f})")
              
    # Generate message for top contact
    if len(results) > 0:
        print("\n\n" + "="*80)
        print("📝 SUGGESTED MESSAGE FOR TOP CONTACT")
        print("="*80)
        
        top_contact = results.iloc[0]
        message = generate_message_draft(top_contact, selected_query['goal'])
        print(f"\nTo: {top_contact['First Name']} {top_contact['Last Name']}")
        print(f"Subject: Exploring {selected_query['goal']} opportunities\n")
        print(message)
        
        # Save results to CSV
        output_file = 'linkedin_top_contacts.csv'
        results.to_csv(output_file, index=False)
        print(f"\n\n✅ Full results saved to: {output_file}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Strategic LinkedIn CRM - Advanced Job Search Interface
Focuses on senior decision-makers, established relationships, and actionable intelligence
"""

import pandas as pd
from linkedin_strategic_crm import StrategicLinkedInCRM
import sys

def display_contact_card(idx, contact, show_jobs=True):
    """Display a formatted contact card"""
    print(f"\n{'='*80}")
    print(f"#{idx} - {contact['First Name']} {contact['Last Name']}")
    print(f"{'='*80}")
    print(f"📍 Position:    {contact['Position']}")
    print(f"🏢 Company:     {contact['Company']}")
    print(f"👔 Level:       {contact['seniority_level']}")
    print(f"📅 Connected:   {contact['Connected On'].strftime('%Y-%m-%d')} ({int(contact['connection_age_days'])} days ago / {int(contact['connection_age_days']/30)} months)")
    print(f"⭐ Score:       {contact['strategic_score']:.0f}/100")
    print(f"🔗 Profile:     {contact['URL']}")
    
    if pd.notna(contact.get('Email Address')) and contact.get('Email Address') != '':
        print(f"📧 Email:       {contact['Email Address']}")
    
    if show_jobs and pd.notna(contact.get('company_jobs_url')):
        print(f"\n💼 APPLY HERE:  {contact['company_jobs_url']}")
        print(f"   ⚡ Action:    1) Check jobs  2) Reach out to {contact['First Name']} for referral")


def generate_referral_message(contact):
    """Generate a personalized referral request message"""
    name = contact['First Name']
    company = contact['Company']
    position = contact['Position']
    connection_months = int(contact['connection_age_days'] / 30)
    
    # Tailor message based on seniority
    if contact['seniority_level'] in ['C-Level/Founder', 'VP/Director']:
        message = f"""Hi {name},

I hope you've been well! We've been connected for {connection_months} months now and I've followed your work at {company} with great interest.

I'm currently exploring senior data analytics and AI/ML engineering opportunities, and I noticed {company} has some exciting openings in this space. Given your leadership in {position.lower()}, I wanted to reach out directly.

Would you be open to a brief conversation about the team's work and how I might contribute? I've spent 9 years building analytics systems, ML pipelines, and data strategies across healthcare, e-commerce, and martech.

I'd greatly value your perspective on the role and the team.

Best regards,
Ashwin"""
    
    elif contact['seniority_level'] == 'HR/Recruiting':
        message = f"""Hi {name},

I hope this finds you well! We connected {connection_months} months ago and I wanted to reach out about potential opportunities at {company}.

I'm currently seeking senior data analytics or ML engineering roles and noticed {company} has relevant openings. With 9+ years across data engineering, analytics, and AI/ML (Snowflake, dbt, RAG systems, fraud detection), I believe I could add significant value.

Would you be open to discussing how my background aligns with {company}'s needs? Happy to share my resume and portfolio.

Looking forward to connecting,
Ashwin"""
    
    else:  # Manager/Lead or Senior
        message = f"""Hi {name},

Hope you're doing well! We connected {connection_months} months back and I've enjoyed following your work at {company}.

I'm currently exploring data analytics and ML engineering roles and saw that {company} has some interesting openings. I'd love to learn more about what the team is working on and whether there might be a fit.

I have 9 years building end-to-end data systems - recently worked on RAG pipelines, automated agents, modern data stacks (dbt, Snowflake), and fraud detection at scale. Previously at Abbott, Sofar Sounds, and EmberTribe.

Would you be open to a quick chat about the team and potential opportunities? Happy to share more about my work.

Best,
Ashwin"""
    
    return message


def main():
    print("\n" + "="*80)
    print("🎯 STRATEGIC LINKEDIN CRM - JOB SEARCH COMMAND CENTER")
    print("="*80)
    print("Focus: Senior decision-makers | Established relationships | Direct job access")
    
    # Initialize
    crm = StrategicLinkedInCRM()
    stats = crm.get_network_intelligence()
    
    # Display network intelligence
    print(f"\n📊 YOUR NETWORK INTELLIGENCE:")
    print(f"   ├─ Total Connections: {stats['total_connections']}")
    print(f"   ├─ Data Domain Pros: {stats['data_domain_total']} (your target market)")
    print(f"   ├─ Senior Decision-Makers: {stats['senior_data_contacts']} (can hire or refer you)")
    print(f"   ├─ Established (6+ months): {stats['established_connections']} (warm relationships)")
    print(f"   └─ With Email: {stats['with_email']} (multi-channel outreach)")
    
    print(f"\n👔 SENIORITY BREAKDOWN:")
    seniority_order = ['C-Level/Founder', 'VP/Director', 'HR/Recruiting', 'Manager/Lead', 'Senior', 'Mid-Level', 'Junior/Intern', 'Unknown']
    for level in seniority_order:
        count = stats['by_seniority'].get(level, 0)
        if count > 0:
            print(f"   {level}: {count}")
    
    # Main menu
    print("\n\n" + "="*80)
    print("STRATEGIC SEARCH OPTIONS")
    print("="*80)
    
    options = {
        '1': 'Top Decision-Makers (VP/Director+ in Data) - Your Best Bets',
        '2': 'HR & Recruiting Contacts (Direct Hiring Access)',
        '3': 'Senior Managers in Data Domain (Referral Power)',
        '4': 'Companies Where You Have Insider Access (Multiple Senior Contacts)',
        '5': 'Long-Term Connections (2+ years, Strongest Relationships)',
        '6': 'Custom Search (Advanced Filters)',
        '7': 'Export Top 50 Contacts to CSV',
        '8': 'Exit'
    }
    
    for key, desc in options.items():
        print(f"  {key}. {desc}")
    
    choice = input("\nSelect option (1-8): ").strip()
    
    # Execute based on choice
    if choice == '1':
        print("\n" + "="*80)
        print("🎯 TOP DECISION-MAKERS (VP/Director+ Level in Data Domain)")
        print("="*80)
        print("Strategy: These are senior people who can HIRE or REFER you directly")
        print("Action: Message them → Check their company jobs → Apply with referral mention\n")
        
        results = crm.find_decision_makers(
            min_seniority='VP/Director',
            data_domain_only=True,
            min_connection_age_days=90,
            top_n=15
        )
        
        for idx, (_, contact) in enumerate(results.iterrows(), 1):
            display_contact_card(idx, contact)
        
        # Show message for top contact
        if len(results) > 0:
            print("\n\n" + "="*80)
            print("📝 SAMPLE REFERRAL MESSAGE (Top Contact)")
            print("="*80)
            top = results.iloc[0]
            print(f"\nTo: {top['First Name']} {top['Last Name']}")
            print(f"Subject: Exploring opportunities at {top['Company']}\n")
            print(generate_referral_message(top))
    
    elif choice == '2':
        print("\n" + "="*80)
        print("🎯 HR & RECRUITING CONTACTS")
        print("="*80)
        print("Strategy: Direct line to hiring - they screen and schedule interviews")
        print("Action: Send intro → Ask about open roles → Share resume\n")
        
        hr_contacts = crm.connections[
            (crm.connections['seniority_level'] == 'HR/Recruiting') &
            (crm.connections['connection_age_days'] >= 30)
        ].copy()
        
        hr_contacts['strategic_score'] = hr_contacts.apply(crm.score_strategic_contact, axis=1)
        hr_contacts = hr_contacts.nlargest(10, 'strategic_score')
        
        for idx, (_, contact) in enumerate(hr_contacts.iterrows(), 1):
            display_contact_card(idx, contact)
    
    elif choice == '3':
        print("\n" + "="*80)
        print("🎯 SENIOR MANAGERS IN DATA DOMAIN")
        print("="*80)
        print("Strategy: Managers have referral bonus incentive and hiring influence")
        print("Action: Ask about their team → Request referral → Apply to specific roles\n")
        
        results = crm.find_decision_makers(
            min_seniority='Manager/Lead',
            data_domain_only=True,
            min_connection_age_days=180,
            top_n=15
        )
        
        # Filter to only Manager/Lead level (exclude VP/Director)
        results = results[results['seniority_level'] == 'Manager/Lead']
        
        for idx, (_, contact) in enumerate(results.head(10).iterrows(), 1):
            display_contact_card(idx, contact)
    
    elif choice == '4':
        print("\n" + "="*80)
        print("🎯 COMPANIES WITH INSIDER ACCESS")
        print("="*80)
        print("Strategy: Multiple senior contacts = strong referral network")
        print("Action: Apply on company job board → Ask contacts for referral\n")
        
        companies = crm.find_companies_with_insider_access(top_n=15)
        
        for idx, (_, company) in enumerate(companies.iterrows(), 1):
            print(f"\n{idx}. {company['Company']}")
            print(f"   ├─ Senior Contacts: {int(company['senior_contact_count'])} (VP/Director/Manager level)")
            print(f"   ├─ Avg Relationship: {int(company['avg_relationship_age'])} days ({int(company['avg_relationship_age']/30)} months)")
            print(f"   ├─ Highest Level: {company['highest_seniority']}")
            print(f"   └─ Jobs Board: {company['company_jobs_url']}")
        
        # Show who to contact at top company
        if len(companies) > 0:
            top_company = companies.iloc[0]['Company']
            print(f"\n\n{'='*80}")
            print(f"YOUR CONTACTS AT {top_company.upper()}")
            print(f"{'='*80}")
            
            company_contacts = crm.connections[
                (crm.connections['Company'] == top_company) &
                (crm.connections['seniority_level'].isin(['Manager/Lead', 'VP/Director', 'C-Level/Founder', 'HR/Recruiting']))
            ].copy()
            
            company_contacts['strategic_score'] = company_contacts.apply(crm.score_strategic_contact, axis=1)
            company_contacts = company_contacts.nlargest(5, 'strategic_score')
            
            for idx, (_, contact) in enumerate(company_contacts.iterrows(), 1):
                print(f"\n{idx}. {contact['First Name']} {contact['Last Name']}")
                print(f"   Position: {contact['Position']}")
                print(f"   Level: {contact['seniority_level']}")
                print(f"   Connected: {int(contact['connection_age_days'])} days ago")
                print(f"   Profile: {contact['URL']}")
    
    elif choice == '5':
        print("\n" + "="*80)
        print("🎯 LONG-TERM CONNECTIONS (2+ Years)")
        print("="*80)
        print("Strategy: Established relationships = highest response rate")
        print("Action: Reference shared history → Make specific ask\n")
        
        results = crm.find_decision_makers(
            min_seniority='Manager/Lead',
            data_domain_only=True,
            min_connection_age_days=730,  # 2+ years
            top_n=15
        )
        
        for idx, (_, contact) in enumerate(results.iterrows(), 1):
            years = int(contact['connection_age_days'] / 365)
            print(f"\n{idx}. {contact['First Name']} {contact['Last Name']}")
            print(f"   📍 {contact['Position']}")
            print(f"   🏢 {contact['Company']}")
            print(f"   👔 {contact['seniority_level']}")
            print(f"   ⏰ Connected for {years} years ({int(contact['connection_age_days'])} days)")
            print(f"   ⭐ Score: {contact['strategic_score']:.0f}/100")
            print(f"   🔗 {contact['URL']}")
            if pd.notna(contact['company_jobs_url']):
                print(f"   💼 {contact['company_jobs_url']}")
    
    elif choice == '6':
        print("\n" + "="*80)
        print("🎯 CUSTOM SEARCH")
        print("="*80)
        
        print("\nSeniority Level:")
        print("  1. VP/Director+ only (highest decision power)")
        print("  2. Manager+ (includes leads)")
        print("  3. All senior levels")
        
        sen_choice = input("Select (1-3): ").strip()
        seniority_map = {
            '1': 'VP/Director',
            '2': 'Manager/Lead',
            '3': 'Senior'
        }
        min_seniority = seniority_map.get(sen_choice, 'Manager/Lead')
        
        print("\nMinimum Connection Age:")
        print("  1. 2+ years (strongest)")
        print("  2. 1+ year (established)")
        print("  3. 6+ months (moderate)")
        print("  4. 3+ months (recent)")
        
        age_choice = input("Select (1-4): ").strip()
        age_map = {'1': 730, '2': 365, '3': 180, '4': 90}
        min_age = age_map.get(age_choice, 180)
        
        data_only = input("\nData domain only? (y/n): ").strip().lower() == 'y'
        
        num_results = int(input("How many results? (1-50): ").strip() or "15")
        
        results = crm.find_decision_makers(
            min_seniority=min_seniority,
            data_domain_only=data_only,
            min_connection_age_days=min_age,
            top_n=num_results
        )
        
        print(f"\n{'='*80}")
        print(f"RESULTS ({len(results)} contacts)")
        print(f"{'='*80}")
        
        for idx, (_, contact) in enumerate(results.iterrows(), 1):
            display_contact_card(idx, contact, show_jobs=True)
    
    elif choice == '7':
        print("\n" + "="*80)
        print("📊 EXPORTING TOP 50 CONTACTS")
        print("="*80)
        
        results = crm.find_decision_makers(
            min_seniority='Manager/Lead',
            data_domain_only=True,
            min_connection_age_days=90,
            top_n=50
        )
        
        output_file = 'strategic_contacts_export.csv'
        results.to_csv(output_file, index=False)
        
        print(f"\n✅ Exported {len(results)} contacts to: {output_file}")
        print(f"\nColumns included:")
        print(f"   • Name, Position, Company")
        print(f"   • Seniority Level")
        print(f"   • Connection Age (days)")
        print(f"   • Strategic Score")
        print(f"   • LinkedIn Profile URL")
        print(f"   • Company Jobs URL")
    
    elif choice == '8':
        print("\n👋 Good luck with your job search!")
        return
    
    else:
        print("\n❌ Invalid choice")
        return
    
    # Offer to continue
    print("\n\n" + "="*80)
    cont = input("\nRun another search? (y/n): ").strip().lower()
    if cont == 'y':
        main()
    else:
        print("\n✅ Results saved. Check for CSV exports in current directory.")
        print("💡 TIP: Copy the job URLs and LinkedIn profile links for easy access!")


if __name__ == "__main__":
    main()

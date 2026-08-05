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
    print(f"🏭 Industry:    {contact.get('industry_domain', 'Other')}")
    h1b_status = "Yes (Filed in 2025)" if contact.get('h1b_2025') else "No filings found for 2025"
    print(f"🇺🇸 H1B Sponsor:  {h1b_status}")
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
        '4': 'Custom Search (Advanced Filters)',
        '5': 'Exit'
    }
    
    for key, desc in options.items():
        print(f"  {key}. {desc}")
    
    choice = input("\nSelect option (1-5): ").strip()
    
    # Prompt for results count and H1B status for strategic searches
    if choice in ['1', '2', '3', '4']:
        print("\nFilter by 2025 H1B Sponsorship Status:")
        print("  1. Show all profiles [Default]")
        print("  2. Only show profiles at companies that filed H1B in 2025")
        print("  3. Only show profiles at companies that did NOT file H1B in 2025")
        h1b_ch = input("Select (1-3): ").strip()
        h1b_status = None
        if h1b_ch == '2':
            h1b_status = 'yes'
        elif h1b_ch == '3':
            h1b_status = 'no'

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
            top_n=num_results,
            h1b_status=h1b_status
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
        
        if h1b_status == 'yes':
            hr_contacts = hr_contacts[hr_contacts['Company'].apply(crm.has_h1b_filing) == True]
        elif h1b_status == 'no':
            hr_contacts = hr_contacts[hr_contacts['Company'].apply(crm.has_h1b_filing) == False]
            
        hr_contacts['strategic_score'] = hr_contacts.apply(crm.score_strategic_contact, axis=1)
        hr_contacts = hr_contacts.nlargest(num_results, 'strategic_score')
        
        for idx, (_, contact) in enumerate(hr_contacts.iterrows(), 1):
            display_contact_card(idx, contact)
    
    elif choice == '3':
        print("\n" + "="*80)
        print("🎯 SENIOR MANAGERS IN DATA DOMAIN")
        print("="*80)
        print("Strategy: Managers have referral bonus incentive and hiring influence")
        print("Action: Ask about their team → Request referral → Apply to specific roles\n")
        
        results = crm.find_decision_makers(
            data_domain_only=True,
            min_connection_age_days=180,
            top_n=num_results,
            allowed_seniority_levels=['Manager/Lead'],
            h1b_status=h1b_status
        )
        
        for idx, (_, contact) in enumerate(results.iterrows(), 1):
            display_contact_card(idx, contact)
    
    elif choice == '4':
        print("\n" + "="*80)
        print("🎯 CUSTOM SEARCH")
        print("="*80)
        
        print("\nMinimum Connection Age:")
        print("  1. 2+ years (strongest)")
        print("  2. 1+ year (established)")
        print("  3. 6+ months (moderate)")
        print("  4. 3+ months (recent)")
        
        age_choice = input("Select (1-4): ").strip()
        age_map = {'1': 730, '2': 365, '3': 180, '4': 90}
        min_age = age_map.get(age_choice, 180)
        
        print("\nFilter by Industry Domain:")
        print("  1. All Industries [Default]")
        print("  2. AI")
        print("  3. Healthcare")
        print("  4. Retail")
        print("  5. Finance")
        print("  6. Consulting")
        print("  7. Software")
        print("  8. Education/Research")
        print("  9. Manufacturing")
        print("  10. Other")
        ind_choice = input("Select (1-10): ").strip()
        ind_map = {
            '2': 'AI', '3': 'Healthcare', '4': 'Retail', '5': 'Finance',
            '6': 'Consulting', '7': 'Software', '8': 'Education/Research',
            '9': 'Manufacturing', '10': 'Other'
        }
        target_industry = ind_map.get(ind_choice, None)
        
        results = crm.find_decision_makers(
            min_seniority='Manager/Lead',
            data_domain_only=False,
            min_connection_age_days=min_age,
            top_n=num_results,
            target_industry=target_industry,
            h1b_status=h1b_status
        )
        
        print(f"\n{'='*80}")
        print(f"RESULTS ({len(results)} contacts)")
        print(f"{'='*80}")
        
        for idx, (_, contact) in enumerate(results.iterrows(), 1):
            display_contact_card(idx, contact, show_jobs=True)
    
    elif choice == '5':
        print("\n👋 Good luck with your job search!")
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

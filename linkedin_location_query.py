#!/usr/bin/env python3
"""
Location-Aware Strategic LinkedIn CRM
Filter contacts by state/city for targeted outreach
"""

import pandas as pd
from linkedin_location_crm import LocationEnhancedLinkedInCRM
from company_hq_database import STATE_FULL_NAMES

def display_location_contact(idx, contact):
    """Display a formatted contact card with location"""
    print(f"\n{'='*80}")
    print(f"#{idx} - {contact['First Name']} {contact['Last Name']}")
    print(f"{'='*80}")
    print(f"📍 Location:    {contact.get('location', 'Unknown')}")
    print(f"📝 Position:    {contact['Position']}")
    print(f"🏢 Company:     {contact['Company']}")
    print(f"👔 Level:       {contact['seniority_level']}")
    print(f"📅 Connected:   {contact['Connected On'].strftime('%Y-%m-%d')} ({int(contact['connection_age_days'])} days ago)")
    print(f"⭐ Score:       {contact['strategic_score']:.0f}/100")
    print(f"🔗 Profile:     {contact['URL']}")
    
    if pd.notna(contact.get('Email Address')) and contact.get('Email Address') != '':
        print(f"📧 Email:       {contact['Email Address']}")
    
    if pd.notna(contact.get('company_jobs_url')):
        print(f"\n💼 APPLY HERE:  {contact['company_jobs_url']}")


def main():
    print("\n" + "="*80)
    print("🎯 LOCATION-AWARE LINKEDIN CRM - CITY-SPECIFIC OUTREACH")
    print("="*80)
    print("Find decision-makers in your target cities (MA, NY, CA, etc.)")
    
    # Initialize
    crm = LocationEnhancedLinkedInCRM()
    
    # Get location summary
    location_summary = crm.get_location_summary()
    
    print("\n📊 YOUR NETWORK BY STATE:")
    print("="*80)
    
    for idx, (state, row) in enumerate(location_summary.iterrows(), 1):
        state_name = STATE_FULL_NAMES.get(state, state)
        print(f"\n{idx}. {state} - {state_name}")
        print(f"   Total: {int(row['total_contacts'])} connections")
        print(f"   Data Domain: {int(row['data_domain'])} professionals")
        print(f"   Decision-Makers: {int(row['senior_decision_makers'])} (VP/Director+)")
    
    print("\n\n" + "="*80)
    print("SEARCH OPTIONS")
    print("="*80)
    
    options = {
        '1': 'Search Specific State (MA, NY, CA, etc.)',
        '2': 'Compare Two States Side-by-Side',
        '3': 'Find Companies with Insider Access in a State',
        '4': 'Export All Locations to CSV',
        '5': 'Massachusetts (MA) Quick View',
        '6': 'New York (NY) Quick View',
        '7': 'California (CA) Quick View',
        '8': 'Exit'
    }
    
    for key, desc in options.items():
        print(f"  {key}. {desc}")
    
    choice = input("\nSelect option (1-8): ").strip()
    
    if choice == '1':
        print("\n" + "="*80)
        print("SEARCH SPECIFIC STATE")
        print("="*80)
        
        print("\nAvailable states:")
        states_list = sorted(location_summary.index.tolist())
        for i, state in enumerate(states_list, 1):
            count = int(location_summary.loc[state, 'total_contacts'])
            state_name = STATE_FULL_NAMES.get(state, state)
            print(f"  {i:2}. {state} - {state_name} ({count} contacts)")
        
        state_choice = input("\nEnter state code (e.g., MA, NY, CA): ").strip().upper()
        
        if state_choice not in states_list:
            print(f"❌ {state_choice} not found in your network")
            return
        
        print("\nFilters:")
        print("  1. VP/Director+ only (highest decision power)")
        print("  2. Manager+ (includes leads)")
        print("  3. All senior levels")
        
        sen_choice = input("Select seniority (1-3): ").strip()
        seniority_map = {'1': 'VP/Director', '2': 'Manager/Lead', '3': 'Senior'}
        min_seniority = seniority_map.get(sen_choice, 'Manager/Lead')
        
        age_choice = input("Established relationships (90+ days minimum)? (y/n): ").strip().lower()
        min_age = 90 if age_choice != 'n' else 0
        
        results = crm.find_contacts_by_location(
            state_choice,
            min_seniority=min_seniority,
            data_domain_only=True,
            min_connection_age_days=min_age,
            top_n=20
        )
        
        print(f"\n{'='*80}")
        print(f"RESULTS: {len(results)} contacts in {state_choice}")
        print(f"{'='*80}")
        
        for idx, (_, contact) in enumerate(results.iterrows(), 1):
            display_location_contact(idx, contact)
    
    elif choice == '2':
        print("\n" + "="*80)
        print("COMPARE TWO STATES")
        print("="*80)
        
        state1 = input("First state (e.g., MA): ").strip().upper()
        state2 = input("Second state (e.g., NY): ").strip().upper()
        
        results1 = crm.find_contacts_by_location(state1, top_n=10)
        results2 = crm.find_contacts_by_location(state2, top_n=10)
        
        print(f"\n{'='*80}")
        print(f"{state1} vs {state2} COMPARISON")
        print(f"{'='*80}")
        
        state1_name = STATE_FULL_NAMES.get(state1, state1)
        state2_name = STATE_FULL_NAMES.get(state2, state2)
        
        print(f"\n{state1} ({state1_name}): {len(results1)} decision-makers")
        print(f"{state2} ({state2_name}): {len(results2)} decision-makers")
        
        print(f"\n{'─'*80}")
        print(f"{state1} - TOP CONTACTS")
        print(f"{'─'*80}")
        
        for idx, (_, contact) in enumerate(results1.head(5).iterrows(), 1):
            print(f"\n{idx}. {contact['First Name']} {contact['Last Name']}")
            print(f"   📍 {contact['location']}")
            print(f"   Position: {contact['Position']} at {contact['Company']}")
            print(f"   Level: {contact['seniority_level']}")
            print(f"   Score: {contact['strategic_score']:.0f}/100")
        
        print(f"\n{'─'*80}")
        print(f"{state2} - TOP CONTACTS")
        print(f"{'─'*80}")
        
        for idx, (_, contact) in enumerate(results2.head(5).iterrows(), 1):
            print(f"\n{idx}. {contact['First Name']} {contact['Last Name']}")
            print(f"   📍 {contact['location']}")
            print(f"   Position: {contact['Position']} at {contact['Company']}")
            print(f"   Level: {contact['seniority_level']}")
            print(f"   Score: {contact['strategic_score']:.0f}/100")
        
        print(f"\n{'='*80}")
        print(f"VERDICT")
        print(f"{'='*80}")
        print(f"\n{state1}: {len(results1)} strong leads")
        print(f"{state2}: {len(results2)} strong leads")
        
        winner = state1 if len(results1) > len(results2) else state2
        print(f"\n💡 Recommendation: Focus on {winner} (more insider access)")
    
    elif choice == '3':
        print("\n" + "="*80)
        print("COMPANIES WITH INSIDER ACCESS BY STATE")
        print("="*80)
        
        state = input("Enter state code (MA, NY, CA, etc.): ").strip().upper()
        
        companies = crm.find_companies_by_location(state)
        
        print(f"\n{'='*80}")
        print(f"TOP COMPANIES IN {state}")
        print(f"{'='*80}")
        
        for idx, (_, company) in enumerate(companies.iterrows(), 1):
            print(f"\n{idx}. {company['Company']}")
            print(f"   Contacts: {int(company['contact_count'])} senior data professionals")
            print(f"   Avg Relationship: {int(company['avg_relationship_age'])} days ({int(company['avg_relationship_age']/30)} months)")
            print(f"   Top Level: {company['highest_seniority']}")
            print(f"   Jobs: {company['company_jobs_url']}")
    
    elif choice == '4':
        print("\n" + "="*80)
        print("EXPORTING BY LOCATION")
        print("="*80)
        
        # Create location-grouped export
        export_df = crm.connections[crm.connections['is_data_domain'] == True].copy()
        export_df = export_df[
            (export_df['seniority_level'].isin(['VP/Director', 'Manager/Lead', 'C-Level/Founder'])) &
            (export_df['connection_age_days'] >= 90)
        ].copy()
        
        export_df['strategic_score'] = export_df.apply(crm.score_strategic_contact, axis=1)
        export_df = export_df.sort_values(['state', 'strategic_score'], ascending=[True, False])
        
        output_file = 'location_based_contacts_export.csv'
        cols_to_export = [
            'First Name', 'Last Name', 'Position', 'Company', 'location', 'state',
            'seniority_level', 'connection_age_days', 'strategic_score', 'URL', 
            'Email Address', 'company_jobs_url'
        ]
        
        export_df[cols_to_export].to_csv(output_file, index=False)
        
        print(f"\n✅ Exported {len(export_df)} contacts to: {output_file}")
        print(f"\nBreakdown by state:")
        
        by_state = export_df.groupby('state').size()
        for state, count in by_state.sort_values(ascending=False).items():
            state_name = STATE_FULL_NAMES.get(state, state)
            print(f"   {state} ({state_name}): {count}")
    
    elif choice in ['5', '6', '7']:
        state_map = {'5': 'MA', '6': 'NY', '7': 'CA'}
        state = state_map[choice]
        
        results = crm.find_contacts_by_location(state, top_n=15)
        
        print(f"\n{'='*80}")
        print(f"{state.upper()} - DECISION-MAKERS IN DATA DOMAIN")
        print(f"{'='*80}")
        print(f"Found {len(results)} contacts (manager+ level, 90+ days connection)\n")
        
        for idx, (_, contact) in enumerate(results.iterrows(), 1):
            display_location_contact(idx, contact)
    
    elif choice == '8':
        print("\n👋 Good luck with your targeted outreach!")
        return
    
    else:
        print("\n❌ Invalid choice")
        return
    
    # Offer to continue
    print("\n\n" + "="*80)
    cont = input("\nRun another search? (y/n): ").strip().lower()
    if cont == 'y':
        main()


if __name__ == "__main__":
    main()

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
    h1b_status = "Yes (Filed in 2025)" if contact.get('h1b_2025') else "No filings found for 2025"
    print(f"🇺🇸 H1B Sponsor:  {h1b_status}")
    print(f"📅 Connected:   {contact['Connected On'].strftime('%Y-%m-%d')} ({int(contact['connection_age_days'])} days ago)")
    print(f"⭐ Score:       {contact['strategic_score']:.0f}/100")
    print(f"🔗 Profile:     {contact['URL']}")
    
    if pd.notna(contact.get('Email Address')) and contact.get('Email Address') != '':
        print(f"📧 Email:       {contact['Email Address']}")
    
    if pd.notna(contact.get('company_jobs_url')):
        print(f"\n💼 APPLY HERE:  {contact['company_jobs_url']}")


def main():
    print("\n" + "="*80)
    print("🎯 LOCATION-AWARE LINKEDIN CRM - STATE & H1B SEARCH")
    print("="*80)
    print("Find decision-makers in target states filtered by H1B filings")
    
    # Initialize
    crm = LocationEnhancedLinkedInCRM()
    
    print("\nSEARCH OPTIONS")
    print("="*80)
    
    options = {
        '1': 'Search by State & H1B (Dynamic Selection)',
        '2': 'Export All Locations to CSV',
        '3': 'Exit'
    }
    
    for key, desc in options.items():
        print(f"  {key}. {desc}")
    
    choice = input("\nSelect option (1-3): ").strip()
    
    if choice == '1':
        print("\n" + "="*80)
        print("SEARCH BY STATE & H1B")
        print("="*80)
        
        state_choice = input("Enter state code (e.g., MA, NY, CA, TX) [or leave blank for all]: ").strip().upper()
        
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
            
        # Get count of matching connections before slicing for top_n
        all_results = crm.find_contacts_by_location(
            state_choice,
            min_seniority='Manager/Lead',
            data_domain_only=True,
            min_connection_age_days=90,
            top_n=1000, # Large number to count all matches
            h1b_status=h1b_status
        )
        total_matching = len(all_results)
        
        # Now get the requested number of top results
        results = all_results.head(num_results)
        
        print(f"\n{'='*80}")
        print(f"RESULTS: Showing top {len(results)} of {total_matching} matching connections")
        print(f"{'='*80}")
        
        for idx, (_, contact) in enumerate(results.iterrows(), 1):
            display_location_contact(idx, contact)
            
    elif choice == '2':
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
            'Email Address', 'company_jobs_url', 'h1b_2025'
        ]
        
        export_df[cols_to_export].to_csv(output_file, index=False)
        
        print(f"\n✅ Exported {len(export_df)} contacts to: {output_file}")
        
    elif choice == '3':
        print("\n👋 Good luck with your targeted outreach!")
        return
        
    # Offer to continue
    print("\n\n" + "="*80)
    cont = input("\nRun another search? (y/n): ").strip().lower()
    if cont == 'y':
        main()


if __name__ == "__main__":
    main()

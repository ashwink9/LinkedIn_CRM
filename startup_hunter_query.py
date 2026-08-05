#!/usr/bin/env python3
"""
🚀 STARTUP HUNTER - Interactive Query Interface
Find high-growth startups + Your insider connections + Recruiter network
"""

import pandas as pd
from startup_hunter_crm import StartupHunterCRM
from startup_intelligence_database import (
    STARTUP_HIRING_VELOCITY,
    HIRING_SIGNALS,
    STARTUP_DATA_SOURCES
)

def display_startup_card(idx, person, show_action=True):
    """Display formatted startup employee card"""
    print(f"\n{'─'*80}")
    print(f"#{idx} {person['First Name']} {person['Last Name']}")
    print(f"{'─'*80}")
    print(f"📍 Startup:        {person.get('startup_name', 'Unknown')} ({person.get('funding_stage', 'Unknown')})")
    print(f"📝 Position:       {person['Position']}")
    print(f"👔 Level:          {person.get('seniority_level', 'Unknown')}")
    print(f"📍 Location:       {person.get('startup_location', 'Unknown')}")
    print(f"📅 Connected:      {int(person.get('connection_age_days', 0))} days ago ({int(person.get('connection_age_days', 0)/30)} months)")
    print(f"⭐ Insider Score:  {person.get('startup_insider_score', 0):.0f}/100")
    print(f"🔗 Profile:        {person['URL']}")
    
    if show_action:
        print(f"\n💼 APPLY HERE:     {person.get('careers_url', 'Check LinkedIn jobs')}")
        print(f"   🔍 Research:   {person.get('crunchbase_url', 'Crunchbase profile')}")

def main():
    print("\n" + "="*80)
    print("🚀 STARTUP HUNTER - FIND HIGH-GROWTH STARTUPS WHERE YOU HAVE INSIDER ACCESS")
    print("="*80)
    print("\nStrategy: Startups hire 2-3x faster than established companies")
    print("Your advantage: Find roles through insiders before they hit LinkedIn jobs\n")
    
    # Initialize
    crm = StartupHunterCRM()
    
    # Main menu
    print("="*80)
    print("WHAT DO YOU WANT TO FIND?")
    print("="*80)
    
    options = {
        '1': 'Find my insider connections at target startups (MOST POWERFUL)',
        '2': 'Find recruiters in my network (pre-posted opportunities)',
        '3': 'Find recent hires at startups (timing signals)',
        '4': 'See my startup coverage (where I have access)',
        '5': 'Startups in Boston, MA',
        '6': 'Startups in San Francisco, CA',
        '7': 'Startups in New York, NY',
        '8': 'Learn about startup hiring signals',
        '9': 'View external data sources (Crunchbase, AngelList, etc.)',
        '10': 'Advanced: Custom startup search',
        '11': 'Exit'
    }
    
    for key, desc in options.items():
        print(f"  {key}. {desc}")
    
    choice = input("\nEnter choice (1-11): ").strip()
    
    if choice == '1':
        print("\n" + "="*80)
        print("YOUR INSIDER CONNECTIONS AT TARGET STARTUPS")
        print("="*80)
        print("These are your GOLDEN TICKETS - People who can get you referrals/early opportunities\n")
        
        insiders = crm.find_connections_at_target_startups(data_domain_only=True, top_n=20)
        
        if len(insiders) > 0:
            print(f"✅ Found {len(insiders)} insider connections at high-growth startups\n")
            print("Top Tier (Insider Score 80+): CONTACT FIRST")
            print("  These people are senior enough to influence hiring decisions\n")
            
            top_tier = insiders[insiders['startup_insider_score'] >= 80]
            for idx, (_, person) in enumerate(top_tier.head(5).iterrows(), 1):
                display_startup_card(idx, person)
            
            print("\n\n" + "─"*80)
            print("Second Tier (Insider Score 60-80): ALSO VALUABLE")
            print("  These people can refer you and give you inside info\n")
            
            second_tier = insiders[(insiders['startup_insider_score'] >= 60) & (insiders['startup_insider_score'] < 80)]
            for idx, (_, person) in enumerate(second_tier.head(5).iterrows(), 1):
                display_startup_card(idx, person)
            
            # Strategy guidance
            print("\n" + "="*80)
            print("📋 YOUR STARTUP OUTREACH STRATEGY")
            print("="*80)
            
            startup_groups = insiders.groupby('startup_name').size().sort_values(ascending=False)
            
            print("\nCompanies with Multiple Insiders (HIGHEST PRIORITY):")
            for startup, count in startup_groups[startup_groups > 1].head(5).items():
                startup_data = crm.target_startups.get(startup, {})
                print(f"\n{startup} ({count} insiders)")
                print(f"  Stage: {startup_data.get('stage')}")
                print(f"  Strategy: Message contact #1 → Check jobs → Day 3 message contact #2")
                print(f"  Apply: {startup_data.get('careers_url')}")
        
        else:
            print("❌ No direct connections at target startups")
            print("\nAlternative strategies:")
            print("  1. Use recruiters in your network (Option 2)")
            print("  2. Find startup hiring signals and cold apply (Option 8)")
            print("  3. Connect with people at startups first (Option 9 → LinkedIn)")
    
    elif choice == '2':
        print("\n" + "="*80)
        print("STARTUP RECRUITERS IN YOUR NETWORK")
        print("="*80)
        print("These people often know about roles BEFORE they're posted\n")
        
        recruiters = crm.find_startup_recruiters(top_n=15)
        
        if len(recruiters) > 0:
            print(f"✅ Found {len(recruiters)} recruiters\n")
            
            for idx, (_, person) in enumerate(recruiters.head(10).iterrows(), 1):
                print(f"\n{idx}. {person['First Name']} {person['Last Name']}")
                print(f"   📝 Position: {person['Position']}")
                print(f"   🏢 Company: {person['Company']}")
                print(f"   👔 Level: {person['seniority_level']}")
                print(f"   📅 Connected: {int(person['connection_age_days'])} days ago")
                print(f"   ⭐ Score: {person['recruiter_score']:.0f}/100")
                print(f"   🔗 {person['URL']}")
                if pd.notna(person['Email Address']):
                    print(f"   📧 {person['Email Address']}")
            
            print("\n" + "="*80)
            print("HOW TO USE RECRUITERS")
            print("="*80)
            print("""
Strategy: Recruiters get exclusive access to startup roles

1. MESSAGE: "Hi [Name], I'm exploring startup roles in [domain]. 
   What are you seeing in the market right now?"

2. LISTEN: They'll tell you what startups are hiring

3. PITCH: "I'd be perfect for [role type]. Know anyone?"

4. INSIDER ADVANTAGE: They place candidates, so they have pull with hiring teams

Best Recruiters for Startups:
- Those at recruiting agencies (Manpower, Kforce, etc.)
- Those at staffing firms (work with startups)
- HR people at startup hubs (or recent startup hires)
            """)
        
        else:
            print("❌ No recruiters found in your network")
            print("\nAction: Search for 'Recruiter' on LinkedIn and connect with 10-15")
    
    elif choice == '3':
        print("\n" + "="*80)
        print("RECENT HIRES AT STARTUPS (TIMING SIGNALS)")
        print("="*80)
        print("If they hired someone like you recently, they're likely hiring similar roles\n")
        
        recent = crm.find_recent_hires_at_startups()
        
        if len(recent) > 0:
            print(f"✅ Found {len(recent)} recent hires at target startups\n")
            
            for idx, (_, person) in enumerate(recent.head(10).iterrows(), 1):
                print(f"\n{idx}. {person['First Name']} {person['Last Name']}")
                print(f"   📍 Startup: {person['startup_name']}")
                print(f"   📝 Position: {person['Position']}")
                print(f"   🕐 Hired: {int(person['connection_age_days'])} days ago")
                print(f"   💡 Signal: {person['hiring_signal_strength']}")
                print(f"   📋 Action: {person['recommended_action']}")
                print(f"   Apply: {person['careers_url']}")
        
        else:
            print("No recent hires found")
    
    elif choice == '4':
        print("\n" + "="*80)
        print("YOUR STARTUP COVERAGE ANALYSIS")
        print("="*80)
        print("Where you have the most insider access\n")
        
        coverage = crm.analyze_startup_coverage()
        
        if len(coverage) > 0:
            print(coverage.head(15).to_string())
            
            print("\n" + "="*80)
            print("💡 INSIGHTS")
            print("="*80)
            
            top_startups = coverage.nlargest(3, 'access_score')
            print("\nYour strongest startup connections:")
            for startup_name, data in top_startups.iterrows():
                print(f"\n{startup_name}")
                print(f"  Total connections: {int(data['total_connections'])}")
                print(f"  Data domain pros: {int(data['data_domain'])}")
                print(f"  Leadership: {int(data['leadership'])}")
                print(f"  Your access score: {int(data['access_score'])}/100")
        else:
            print("No startup connections yet")
    
    elif choice in ['5', '6', '7']:
        location_map = {
            '5': 'Boston, MA',
            '6': 'San Francisco, CA',
            '7': 'New York, NY'
        }
        location = location_map[choice]
        
        print(f"\n{'='*80}")
        print(f"STARTUPS IN {location.upper()}")
        print(f"{'='*80}\n")
        
        startups = crm.find_startups_by_location(location)
        
        if len(startups) > 0:
            print(f"✅ Found {len(startups)} connections at {location} startups\n")
            
            for idx, (_, person) in enumerate(startups.head(10).iterrows(), 1):
                print(f"{idx}. {person['First Name']} {person['Last Name']}")
                print(f"   Startup: {person['startup_name']}")
                print(f"   Position: {person['Position']}")
                print(f"   Connected: {int(person['connection_age_days'])} days ago")
                print(f"   Profile: {person['URL']}\n")
        else:
            print(f"No direct connections at {location} startups")
            print("\nNext step: Check Crunchbase for startups in this area")
    
    elif choice == '8':
        print("\n" + "="*80)
        print("🎯 STARTUP HIRING SIGNALS - What to Look For")
        print("="*80)
        
        for signal_type, signals in HIRING_SIGNALS.items():
            print(f"\n{signal_type}:")
            for signal in signals:
                print(f"  • {signal}")
        
        print("\n\n" + "="*80)
        print("⏰ HIRING VELOCITY BY FUNDING STAGE")
        print("="*80)
        
        for stage, metrics in STARTUP_HIRING_VELOCITY.items():
            print(f"\n{stage}:")
            print(f"  Team Size: {metrics['headcount']}")
            print(f"  Hiring Rate: {metrics['hiring_rate']}")
            print(f"  Golden Window: {metrics['hiring_window']}")
            print(f"  Your Strategy: {metrics['strategy']}")
    
    elif choice == '9':
        print("\n" + "="*80)
        print("EXTERNAL DATA SOURCES FOR STARTUP INTELLIGENCE")
        print("="*80)
        
        print("\n📊 FREE TOOLS:")
        print("-"*80)
        
        for tool, details in STARTUP_DATA_SOURCES['Free'].items():
            print(f"\n{tool}")
            print(f"  URL: {details['url']}")
            print(f"  What: {details['what']}")
            print(f"  Setup: {details['setup']}")
            print(f"  Best for: {details['best_for']}")
        
        print("\n\n💰 PAID TOOLS (Worth it for serious startup hunters):")
        print("-"*80)
        
        for tool, details in STARTUP_DATA_SOURCES['Paid'].items():
            print(f"\n{tool}")
            print(f"  Cost: {details['cost']}")
            print(f"  Best for: {details['best_for']}")
    
    elif choice == '10':
        print("\n" + "="*80)
        print("ADVANCED: CUSTOM STARTUP SEARCH")
        print("="*80)
        
        print("\nExample queries you can ask:")
        print('  "Show me Series B startups in SF with data engineering hiring"')
        print('  "Find all healthcare startups with insiders + recent funding"')
        print('  "Show startups that hired people like me in last 6 months"')
        print('  "What Series A startups are in Boston?"')
        
        query = input("\nWhat do you want to find?: ").strip()
        
        print(f"\nProcessing: '{query}'")
        print("\n(This would search Crunchbase API + your LinkedIn data)")
        print("Feature coming soon - for now, use the other options!")
    
    elif choice == '11':
        print("\n👋 Good luck with startup hunting!")
        print("\n💡 Remember: Startups hire 2-3x faster than big companies")
        print("   Your advantage: Insiders + Recruiters + Timing signals")
        return
    
    else:
        print("\n❌ Invalid choice")
        return
    
    # Offer to continue
    print("\n\n" + "="*80)
    cont = input("Run another search? (y/n): ").strip().lower()
    if cont == 'y':
        main()


if __name__ == "__main__":
    main()

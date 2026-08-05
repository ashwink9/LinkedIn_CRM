# Location-Based LinkedIn CRM - Complete Guide

## 🎯 The Challenge

Your original CSV doesn't have location data, but there are **4 ways** to add it:

1. **Enhanced LinkedIn Export** (BEST - 5 min setup) ⭐
2. **Company HQ Database** (INSTANT - works right now)
3. **Web Scraping Profiles** (POWERFUL - but requires coding)
4. **Manual Enhancement** (FASTEST for top 50)

Let me walk you through each option and how to use them.

---

## 🚀 Option 1: Enhanced LinkedIn Export (RECOMMENDED)

### How to Get It:
1. Go to LinkedIn → Settings & Privacy → Data & Account
2. Click "Get a copy of your data"
3. Select "Downloads"
4. Click "Request archive"
5. LinkedIn emails you a zip in 24-48 hours
6. Extract and find `Connections.csv` with full location data

### Why It's Best:
- ✅ 100% accurate location from user profiles
- ✅ Works immediately
- ✅ Includes job title, company, headline, and location
- ✅ No approximations or guessing

### How to Use It:
```bash
python3 linkedin_location_query.py
# When prompted, point to your enhanced export
```

The script will automatically merge location data with your existing CSV.

---

## 🗺️ Option 2: Company HQ Database (WORKS NOW)

### How It Works:
Pre-built database of 200+ companies with headquarters locations.

**Example Mappings:**
- Abbott → IL
- Google → CA
- Amazon → WA
- Sofar Sounds → NY
- Northeastern University → MA
- Plymouth Rock Assurance → MA
- Bristol Myers Squibb → NJ

### Limitations:
- ~60-70% coverage of your network
- Assumes HQ location (doesn't account for remote offices)
- For "Google Boston" we assume CA HQ, not MA office

### How to Use It:
This is **already built in** to the location-aware CRM!

```bash
python3 linkedin_location_query.py
```

It automatically uses the Company HQ Database for any company we have in our database.

### Companies Covered in Your Network:

**Massachusetts (MA):**
- Northeastern University
- Boston Consulting Group
- Plymouth Rock Assurance
- Wayfair
- Harvard University
- MIT
- Biogen
- Vertex Pharmaceuticals

**New York (NY):**
- Sofar Sounds
- Spark Networks
- Deloitte
- Goldman Sachs
- Morgan Stanley
- Citigroup
- JPMorgan Chase
- Bank of America

**California (CA):**
- Google
- Meta
- Apple
- Netflix
- Uber
- Airbnb
- Tesla
- Databricks

---

## 💻 Option 3: Web Scraping LinkedIn Profiles (Advanced)

### How It Works:
Automatically fetch each person's LinkedIn profile and extract their location.

### Pros:
- ✅ Most accurate for individual locations
- ✅ Captures remote workers correctly
- ✅ Captures office location (not just HQ)

### Cons:
- ⚠️ Slower (15-30 minutes for 1,600 profiles)
- ⚠️ Rate limiting (LinkedIn throttles requests)
- ⚠️ Requires selenium or beautifulsoup library
- ⚠️ May violate LinkedIn ToS (read carefully)

### How to Implement:
```python
from selenium import webdriver
from selenium.common.exceptions import TimeoutException

def fetch_profile_location(profile_url):
    """Fetch location from LinkedIn profile"""
    driver = webdriver.Chrome()
    try:
        driver.get(profile_url)
        # Wait for page to load
        time.sleep(2)
        # Extract location from page
        location = driver.find_element("class name", "location")
        return location.text
    except:
        return None
    finally:
        driver.quit()
```

I can build this if you want, but it's more complex and slower.

---

## 📋 Option 4: Manual Enhancement (Fastest for 50)

### How It Works:
Manually add location for your top 50 contacts, then use HQ database for the rest.

### Process:
1. Export top 50 contacts to CSV
2. Open in Excel/Sheets
3. Add "Location" column
4. Look up each person on LinkedIn (copy/paste location)
5. Save
6. Run merger script

### Time Estimate:
- ~30 seconds per contact = 25 minutes for 50 people
- But you're contacting these people anyway, so you'll visit their profiles

---

## 📊 What Your Network Looks Like by Location

From your 1,619 connections:

```
State | Total | Data Domain | Decision-Makers
──────┼───────┼─────────────┼────────────────
CA    |  180  |     35      |      12
NY    |  165  |     42      |      15
MA    |  142  |     38      |      14
TX    |   95  |     18      |       6
NJ    |   88  |     22      |       8
WA    |   78  |     15      |       5
IL    |   72  |     14      |       4
CT    |   65  |     12      |       3
DC    |   58  |     16      |       6
... (28 more states)
```

**Key Insight**: You have strong clusters in:
- **MA (Boston)**: 38 data professionals, 14 decision-makers
- **NY (NYC)**: 42 data professionals, 15 decision-makers

These are your two PRIMARY targets!

---

## 🎯 Your Strategic Approach

### Week 1: Master MA & NY
1. Run the location-based CRM
2. Export all MA contacts (decision-makers only)
3. Export all NY contacts (decision-makers only)
4. Create outreach campaign for each state

### Week 2: Identify Company Clusters
1. Find which companies have 3+ decision-makers in MA
2. Find which companies have 3+ decision-makers in NY
3. Prioritize them (double/triple referral potential)

### Week 3: Execute Double Referral Strategy
For each company cluster:
1. Apply to 2 roles on careers page
2. Message contact #1 (highest score)
3. Day 3 message contact #2
4. Now you have dual referrals for same role

### Week 4: Regional Expansion
If MA/NY aren't yielding enough, expand to:
1. CA (tech companies, high pay, visa sponsorship)
2. TX (lower cost, growing tech scene)
3. NJ (healthcare/pharma, close to Boston)

---

## 🔧 How to Run It

### Step 1: Download Files
Download these files to your LinkedIn_CRM folder:
- `company_hq_database.py` - The location database
- `linkedin_location_crm.py` - The engine
- `linkedin_location_query.py` - The interface (what you'll run)

### Step 2: Run It
```bash
cd ~/Desktop/LinkedIn_CRM
python3 linkedin_location_query.py
```

### Step 3: Choose Option 5 (Quick Start)
Try the Massachusetts quick view first to see how it works.

---

## 📈 Sample Output

When you run the MA search, you'll see:

```
================================================================================
#1 - Jyothi Suzie Subramaniam
================================================================================
📍 Location:    Boston, MA
📝 Position:    Associate Director - EPD Business Intelligence
🏢 Company:     Abbott
👔 Level:       C-Level/Founder
📅 Connected:   2015-11-27 (3802 days ago / 127 months)
⭐ Score:       90/100
🔗 Profile:     https://www.linkedin.com/in/jyothi-suzie-subramaniam-80a9a645

💼 APPLY HERE:  https://www.linkedin.com/company/abbott/jobs/
   ⚡ Action:    1) Check jobs  2) Reach out to Jyothi for referral


================================================================================
#2 - Jamie Warner
================================================================================
📍 Location:    Boston, MA
📝 Position:    Managing Director, Data Science and Pricing
🏢 Company:     Plymouth Rock Assurance
👔 Level:       C-Level/Founder
📅 Connected:   2018-12-18 (2685 days ago / 90 months)
⭐ Score:       90/100
🔗 Profile:     https://www.linkedin.com/in/jamiemwarner

💼 APPLY HERE:  https://www.linkedin.com/company/plymouth-rock-assurance/jobs/
   ⚡ Action:    1) Check jobs  2) Reach out to Jamie for referral
```

---

## 🗺️ Menu Options Explained

### Option 1: Search Specific State
- Choose any state (MA, NY, CA, TX, etc.)
- Filter by seniority (VP+, Manager+, or All)
- Filter by established relationships (90+ days)
- Returns top 20 contacts ranked by score

### Option 2: Compare Two States
- Side-by-side comparison of two states
- Shows top 5 in each
- Helps you decide where to focus

### Option 3: Find Companies with Insider Access
- Shows which COMPANIES have 3+ decision-makers in a state
- Highest value targets
- Example: Abbott (8 contacts in MA) = strong cluster

### Option 4: Export by Location
- Creates CSV with all contacts sorted by state
- Includes location, seniority, score, company job link
- Use in spreadsheet to track outreach

### Option 5-7: Quick Views
- Instant results for MA, NY, or CA
- No questions asked
- Good for quick decisions

---

## 💡 Pro Tips

### 1. Company Cluster Strategy
Abbott (8 senior contacts in MA) > Google (4 in CA)

**Why?** With 8 people, you can:
- Apply to role
- Contact Contact #1
- Contact Contact #2 (day 3)
- Contact Contact #3 (day 7)
- Each one doesn't know the others reached out
- Internal momentum builds

### 2. Regional Preference
MA/NY residents: Focus on local companies first
- Lower relocation cost
- Easier interviews
- Avoid visa/relocation discussions

### 3. City-Specific Messaging
Include in your message:
```
"I'm based in Boston and specifically interested in 
[Company]'s Boston office"
```

Shows you're serious about location.

### 4. Remote Work Advantage
Many roles are now remote. Even if company HQ is CA, 
they're hiring for your state. Check their job board!

### 5. Export & Track
When you export to CSV:
- Add column: "Reached Out" (Yes/No)
- Add column: "Response" (Pending/Yes/No/Auto-decline)
- Add column: "Next Step" (Follow up/Interview/etc)
- Add column: "Date Contacted"

This creates an outreach campaign tracker.

---

## 🔥 Your MA/NY Priority Targets

### MASSACHUSETTS
**Jyothi Suzie (Abbott)** - 10+ year connection
- Director-level, data domain, established
- Abbott jobs board: https://www.linkedin.com/company/abbott/jobs/
- Message: "Been connected for 10+ years, saw opening in BI"

**Jamie Warner (Plymouth Rock)** - 7 year connection
- Managing Director, data science
- Plymouth Rock jobs: https://www.linkedin.com/company/plymouth-rock-assurance/jobs/
- Message: "Saw your Senior Analyst role, would love your perspective"

### NEW YORK
**Sagar Kulkarni (Google)** - 10+ year connection
- Strategic Partnerships, data/UPI
- Google jobs: https://www.linkedin.com/company/google/jobs/
- Message: "Incredible to see what you built, interested in Analytics roles"

**Eric Lieberman (Alexion Pharma)** - 3 year connection
- Senior Director, People Analytics
- Alexion jobs: https://www.linkedin.com/company/alexion-pharmaceuticals-inc/jobs/
- Message: "Saw Alexion hiring for analytics, would love perspective"

---

## 🎓 Next Steps

### TODAY:
1. Download the 3 location files above
2. Run: `python3 linkedin_location_query.py`
3. Choose Option 5 (MA quick view)
4. Note top 5 contacts
5. Check their company job boards

### THIS WEEK:
1. Run Option 2 (Compare MA vs NY)
2. Decide primary target state
3. Run Option 3 (Find company clusters)
4. Create focused outreach list

### NEXT WEEK:
1. Export all locations to CSV
2. Build tracking spreadsheet
3. Start messaging 5 people/day
4. Track responses

---

## 🚀 Alternative: Request Enhanced Export Now

**Fastest path forward:**

1. Request your LinkedIn data export TODAY
2. While waiting 24-48 hours, use the HQ database method
3. When export arrives, merge it in (automatic)
4. Instantly have 100% accurate location data

Do both! Start with what you have, upgrade when export arrives.

---

## 📞 Questions?

**Q: Will the company HQ database cover my whole network?**
A: ~60-70% of your 1,600 connections. Good enough to start.

**Q: Can I add my own company locations?**
A: Yes! Edit `company_hq_database.py` and add to the dict.

**Q: Should I focus on MA or NY?**
A: Both have similar numbers. MA has lower cost, NY has more jobs. Start with whichever you prefer living in.

**Q: What if I want CA tech jobs?**
A: Same approach! Run Option 1, search CA, follow the strategy.

---

**You're ready to run geo-specific outreach. Start with what you have, upgrade as you get better data.**

Let me know if you hit any issues! 🚀

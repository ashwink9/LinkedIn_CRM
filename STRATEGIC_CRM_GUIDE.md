# Strategic LinkedIn CRM - Complete Guide

## 🎯 What's Different in This Version?

This is the **POWER USER** version focused on strategic job search:

### Key Improvements:
1. ✅ **Targets Senior Decision-Makers** - VP/Director+ who can hire or refer you
2. ✅ **Prioritizes Established Relationships** - Longer connections score higher (2+ years is gold)
3. ✅ **Auto-Generates Company Job Links** - Direct access to apply on company job boards
4. ✅ **Smart Scoring** - Seniority (40pts) + Relationship Age (30pts) + Domain Match (20pts) + Activity (10pts)
5. ✅ **Action-Oriented** - Who to message → Where to apply → What to say

---

## 📊 Your Network Intelligence

From your 1,619 connections:

- **325 Data Domain Professionals** (your target market)
- **98 Senior Decision-Makers** (VP/Director/Manager+ in data)
- **1,548 Established Relationships** (6+ months old)
- **437 C-Level/Founders** (highest hiring authority)
- **57 VP/Directors** (hiring managers)
- **405 Managers/Leads** (referral power + hiring input)

**Strategic Insight**: You have ~100 people who can DIRECTLY help with your job search

---

## 🚀 Installation & Setup

### Step 1: Download Files

Download these files to your `LinkedIn_CRM` folder:
- `linkedin_strategic_crm.py` - The brain (scoring engine)
- `linkedin_strategic_query.py` - The interface (what you'll run)
- `linkedin_connections.csv` - Your data
- `invitations_clean.csv` - Your data

### Step 2: Run It

```bash
cd ~/Desktop/LinkedIn_CRM
python3 linkedin_strategic_query.py
```

---

## 🎮 How to Use - Complete Walkthrough

### **Option 1: Top Decision-Makers (VP/Director+)**

**What it does:**
- Finds VP/Directors in data/analytics/engineering
- Filters for 90+ day connections (established)
- Ranks by seniority + relationship age
- Shows company job board links

**Who you get:**
- Eric Lieberman, PhD - Senior Director, People Analytics at Alexion (3+ years connection)
- Stephen Lin - VP Data & Analytics at Spark Networks (4+ years)
- Jamie Warner - Managing Director at Plymouth Rock (7+ years!)

**Strategy:**
1. Check their company jobs board FIRST
2. Find a specific role that fits
3. Message them: "I saw [specific role] and would love your perspective"
4. Mention shared connection history: "We've been connected for X years"

**Sample Message** (auto-generated for you):
```
Hi Jamie,

I hope you've been well! We've been connected for 89 months now and I've 
followed your work at Plymouth Rock with great interest.

I'm currently exploring senior data analytics opportunities, and I noticed 
Plymouth Rock has a Senior Marketing Data Analyst role open. Given your 
leadership as Managing Director, Data Science and Pricing, I wanted to 
reach out directly.

Would you be open to a brief conversation about the team's work and how 
I might contribute?

Best regards,
Ashwin
```

---

### **Option 2: HR & Recruiting Contacts**

**What it does:**
- Finds all HR/recruiting professionals
- Scores by relationship age + activity
- Auto-generates job board links

**Why this matters:**
- They schedule interviews
- They know open requisitions before they're posted
- Direct line to hiring managers

**Strategy:**
1. Lead with your value prop (9 years, specific skills)
2. Ask about current openings
3. Attach resume in FIRST message
4. Follow up in 3 days if no response

---

### **Option 3: Senior Managers (Referral Power)**

**What it does:**
- Finds Managers/Leads in data domain
- Filters for 6+ month relationships
- Scores by domain match + seniority

**Why managers?**
- Most companies have employee referral bonuses ($1K-$5K)
- Managers are measured on team growth (they WANT to hire)
- Less executive pressure than VP/Directors

**Strategy:**
1. Ask about their team first (show interest)
2. Mention specific skills they might need
3. Request referral, not job advice
4. Apply on careers page → Tell them you applied

---

### **Option 4: Companies with Insider Access ⭐ MOST POWERFUL**

**What it does:**
- Groups your network by company
- Shows where you have MULTIPLE senior contacts
- Ranks by # of senior insiders + relationship age

**Example Output:**
```
1. Abbott
   ├─ Senior Contacts: 8 (VP/Director/Manager level)
   ├─ Avg Relationship: 2,100 days (5.8 years)
   ├─ Highest Level: VP/Director
   └─ Jobs Board: https://www.linkedin.com/company/abbott/jobs/

YOUR CONTACTS AT ABBOTT:
1. Jyothi Suzie - Associate Director, EPD BI (10 years connection)
2. Kevin Smith - Senior Manager, Analytics (7 years)
3. Maria Garcia - Director, Data Engineering (5 years)
```

**The Power Play:**
1. Apply on Abbott careers page to 2-3 roles
2. Message contact #1: "I applied to [role]. Would love your perspective as someone who knows the team."
3. Message contact #2 next day: "I'm in conversation with [contact #1] about opportunities. Would you be open to chatting as well?"
4. You now have 2 referrals for the same role = interview guaranteed

---

### **Option 5: Long-Term Connections (2+ Years)**

**What it does:**
- Filters for 730+ day connections
- Finds data domain seniors
- Ranks by total relationship age

**Why this matters:**
- 2+ year connections have 3x higher response rate
- They remember you (or feel like they should)
- Reactivating dormant connections is easier than cold outreach

**Strategy:**
1. Reference when you connected: "Can you believe it's been 3 years?"
2. Give them an update: "Since we connected, I've [achievement]"
3. Make it easy: "I'm exploring [specific thing]. Do you know anyone at [company]?"

---

### **Option 6: Custom Search (Advanced)**

Build your own filters:
- Seniority: VP+ only, Manager+, or All
- Connection Age: 2+ years, 1+ year, 6+ months, 3+ months
- Domain: Data only or All
- Results: 1-50

**Use Cases:**
- "VP+ only at healthcare companies with 1+ year connection" → Senior healthcare referrals
- "All levels, 3+ months, data domain" → Recent warm connections
- "Manager+, 2+ years, any domain" → Strongest overall relationships

---

### **Option 7: Export Top 50 to CSV**

Creates `strategic_contacts_export.csv` with:
- Full name, position, company
- Seniority level
- Connection age
- Strategic score
- LinkedIn profile URL
- Company jobs URL

**How to use the export:**
1. Open in Excel/Sheets
2. Sort by company (find clusters)
3. Add column: "Reached Out" (Yes/No)
4. Add column: "Response" (Pending/Positive/No)
5. Track your outreach campaign

---

## 📈 Strategic Score Breakdown

**Total: 100 points**

### Seniority (40 points) - HIGHEST WEIGHT
- C-Level/Founder: 40
- VP/Director: 35
- HR/Recruiting: 30 (direct hiring power)
- Manager/Lead: 25
- Senior: 15
- Mid-Level: 10

### Relationship Age (30 points) - NEW PRIORITY
- 2+ years: 30 points (GOLD - use these first)
- 1-2 years: 25 points
- 6-12 months: 20 points
- 3-6 months: 15 points
- < 3 months: 10 points

**Why this matters:**
Old system prioritized RECENT connections. New system prioritizes ESTABLISHED relationships. Someone you connected with 5 years ago is MORE likely to help than someone from 2 weeks ago.

### Data Domain Match (20 points)
- In data/analytics/engineering: 20
- Outside domain: 0

### Activity Signals (10 points)
- Has email: +5
- Sent YOU connection request: +5

---

## 🎯 Recommended Workflow

### Week 1: Map Your Insider Network
1. Run Option 4 (Companies with Insider Access)
2. Export top 15 companies
3. Cross-reference with companies hiring on LinkedIn/Indeed/Glassdoor
4. Identify 3-5 target companies where you have 2+ senior contacts

### Week 2: Execute Referral Campaign
1. For each target company:
   - Apply to 2 specific roles on their careers page
   - Message contact #1 (highest scorer) asking for referral
   - Wait 3 days
   - Message contact #2 with update ("In conversation with [name]")
   - Now you have double referral pressure

### Week 3: Activate Long-Term Connections
1. Run Option 5 (2+ year connections)
2. Message top 10 with personalized reconnection
3. Don't ask for job - ask for INTRODUCTION
4. "Do you know anyone at [target company]?"

### Week 4: HR Direct Outreach
1. Run Option 2 (HR contacts)
2. Send professional intro with resume attached
3. Ask about current/upcoming openings
4. Follow up if no response in 5 days

---

## 💡 Pro Tips

### 1. Company Jobs URL Strategy
When you see: `https://www.linkedin.com/company/abbott/jobs/`

**Do this:**
- Open the link
- Filter by: Location (Boston/NYC), Department (Engineering/Analytics)
- Apply to 2-3 roles
- Copy role URLs
- Message contact: "I applied to [Role Title] - would love your perspective"

### 2. Reference Relationship Age
Instead of: "I'm looking for a job"
Say: "We've been connected for 4 years now - I've really enjoyed following your work at [company]"

### 3. The Double Referral Play
If you have 2+ contacts at a company:
1. Message Contact A on Monday
2. Message Contact B on Thursday
3. Tell Contact B you're talking to Contact A
4. Internal referral + external validation = interview

### 4. H1B Sponsor Strategy
Before reaching out:
1. Check MyVisaJobs for sponsor history
2. Only pursue companies with 5+ H1B approvals/year
3. Don't mention visa in initial message
4. Bring it up in final round or offer stage

### 5. Track Everything
Create a spreadsheet:
```
Date | Contact Name | Company | Message Sent | Response | Next Step
```

Without tracking, you'll lose momentum.

---

## 🔥 Hot Targets from Your Network

Based on the scoring, here are your TOP opportunities:

### Tier 1: Immediate Action (Score 90-95)
1. **Pranay Nagrath** - AI Lead at REI Systems (11+ years connection!) 
   - Jobs: https://www.linkedin.com/company/rei-systems/jobs/
   
2. **Jamie Warner** - Managing Director at Plymouth Rock (7+ years)
   - Jobs: https://www.linkedin.com/company/plymouth-rock-assurance/jobs/
   - NOTE: You already targeted their Senior Marketing Data Analyst role!

3. **Eric Lieberman** - Senior Director at Alexion Pharma (3+ years)
   - Jobs: https://www.linkedin.com/company/alexion-pharmaceuticals-inc/jobs/

### Tier 2: Strong Clusters
**Abbott** - 8 senior contacts, 5+ year avg relationship
- Your longest-standing insider network
- Healthcare + data = visa sponsorship likely
- Apply to 3 roles, activate 2 referrals

**Google** - 17 total connections, 4 senior
- Mix of engineers and data scientists
- Referral bonus program is aggressive
- Target: Data Analyst, Analytics Engineer roles

---

## 🚨 Common Mistakes to Avoid

### ❌ DON'T:
- Mass message 20 people in one day
- Ask for job without checking if they're hiring
- Lead with "I need a job"
- Ignore the company jobs URL (apply BEFORE messaging)
- Mention H1B in first message

### ✅ DO:
- Message 3-5 per day max
- Check their company careers page first
- Lead with specific role interest
- Apply → Then ask for referral
- Save visa discussion for offer stage

---

## 📞 Next Steps - What To Do RIGHT NOW

### Action Plan for Today:

1. **Run the tool**
   ```bash
   python3 linkedin_strategic_query.py
   ```

2. **Choose Option 4** (Companies with Insider Access)
   - Note top 5 companies
   - Open each company jobs URL
   - Find 1 role that fits at each

3. **Choose Option 1** (Top Decision-Makers)
   - Export top 10 to a notes doc
   - Draft personalized messages for top 3
   - **SEND THEM TODAY**

4. **Set Calendar Reminders**
   - Day 3: Follow up with contacts who haven't responded
   - Day 7: Run Option 5 (Long-term connections)
   - Day 14: Check application statuses

### This Week's Goal:
- 5 messages sent to senior contacts
- 10 job applications submitted
- 3 responses received
- 1 referral secured

---

## 🎓 When to Upgrade to Claude Code

Once you're comfortable with this system, Claude Code can:
- Auto-run weekly analysis of new connections
- Track message history and responses
- Integrate with your job application tracker
- Alert you when target companies post new jobs
- Auto-generate personalized messages at scale

But master this terminal version first - it teaches you the strategy.

---

## 💪 You're Ready

You now have:
- ✅ 98 senior decision-makers identified
- ✅ Direct job board links for each
- ✅ Personalized message templates
- ✅ Strategic workflow
- ✅ Data-driven targeting

**The difference between you and other candidates:**
They apply cold. You apply WITH insider referrals.

**Your advantage:**
11-year connection at REI Systems. 7-year connection at Plymouth Rock. 8 insiders at Abbott.

**Your next move:**
Run Option 1. Message the top 3. Today.

🚀 Let's get you that offer.

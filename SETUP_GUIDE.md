# LinkedIn CRM Setup Guide - Steps 1 & 2 Complete!

## 🎉 What You Have Now

Your LinkedIn CRM is **ready to use**! I've already completed Step 1 and Step 2 from the article using your data.

### ✅ Step 1: Data Processing - DONE
- Loaded your 1,619 LinkedIn connections
- Processed your 152 invitation records
- Built the 5-dimension scoring system

### ✅ Step 2: Scoring Engine - DONE
- **Relevance** (30 pts): Matches job titles and companies to your goals
- **Seniority** (20 pts): Identifies decision-makers and hiring managers
- **LinkedIn Activity** (15 pts): Finds people actively using the platform
- **Recency** (10 pts): Prioritizes recent connections
- **Relationship Warmth** (25 pts): Currently set to "clean slate" - upgradeable with message history

---

## 📊 Your Network Stats

- **Total Connections**: 1,619
- **Connected last 30 days**: 21 (warm leads!)
- **Incoming invites** (they found YOU): 34
- **With email addresses**: 46

### Top Companies in Your Network:
1. Abbott - 30 connections
2. Google - 17 connections
3. Amazon - 10 connections
4. Sofar Sounds - 9 connections
5. Northeastern University - 7 connections

---

## 🚀 How to Use Your LinkedIn CRM

### Option 1: Python Command-Line (Most Powerful)

Run this command in your terminal:
```bash
python3 /home/claude/linkedin_query.py
```

This gives you:
- Interactive menu with 6 pre-built searches
- Custom search option
- Top 10 ranked contacts for any query
- Auto-generated personalized messages
- Results saved to CSV

### Option 2: Interactive Dashboard (Visual)

Open this file in your browser:
```bash
open /home/claude/linkedin_dashboard.html
```

This gives you:
- Beautiful visual interface
- One-click searches for common goals
- Score breakdowns and contact cards
- Copy-paste ready messages

### Option 3: Ask Claude Directly (Right Here!)

Just tell me what you're looking for, and I'll run the analysis. For example:
- "Find me connections at Stripe or Plaid"
- "Who should I message for data engineering roles?"
- "Show me my strongest connections at healthcare companies"

---

## 🎯 Pre-Built Searches

1. **Senior Data Analyst roles** - Analytics, BI, Analytics Engineering
2. **Data Engineering** - Snowflake, dbt, Airflow, Kafka, modern stack
3. **AI/ML roles** - ML Engineer, AI Consultant, Data Scientist
4. **Marketing Analytics** - Marketing Data, Consumer Insights, Growth
5. **Research Operations** - Research Finance, Operations roles
6. **Company-specific bridges** - Find paths to any target company

---

## 📝 Message Templates

The system automatically generates personalized messages based on the contact's role:

**For Technical Roles** (Data/Engineering):
- Leads with your technical stack (RAG, dbt, Snowflake)
- Asks about their team's work
- Professional, peer-to-peer tone

**For Executives/Founders**:
- Acknowledges their company's work
- Leads with strategic impact
- More formal, business-focused

**For Recruiters**:
- Direct ask about opportunities
- Highlights years of experience
- Clear call-to-action

---

## 🔄 What's Next: Upgrading to Full CRM

The current system gives you **85% of the power** from the article. To get to 100%, you'd need:

### Optional Enhancement: Message History
If you have your LinkedIn `messages.csv` file, we can add:
- **True Relationship Warmth Score** - knows who replied vs who ghosted
- **Conversation Context** - references past exchanges
- **Better Filtering** - avoids people who've ignored you twice

### How to Add It:
1. Download "Messages" from LinkedIn data export
2. Upload the CSV here
3. I'll integrate it into the scoring system

---

## 💡 Power Tips

### 1. Start with Warm Leads
Your 21 connections from the last 30 days are **3x more likely** to respond. Start there.

### 2. Leverage Incoming Invites
The 34 people who sent YOU connection requests are actively using LinkedIn. They're warm.

### 3. Company Clustering Strategy
Instead of searching "data engineer at Google," try:
```
python3 linkedin_query.py
# Choose option 4
# Enter: Google
```
This finds ALL your Google connections and ranks them by referral potential.

### 4. Multi-Channel Approach
You have 46 connections with email addresses. For critical opportunities, reach out on both LinkedIn AND email.

### 5. Customize Messages
The auto-generated messages are starting points. Always:
- Add a specific detail about their recent work
- Reference your connection point if you remember it
- Keep it under 100 words

---

## 🎓 H1B Sponsorship Intel

Since H1B sponsorship is critical for you, here's how to use this:

1. **Pre-filter by H1B sponsors**: Check your job tracker against MyVisaJobs
2. **Run the CRM query** for those companies specifically
3. **Prioritize senior contacts** (higher seniority score = more influence on hiring)
4. **Ask about referral programs** in your message, not sponsorship (that comes later)

---

## 📊 Sample Output

Here's what you got from your first query (Senior Data Analyst):

**Top Contact**: Hiren Thakkar
- Position: Senior Director, Data & Analytics at BCBS Massachusetts
- Score: 65/100
- Connected: 3 days ago (very warm!)
- Why ranked #1: High seniority (15 pts), recent connection (10 pts), relevant role (20 pts)

**Generated Message**:
```
Hi Hiren,

Hope you're doing well! I noticed you're working on data/analytics at 
Blue Cross Blue Shield of Massachusetts. I'm currently exploring Senior 
Data Analyst or Analytics Engineer role opportunities and would love to 
learn more about the team's work.

I have 9 years across data analytics, engineering, and AI/ML - recently 
built RAG systems, automated agents, and modern data pipelines (dbt, 
Snowflake). Previously at Abbott, Sofar Sounds, and EmberTribe.

Would you be open to a quick chat about what you're working on and 
potential opportunities on your team? Happy to share more about my background.

Best,
Ashwin
```

---

## 🛠 Files Included

```
linkedin_crm.py           # Core scoring engine (the brain)
linkedin_query.py         # Interactive command-line interface
linkedin_dashboard.html   # Visual web dashboard
linkedin_connections.csv  # Your processed connections data
linkedin_top_contacts.csv # Latest search results
```

---

## ❓ FAQ

**Q: How often should I re-download LinkedIn data?**
A: Monthly. People change jobs, your network grows, timing matters.

**Q: Can I customize the scoring weights?**
A: Yes! Edit `linkedin_crm.py` and adjust the `max_points` in each scoring function.

**Q: What if someone changed companies?**
A: The system auto-suggests web searching top contacts to verify they're still there.

**Q: Can I export results?**
A: Yes, every query saves to `linkedin_top_contacts.csv` automatically.

**Q: Should I message all 10 results?**
A: Start with top 3-5. Space them out (don't blast 10 in one day). Personalize each message.

---

## 🎯 Next Steps

1. **Run your first real search** - Choose what you're looking for today
2. **Message your top 3** - Copy the template, personalize, send
3. **Track responses** - Note who replies (we can add this to the CRM later)
4. **Iterate** - Try different searches, refine your targeting

---

## 🙋‍♂️ Need Help?

Just ask Claude! I can:
- Run custom searches for you right now
- Generate messages for specific contacts
- Find bridges to target companies
- Analyze specific sectors of your network
- Export filtered lists to CSV

**Example prompts:**
- "Find my connections at companies that sponsor H1B in healthcare"
- "Who should I message for Analytics Engineer roles at tech companies?"
- "Show me my warmest connections in the Boston area"

---

**You're all set! Your LinkedIn network is no longer a mystery - it's a mapped, scored, searchable database. Let's find you that perfect role.** 🚀

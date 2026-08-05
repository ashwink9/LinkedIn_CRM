#!/usr/bin/env python3
"""
Employer Targeting Engine — CLI

A small set of commands on purpose (you asked for a short, testable list):

  TRACK A — apply now (H1B-sponsor gated):
  python cli.py shortlist [--type Startup|SME|MNC] [--location Boston]
                          [--all] [--n 15] [--export]
  python cli.py coverage                      # which companies to focus on
  python cli.py comp-research "<company>"     # H1B go/no-go for one company
  python cli.py swot "<company>"              # SWOT + startup/SME/MNC differentiator

  FILTER — slice all 1,619 connections any way (start here):
  python cli.py query --country US --stage "Seed,Series A,Series B"
  python cli.py query --likely-startup --title founder --not-contacted
  python cli.py query --company-type Startup,SME --region MA --has-email --export
  python cli.py query --help-filters         # full list of filters

  TRACK B — opportunity / be-in-the-DMs (sponsorship ignored, startup-first):
  python cli.py insiders [--region MA|NY] [--n 25]   # people to DM now
  python cli.py connectors [--n 25]                  # gateways into startups
  python cli.py targets [--n 30]                     # startup/SME footholds

  HELPERS:
  python cli.py message "<name or url fragment>"     # copy-paste outreach message
  python cli.py signals                              # hiring-signal + funding playbook

  python cli.py menu                          # interactive menu (no flags needed)

Run with no arguments to get the menu.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import ingest
import scoring
import shortlist as sl
import comp_research
import swot
import opportunity as opp
import messaging
import reference
import query_engine
import h1b_db


def _scored_df():
    return scoring.score_dataframe(ingest.load())


def cmd_shortlist(args):
    opts = _parse(args)
    df = sl.build(
        only_sponsors=not opts.get("all", False),
        company_type=opts.get("type"),
        location=opts.get("location"),
        top_n=int(opts.get("n", 15)),
    )
    title = "YOUR SHORTLIST"
    if opts.get("type"):
        title += f" — {opts['type']} only"
    if opts.get("location"):
        title += f" — {opts['location']}"
    sl.show(df, top_n=int(opts.get("n", 15)), title=title)
    if opts.get("export"):
        sl.export(df)


def cmd_coverage(args):
    sl.coverage_by_company(_scored_df())


def cmd_comp_research(args):
    if not args:
        print('Usage: python cli.py comp-research "Company Name"'); return
    comp_research.run(" ".join(args), df=_scored_df())


def cmd_swot(args):
    if not args:
        print('Usage: python cli.py swot "Company Name"'); return
    swot.run(" ".join(args), df=_scored_df())


def cmd_insiders(args):
    opts = _parse(args)
    df = ingest.load()
    region = opts.get("region")
    res = opp.insiders(df, region=region, top_n=int(opts.get("n", 25)))
    opp.show_insiders(res, top_n=int(opts.get("n", 25)))


def cmd_connectors(args):
    opts = _parse(args)
    res = opp.connectors(ingest.load(), top_n=int(opts.get("n", 25)))
    opp.show_connectors(res, top_n=int(opts.get("n", 25)))


def cmd_targets(args):
    opts = _parse(args)
    res = opp.targets(ingest.load(), top_n=int(opts.get("n", 30)))
    opp.show_targets(res, top_n=int(opts.get("n", 30)))


def cmd_query(args):
    if "--help-filters" in args or "--help" in args:
        print(query_engine.__doc__); return
    query_engine.run(_parse(args))


def cmd_message(args):
    if not args:
        print('Usage: python cli.py message "Last Name or linkedin-url-fragment"'); return
    messaging.find_and_generate(" ".join(args))


def cmd_signals(args):
    reference.show()


def cmd_menu(args):
    raw = ingest.load()
    df = scoring.score_dataframe(raw)
    while True:
        print("\n" + "=" * 64)
        print("  EMPLOYER TARGETING ENGINE")
        if not h1b_db.using_official_data():
            print("  (using seed H1B estimates — see README to load real data)")
        print("=" * 64)
        print("  FILTER — slice all 1,619 connections (start here)")
        print("    f. Custom filter — enter query flags")
        print("    s. Preset: likely startups, founders, not contacted")
        print("  TRACK A — apply now (H1B-sponsor gated)")
        print("    1. Shortlist — top contacts")
        print("    2. Shortlist — Startups only")
        print("    3. Company coverage (where to focus)")
        print("    4. Comp-research a company (H1B go/no-go)")
        print("    5. SWOT a company")
        print("  TRACK B — opportunity / be-in-the-DMs (startup-first)")
        print("    6. Insiders to DM (MA/NY + remote)")
        print("    7. Insiders — MA only")
        print("    8. Connectors (gateways into startups)")
        print("    9. Target companies (startup/SME footholds)")
        print("  HELPERS")
        print("   10. Draft an outreach message for a contact")
        print("   11. Hiring-signal + funding playbook")
        print("   12. Exit")
        c = input("\n  Choose 1-12 (or f/s): ").strip().lower()
        if c == "f":
            flags = input("  Filter flags (e.g. --likely-startup --title founder): ").strip()
            query_engine.run(_parse(flags.split()), df=raw.copy())
        elif c == "s":
            query_engine.run(_parse(["--likely-startup", "--title", "founder",
                                     "--not-contacted", "--n", "25"]), df=raw.copy())
        elif c == "1":
            sl.show(sl.build(df=df.copy(), top_n=15))
        elif c == "2":
            sl.show(sl.build(df=df.copy(), company_type="Startup", top_n=15),
                    title="STARTUPS ONLY")
        elif c == "3":
            sl.coverage_by_company(df)
        elif c == "4":
            comp_research.run(input("  Company: ").strip(), df=df)
        elif c == "5":
            swot.run(input("  Company: ").strip(), df=df)
        elif c == "6":
            opp.show_insiders(opp.insiders(raw.copy(), top_n=25))
        elif c == "7":
            opp.show_insiders(opp.insiders(raw.copy(), region="MA", top_n=25))
        elif c == "8":
            opp.show_connectors(opp.connectors(raw.copy(), top_n=25))
        elif c == "9":
            opp.show_targets(opp.targets(raw.copy(), top_n=30))
        elif c == "10":
            messaging.find_and_generate(input("  Name or LinkedIn URL fragment: ").strip(), df=raw)
        elif c == "11":
            reference.show()
        elif c == "12":
            print("  Good luck — go close that gap. 🎯\n"); break
        else:
            print("  Invalid choice.")


_BOOL_FLAGS = {"all", "likely-startup", "has-email", "not-contacted"}


def _parse(args):
    """Tiny flag parser: --key value, bare --flag booleans, optional --export name."""
    opts = {}
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith("--"):
            key = a[2:]
            nxt = args[i + 1] if i + 1 < len(args) else None
            if key in _BOOL_FLAGS:
                opts[key] = True
                i += 1
            elif key == "export":
                # optional filename: --export  OR  --export myfile.csv
                if nxt is not None and not nxt.startswith("--"):
                    opts[key] = nxt; i += 2
                else:
                    opts[key] = True; i += 1
            else:
                opts[key] = nxt if nxt is not None else True
                i += 2
        else:
            i += 1
    return opts


COMMANDS = {
    "shortlist": cmd_shortlist,
    "coverage": cmd_coverage,
    "comp-research": cmd_comp_research,
    "swot": cmd_swot,
    "query": cmd_query,
    "insiders": cmd_insiders,
    "connectors": cmd_connectors,
    "targets": cmd_targets,
    "message": cmd_message,
    "signals": cmd_signals,
    "menu": cmd_menu,
}


def main():
    if len(sys.argv) < 2:
        cmd_menu([]); return
    cmd = sys.argv[1].lower()
    if cmd in ("-h", "--help", "help"):
        print(__doc__); return
    fn = COMMANDS.get(cmd)
    if fn is None:
        print(f"Unknown command: {cmd}\n"); print(__doc__); return
    fn(sys.argv[2:])


if __name__ == "__main__":
    main()

from src.web_scraper import WikipediaFootballScraper
from src.data_processor import DataProcessor

print("=" * 60)
print("Fetching and Saving 2026 World Cup Teams")
print("=" * 60)

# Initialize scraper and processor
scraper = WikipediaFootballScraper()
processor = DataProcessor()

# Step 1: Get all teams
print("\n1. Fetching all 2026 World Cup teams...")
teams = scraper.get_2026_world_cup_teams()

if teams:
    print(f"✓ Got {len(teams)} teams!")
    
    # Step 2: Save to CSV
    print("\n2. Saving teams to CSV...")
    processor.save_teams_to_csv(teams)
    
    # Step 3: Save to JSON
    print("\n3. Saving teams to JSON...")
    processor.save_teams_to_json(teams)
    
    # Step 4: Create summary report
    print("\n4. Creating summary report...")
    processor.create_summary_report(teams)
    
    # Step 5: Show confederation breakdown
    print("\n5. Teams by Confederation:")
    conf_dict = processor.get_teams_by_confederation(teams)
    for conf in sorted(conf_dict.keys()):
        print(f"\n  {conf} ({len(conf_dict[conf])} teams):")
        for team in sorted(conf_dict[conf]):
            print(f"    - {team}")
    
    print("\n" + "=" * 60)
    print("✓ All data saved successfully!")
    print("=" * 60)
else:
    print("✗ Failed to fetch teams")
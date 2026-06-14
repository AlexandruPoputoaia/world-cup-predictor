from src.web_scraper import WikipediaFootballScraper
from src.data_processor import DataProcessor
from src.feature_engineering import FeatureEngineer
import json
import time

print("=" * 60)
print("Collecting Team Rankings and Recent Form")
print("=" * 60)

# Initialize
scraper = WikipediaFootballScraper()
processor = DataProcessor()
engineer = FeatureEngineer()

# Step 1: Get all teams
print("\n1. Getting all 32 World Cup teams...")
teams = scraper.get_2026_world_cup_teams()
print(f"✓ Got {len(teams)} teams")

# Step 2: Collect ranking and form data
print("\n2. Collecting FIFA rankings and recent matches...")
print("   (This will take ~2 minutes due to rate limiting)")

enriched_teams = []

for i, team in enumerate(teams, 1):
    team_name = team['name']
    print(f"   [{i}/{len(teams)}] Processing {team_name}...", end=" ", flush=True)
    
    try:
        # Get FIFA ranking
        ranking_info = scraper.get_team_fifa_ranking(team_name)
        
        # Get recent matches
        matches = scraper.get_recent_matches(team_name, limit=10)
        
        # Enrich data
        enriched_team = engineer.enrich_team_data(team, ranking_info, matches)
        enriched_teams.append(enriched_team)
        
        print(f"✓ (Rank: {enriched_team.get('fifa_ranking', 'N/A')}, Strength: {enriched_team.get('overall_strength', 'N/A')})")
    
    except Exception as e:
        print(f"✗ Error: {e}")
        enriched_teams.append(team)  # Add base team data
    
    # Rate limiting
    time.sleep(2)

# Step 3: Save enriched data
print("\n3. Saving enriched team data...")

# Save as JSON
enriched_file = processor.save_teams_to_json(enriched_teams, filename="teams_enriched.json")

# Save summary to text
summary_file = processor.create_summary_report(enriched_teams, filename="wc2026_detailed_summary.txt")

# Step 4: Create rankings table
print("\n4. Creating rankings table...")

rankings_file = f"{processor.processed_dir}/team_rankings_and_strength.txt"
try:
    with open(rankings_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("2026 FIFA WORLD CUP - TEAM RANKINGS AND STRENGTH\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"{'Rank':<6} {'Team':<20} {'FIFA Rank':<12} {'Form':<8} {'Momentum':<10} {'Strength':<10}\n")
        f.write("-" * 80 + "\n")
        
        # Sort by overall strength
        sorted_teams = sorted(enriched_teams, key=lambda x: x.get('overall_strength', 50), reverse=True)
        
        for i, team in enumerate(sorted_teams, 1):
            name = team.get('name', 'Unknown')[:18]
            fifa_rank = str(team.get('fifa_ranking', 'N/A'))[:11]
            form = str(team.get('form_score', 'N/A'))[:7]
            momentum = str(team.get('momentum_score', 'N/A'))[:9]
            strength = str(team.get('overall_strength', 'N/A'))[:9]
            
            f.write(f"{i:<6} {name:<20} {fifa_rank:<12} {form:<8} {momentum:<10} {strength:<10}\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("LEGEND:\n")
        f.write("- Form Score: Based on W/D/L from last 10 matches (0-100)\n")
        f.write("- Momentum: Recent performance from last 5 matches (0-100)\n")
        f.write("- Strength: Overall team strength (0-100)\n")
        f.write("=" * 80 + "\n")
    
    print(f"✓ Created rankings table: {rankings_file}")
except Exception as e:
    print(f"✗ Error creating rankings: {e}")

print("\n" + "=" * 60)
print("✓ Data collection complete!")
print("=" * 60)
print(f"\nFiles saved:")
print(f"  - data/raw/teams_enriched.json")
print(f"  - data/processed/wc2026_detailed_summary.txt")
print(f"  - data/processed/team_rankings_and_strength.txt")
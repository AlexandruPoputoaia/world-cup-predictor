import csv
import json
import os
from typing import List, Dict
from datetime import datetime

class DataProcessor:
    def __init__(self, data_dir: str = "data"):
        """Initialize the data processor"""
        self.data_dir = data_dir
        self.raw_dir = os.path.join(data_dir, "raw")
        self.processed_dir = os.path.join(data_dir, "processed")
        
        # Create directories if they don't exist
        os.makedirs(self.raw_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)
    
    def save_teams_to_csv(self, teams: List[Dict], filename: str = "teams.csv"):
        """Save team data to CSV file"""
        filepath = os.path.join(self.raw_dir, filename)
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                if teams:
                    fieldnames = teams[0].keys()
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(teams)
            
            print(f"✓ Saved {len(teams)} teams to {filepath}")
            return True
        except Exception as e:
            print(f"✗ Error saving teams: {e}")
            return False
    
    def save_teams_to_json(self, teams: List[Dict], filename: str = "teams.json"):
        """Save team data to JSON file"""
        filepath = os.path.join(self.raw_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(teams, f, indent=2, ensure_ascii=False)
            
            print(f"✓ Saved {len(teams)} teams to {filepath}")
            return True
        except Exception as e:
            print(f"✗ Error saving teams: {e}")
            return False
    
    def save_team_details(self, team_name: str, team_info: Dict, filename: str = None):
        """Save detailed information for a single team"""
        if not filename:
            filename = f"{team_name.lower().replace(' ', '_')}_details.json"
        
        filepath = os.path.join(self.processed_dir, filename)
        
        try:
            # Add timestamp
            team_info['scraped_at'] = datetime.now().isoformat()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(team_info, f, indent=2, ensure_ascii=False)
            
            print(f"✓ Saved details for {team_name}")
            return True
        except Exception as e:
            print(f"✗ Error saving team details: {e}")
            return False
    
    def create_summary_report(self, teams: List[Dict], filename: str = "wc2026_summary.txt"):
        """Create a text summary report of all teams"""
        filepath = os.path.join(self.processed_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("2026 FIFA WORLD CUP - TEAM SUMMARY\n")
                f.write("=" * 60 + "\n\n")
                
                # Group teams by confederation
                confederations = {}
                for team in teams:
                    conf = team.get('confederation', 'Unknown')
                    if conf not in confederations:
                        confederations[conf] = []
                    confederations[conf].append(team['name'])
                
                # Write summary
                f.write(f"Total Teams: {len(teams)}\n\n")
                
                for conf in sorted(confederations.keys()):
                    teams_in_conf = confederations[conf]
                    f.write(f"{conf}: {len(teams_in_conf)} teams\n")
                    for team in sorted(teams_in_conf):
                        f.write(f"  - {team}\n")
                    f.write("\n")
            
            print(f"✓ Created summary report: {filepath}")
            return True
        except Exception as e:
            print(f"✗ Error creating summary: {e}")
            return False
    
    def load_teams_from_csv(self, filename: str = "teams.csv") -> List[Dict]:
        """Load team data from CSV file"""
        filepath = os.path.join(self.raw_dir, filename)
        
        try:
            teams = []
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                teams = list(reader)
            
            print(f"✓ Loaded {len(teams)} teams from {filepath}")
            return teams
        except Exception as e:
            print(f"✗ Error loading teams: {e}")
            return []
    
    def load_teams_from_json(self, filename: str = "teams.json") -> List[Dict]:
        """Load team data from JSON file"""
        filepath = os.path.join(self.raw_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                teams = json.load(f)
            
            print(f"✓ Loaded {len(teams)} teams from {filepath}")
            return teams
        except Exception as e:
            print(f"✗ Error loading teams: {e}")
            return []
    
    def get_teams_by_confederation(self, teams: List[Dict]) -> Dict[str, List[str]]:
        """Group teams by confederation"""
        conf_dict = {}
        for team in teams:
            conf = team.get('confederation', 'Unknown')
            if conf not in conf_dict:
                conf_dict[conf] = []
            conf_dict[conf].append(team['name'])
        
        return conf_dict


# Example usage
if __name__ == "__main__":
    processor = DataProcessor()
    print("✓ Data Processor initialized!")
import requests
from bs4 import BeautifulSoup
import re
import time
from typing import Dict, List

class WikipediaFootballScraper:
    def __init__(self):
        """Initialize the Wikipedia scraper"""
        self.base_url = "https://en.wikipedia.org"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    
    def get_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a webpage"""
        try:
            time.sleep(2)  # Respect rate limiting
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def get_2026_world_cup_teams(self) -> List[Dict]:
        """Get all 48 teams qualified for 2026 World Cup"""
        teams = [
            # CONMEBOL (6 teams)
            {'name': 'Argentina', 'confederation': 'CONMEBOL'},
            {'name': 'Brazil', 'confederation': 'CONMEBOL'},
            {'name': 'Colombia', 'confederation': 'CONMEBOL'},
            {'name': 'Ecuador', 'confederation': 'CONMEBOL'},
            {'name': 'Paraguay', 'confederation': 'CONMEBOL'},
            {'name': 'Uruguay', 'confederation': 'CONMEBOL'},
            
            # CONCACAF (6 teams)
            {'name': 'Mexico', 'confederation': 'CONCACAF'},
            {'name': 'Canada', 'confederation': 'CONCACAF'},
            {'name': 'United States', 'confederation': 'CONCACAF'},
            {'name': 'Curacao', 'confederation': 'CONCACAF'},
            {'name': 'Haiti', 'confederation': 'CONCACAF'},
            {'name': 'Panama', 'confederation': 'CONCACAF'},
            
            # UEFA (16 teams)
            {'name': 'Germany', 'confederation': 'UEFA'},
            {'name': 'France', 'confederation': 'UEFA'},
            {'name': 'England', 'confederation': 'UEFA'},
            {'name': 'Spain', 'confederation': 'UEFA'},
            {'name': 'Netherlands', 'confederation': 'UEFA'},
            {'name': 'Portugal', 'confederation': 'UEFA'},
            {'name': 'Belgium', 'confederation': 'UEFA'},
            {'name': 'Austria', 'confederation': 'UEFA'},
            {'name': 'Croatia', 'confederation': 'UEFA'},
            {'name': 'Switzerland', 'confederation': 'UEFA'},
            {'name': 'Sweden', 'confederation': 'UEFA'},
            {'name': 'Czechia', 'confederation': 'UEFA'},
            {'name': 'Turkey', 'confederation': 'UEFA'},
            {'name': 'Scotland', 'confederation': 'UEFA'},
            {'name': 'Bosnia and Herzegovina', 'confederation': 'UEFA'},
            {'name': 'Norway', 'confederation': 'UEFA'},
            
            # AFC (9 teams)
            {'name': 'Japan', 'confederation': 'AFC'},
            {'name': 'South Korea', 'confederation': 'AFC'},
            {'name': 'Australia', 'confederation': 'AFC'},
            {'name': 'Saudi Arabia', 'confederation': 'AFC'},
            {'name': 'Iran', 'confederation': 'AFC'},
            {'name': 'Uzbekistan', 'confederation': 'AFC'},
            {'name': 'Qatar', 'confederation': 'AFC'},
            {'name': 'Jordan', 'confederation': 'AFC'},
            {'name': 'Iraq', 'confederation': 'AFC'},
            
            # CAF (10 teams)
            {'name': 'Egypt', 'confederation': 'CAF'},
            {'name': 'Morocco', 'confederation': 'CAF'},
            {'name': 'Senegal', 'confederation': 'CAF'},
            {'name': 'Ghana', 'confederation': 'CAF'},
            {'name': 'Ivory Coast', 'confederation': 'CAF'},
            {'name': 'Tunisia', 'confederation': 'CAF'},
            {'name': 'South Africa', 'confederation': 'CAF'},
            {'name': 'Algeria', 'confederation': 'CAF'},
            {'name': 'Cape Verde', 'confederation': 'CAF'},
            {'name': 'DR Congo', 'confederation': 'CAF'},
            
            # OFC (1 team)
            {'name': 'New Zealand', 'confederation': 'OFC'},
        ]
        
        return teams
    
    def get_team_fifa_ranking(self, team_name: str) -> Dict:
        """Scrape FIFA ranking for a team"""
        url = f"{self.base_url}/wiki/{team_name.replace(' ', '_')}_national_football_team"
        soup = self.get_page(url)
        
        ranking_info = {
            'name': team_name,
            'fifa_ranking': None,
            'rating_points': None,
            'confederation': None
        }
        
        if not soup:
            return ranking_info
        
        try:
            # Look for infobox
            infobox = soup.find('table', {'class': 'infobox vcard'})
            if infobox:
                rows = infobox.find_all('tr')
                for i, row in enumerate(rows):
                    text = row.get_text(strip=True)
                    
                    # Extract FIFA ranking
                    if 'FIFA ranking' in text:
                        try:
                            # Get next row content
                            ranking_text = rows[i + 1].get_text(strip=True) if i + 1 < len(rows) else text
                            # Extract number from text like "1 (1826 points)"
                            ranking_match = re.search(r'(\d+)', ranking_text)
                            if ranking_match:
                                ranking_info['fifa_ranking'] = int(ranking_match.group(1))
                            
                            # Try to extract points
                            points_match = re.search(r'(\d+)\s*points', ranking_text)
                            if points_match:
                                ranking_info['rating_points'] = int(points_match.group(1))
                        except:
                            pass
        
        except Exception as e:
            print(f"Error parsing ranking for {team_name}: {e}")
        
        return ranking_info
    
    def get_recent_matches(self, team_name: str, limit: int = 10) -> List[Dict]:
        """Scrape recent match results for a team"""
        url = f"{self.base_url}/wiki/{team_name.replace(' ', '_')}_national_football_team"
        soup = self.get_page(url)
        
        matches = []
        if not soup:
            return matches
        
        try:
            # Look for recent results section
            tables = soup.find_all('table', {'class': 'wikitable'})
            
            for table in tables:
                table_text = table.get_text(strip=True)
                
                # Check if this looks like a results table
                if 'Opponent' in table_text or 'Venue' in table_text or 'Result' in table_text:
                    rows = table.find_all('tr')[1:]
                    
                    for row in rows[:limit]:
                        cols = row.find_all('td')
                        if len(cols) >= 3:
                            try:
                                # Extract match info
                                date_text = cols[0].get_text(strip=True)[:20]
                                
                                # Try to get opponent
                                opponent_text = ""
                                for col in cols[1:4]:
                                    opponent_text = col.get_text(strip=True)
                                    if len(opponent_text) > 3 and opponent_text not in date_text:
                                        break
                                
                                # Try to get result/score
                                result_text = ""
                                for col in cols[-3:]:
                                    text = col.get_text(strip=True)
                                    if '-' in text or 'W' in text or 'D' in text or 'L' in text:
                                        result_text = text[:15]
                                        break
                                
                                if date_text and opponent_text and result_text:
                                    matches.append({
                                        'date': date_text,
                                        'opponent': opponent_text,
                                        'result': result_text
                                    })
                            except (IndexError, AttributeError):
                                continue
        
        except Exception as e:
            print(f"Error scraping matches for {team_name}: {e}")
        
        return matches
    
    def get_team_info(self, team_name: str) -> Dict:
        """Scrape general information about a national team"""
        url = f"{self.base_url}/wiki/{team_name.replace(' ', '_')}_national_football_team"
        soup = self.get_page(url)
        
        team_info = {
            'name': team_name,
            'confederation': None,
            'coach': None,
            'description': None
        }
        
        if not soup:
            return team_info
        
        try:
            # Get first paragraph
            first_p = soup.find('p')
            if first_p:
                team_info['description'] = first_p.get_text(strip=True)[:200]
        
        except Exception as e:
            print(f"Error parsing team info: {e}")
        
        return team_info


# Example usage
if __name__ == "__main__":
    scraper = WikipediaFootballScraper()
    print("✓ Wikipedia Football Scraper initialized!")
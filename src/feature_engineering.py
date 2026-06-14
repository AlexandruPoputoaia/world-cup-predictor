from typing import Dict, List
from datetime import datetime
import re

class FeatureEngineer:
    def __init__(self):
        """Initialize the feature engineer"""
        pass
    
    def calculate_form_score(self, matches: List[Dict]) -> float:
        """
        Calculate recent form score based on last 10 matches
        Returns: 0-100 score
        """
        if not matches:
            return 50.0  # Default middle score
        
        wins = 0
        draws = 0
        losses = 0
        
        for match in matches[:10]:
            result = match.get('result', '').upper()
            
            if 'W' in result or '1' in result:
                wins += 1
            elif 'D' in result:
                draws += 1
            elif 'L' in result:
                losses += 1
        
        # Calculate form score
        # Win = 3 points, Draw = 1 point, Loss = 0 points
        total_matches = len(matches[:10])
        if total_matches == 0:
            return 50.0
        
        points = (wins * 3) + (draws * 1)
        max_points = total_matches * 3
        
        form_score = (points / max_points) * 100 if max_points > 0 else 50.0
        
        return round(form_score, 2)
    
    def calculate_momentum_score(self, matches: List[Dict]) -> float:
        """
        Calculate momentum score based on last 5 matches
        Returns: 0-100 score (higher is better momentum)
        """
        if not matches or len(matches) == 0:
            return 50.0
        
        recent_matches = matches[:5]
        wins = sum(1 for m in recent_matches if 'W' in m.get('result', '').upper())
        
        momentum_score = (wins / len(recent_matches)) * 100 if recent_matches else 50.0
        
        return round(momentum_score, 2)
    
    def normalize_ranking(self, fifa_ranking: int) -> float:
        """
        Convert FIFA ranking to a 0-100 score
        1st place = 100, 32nd place = ~50
        """
        if not fifa_ranking or fifa_ranking <= 0:
            return 50.0
        
        # Normalize: lower ranking number = higher score
        # FIFA rankings go from 1 to ~200+
        # We'll scale so that top 32 teams get meaningful scores
        
        if fifa_ranking <= 1:
            return 100.0
        elif fifa_ranking >= 32:
            # 32nd place gets ~60
            return max(60.0, 100.0 - (fifa_ranking - 1) * 1.25)
        else:
            # Scale 1-32 to 60-100
            return 100.0 - ((fifa_ranking - 1) / 31.0) * 40.0
    
    def calculate_overall_strength(self, 
                                   fifa_ranking=None,
                                   form_score=None,
                                   momentum_score=None):
        """
        Calculate overall team strength (0-100)
        Weighing:
        - FIFA Ranking: 50%
        - Form Score: 30%
        - Momentum: 20%
        """
        
        strength = 50.0  # Default
        
        if fifa_ranking:
            ranking_score = self.normalize_ranking(fifa_ranking)
            strength = ranking_score * 0.5
        else:
            strength = 50.0 * 0.5
        
        if form_score:
            strength += form_score * 0.3
        else:
            strength += 50.0 * 0.3
        
        if momentum_score:
            strength += momentum_score * 0.2
        else:
            strength += 50.0 * 0.2
        
        return round(strength, 2)
    
    def enrich_team_data(self, team: Dict, ranking_info: Dict, matches: List[Dict]) -> Dict:
        """
        Enrich team data with calculated features
        """
        enriched = team.copy()
        
        # Add ranking info
        enriched['fifa_ranking'] = ranking_info.get('fifa_ranking')
        enriched['rating_points'] = ranking_info.get('rating_points')
        
        # Add calculated scores
        enriched['form_score'] = self.calculate_form_score(matches)
        enriched['momentum_score'] = self.calculate_momentum_score(matches)
        enriched['overall_strength'] = self.calculate_overall_strength(
            fifa_ranking=ranking_info.get('fifa_ranking'),
            form_score=enriched['form_score'],
            momentum_score=enriched['momentum_score']
        )
        
        # Add recent matches count
        enriched['recent_matches_count'] = len(matches)
        
        return enriched


# Example usage
if __name__ == "__main__":
    engineer = FeatureEngineer()
    print("✓ Feature Engineer initialized!")
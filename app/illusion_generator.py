"""
Illusion-based CAPTCHA Generator
Secondary challenge for suspicious users
Uses optical illusions and perceptual challenges that are hard for AI
"""

import random
from typing import Dict, Tuple

class IllusionCaptcha:
    """Generates illusion-based CAPTCHA challenges"""
    
    def __init__(self):
        # Define available illusion challenges
        self.illusions = {
            'muller_lyer': {
                'question': 'Which horizontal line is longer?',
                'options': ['Line A', 'Line B', 'They are the same length'],
                'correct': 'They are the same length',
                'image': 'muller_lyer.png',
                'difficulty': 'easy',
                'description': 'Müller-Lyer illusion - lines with arrows'
            },
            'impossible_triangle': {
                'question': 'Is this triangle possible to build in real 3D space?',
                'options': ['Yes', 'No'],
                'correct': 'No',
                'image': 'penrose_triangle.png',
                'difficulty': 'medium',
                'description': 'Penrose triangle - impossible object'
            },
            'kanizsa_triangle': {
                'question': 'How many complete triangles do you see?',
                'options': ['0', '1', '2', '3'],
                'correct': '2',
                'image': 'kanizsa_triangle.png',
                'difficulty': 'medium',
                'description': 'Kanizsa triangle - illusory contours'
            },
            'duck_rabbit': {
                'question': 'What do you see in this image?',
                'options': ['Only a duck', 'Only a rabbit', 'Both a duck and a rabbit', 'Neither'],
                'correct': 'Both a duck and a rabbit',
                'image': 'duck_rabbit.png',
                'difficulty': 'easy',
                'description': 'Duck-Rabbit illusion - ambiguous figure'
            },
            'cafe_wall': {
                'question': 'Are the horizontal lines parallel or slanted?',
                'options': ['Parallel', 'Slanted upward', 'Slanted downward', 'Curved'],
                'correct': 'Parallel',
                'image': 'cafe_wall.png',
                'difficulty': 'medium',
                'description': 'Café wall illusion - parallel lines appear slanted'
            },
            'ebbinghaus': {
                'question': 'Which center circle is larger?',
                'options': ['Left circle', 'Right circle', 'They are the same size'],
                'correct': 'They are the same size',
                'image': 'ebbinghaus.png',
                'difficulty': 'easy',
                'description': 'Ebbinghaus illusion - relative size perception'
            },
            'rotating_snakes': {
                'question': 'Are the circles actually rotating?',
                'options': ['Yes, they are animated', 'No, it is a still image'],
                'correct': 'No, it is a still image',
                'image': 'rotating_snakes.png',
                'difficulty': 'hard',
                'description': 'Rotating snakes illusion - motion perception'
            },
            'necker_cube': {
                'question': 'Which face of the cube is facing you?',
                'options': ['Top-left face', 'Bottom-right face', 'Both (it alternates)', 'Neither'],
                'correct': 'Both (it alternates)',
                'image': 'necker_cube.png',
                'difficulty': 'medium',
                'description': 'Necker cube - ambiguous perspective'
            },
            'ponzo_illusion': {
                'question': 'Which horizontal line is longer?',
                'options': ['Top line', 'Bottom line', 'They are the same length'],
                'correct': 'They are the same length',
                'image': 'ponzo.png',
                'difficulty': 'easy',
                'description': 'Ponzo illusion - perspective and depth'
            },
            'checker_shadow': {
                'question': 'What color are squares A and B?',
                'options': ['A is lighter than B', 'B is lighter than A', 'They are the same shade'],
                'correct': 'They are the same shade',
                'image': 'checker_shadow.png',
                'difficulty': 'hard',
                'description': 'Checker shadow illusion - color constancy'
            }
        }
    
    def get_random_challenge(self, difficulty: str = None) -> Dict:
        """
        Get a random illusion challenge
        
        Args:
            difficulty: 'easy', 'medium', 'hard', or None for random
            
        Returns:
            Dict with challenge data
        """
        if difficulty:
            # Filter by difficulty
            filtered = {k: v for k, v in self.illusions.items() 
                       if v['difficulty'] == difficulty}
            if not filtered:
                filtered = self.illusions
        else:
            filtered = self.illusions
        
        illusion_key = random.choice(list(filtered.keys()))
        challenge = self.illusions[illusion_key].copy()
        challenge['id'] = illusion_key
        
        # Shuffle options to prevent pattern learning
        options = challenge['options'].copy()
        random.shuffle(options)
        challenge['shuffled_options'] = options
        
        return challenge
    
    def get_multiple_challenges(self, count: int = 3, difficulty: str = None) -> list:
        """
        Get multiple random challenges (no repeats)
        
        Args:
            count: Number of challenges to return
            difficulty: Filter by difficulty level
            
        Returns:
            List of challenge dicts
        """
        if difficulty:
            filtered = {k: v for k, v in self.illusions.items() 
                       if v['difficulty'] == difficulty}
        else:
            filtered = self.illusions
        
        # Ensure we don't request more than available
        count = min(count, len(filtered))
        
        selected_keys = random.sample(list(filtered.keys()), count)
        challenges = []
        
        for key in selected_keys:
            challenge = filtered[key].copy()
            challenge['id'] = key
            options = challenge['options'].copy()
            random.shuffle(options)
            challenge['shuffled_options'] = options
            challenges.append(challenge)
        
        return challenges
    
    def validate_answer(self, illusion_id: str, user_answer: str) -> Tuple[bool, str]:
        """
        Validate user's answer to an illusion challenge
        
        Args:
            illusion_id: ID of the illusion challenge
            user_answer: User's selected answer
            
        Returns:
            Tuple of (is_correct, correct_answer)
        """
        if illusion_id not in self.illusions:
            return False, "Unknown challenge"
        
        correct_answer = self.illusions[illusion_id]['correct']
        is_correct = user_answer.strip() == correct_answer
        
        return is_correct, correct_answer
    
    def get_challenge_by_id(self, illusion_id: str) -> Dict:
        """Get specific challenge by ID"""
        if illusion_id in self.illusions:
            challenge = self.illusions[illusion_id].copy()
            challenge['id'] = illusion_id
            options = challenge['options'].copy()
            random.shuffle(options)
            challenge['shuffled_options'] = options
            return challenge
        return None


# Convenience function
def get_illusion_challenge(difficulty: str = None) -> Dict:
    """Get a random illusion challenge"""
    generator = IllusionCaptcha()
    return generator.get_random_challenge(difficulty)
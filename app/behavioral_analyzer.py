"""
Behavioral Analysis Module for Anti-AI CAPTCHA
Analyzes user interaction patterns to detect bot-like behavior
"""

import math
import statistics
from typing import Dict, List, Tuple


class BehavioralAnalyzer:
    """Analyzes behavioral data to compute human-likeness confidence score"""
    
    def __init__(self):
        # Thresholds and weights (tunable based on testing)
        self.weights = {
            'mouse_movement': 0.25,
            'click_pattern': 0.20,
            'timing': 0.25,
            'video_interaction': 0.20,
            'keystroke_rhythm': 0.10
        }
        
    def analyze(self, behavioral_data: Dict) -> Dict:
        """
        Main analysis function that computes overall human-likeness score
        
        Args:
            behavioral_data: Dict containing mouseMoves, clicks, keystrokes, etc.
            
        Returns:
            Dict with confidence score and detailed analysis
        """
        results = {
            'human_confidence': 0,
            'is_suspicious': False,
            'suspicious_reasons': [],
            'detailed_scores': {}
        }
        
        # Analyze each component
        mouse_score, mouse_flags = self._analyze_mouse_movement(
            behavioral_data.get('mouseMoves', [])
        )
        
        click_score, click_flags = self._analyze_click_pattern(
            behavioral_data.get('clicks', [])
        )
        
        timing_score, timing_flags = self._analyze_timing(
            behavioral_data.get('timings', {}),
            behavioral_data.get('mouseMoves', [])
        )
        
        video_score, video_flags = self._analyze_video_interaction(
            behavioral_data.get('videoEvents', []),
            behavioral_data.get('timings', {})
        )
        
        keystroke_score, keystroke_flags = self._analyze_keystroke_rhythm(
            behavioral_data.get('keystrokes', [])
        )
        
        # Calculate weighted overall score
        overall_score = (
            mouse_score * self.weights['mouse_movement'] +
            click_score * self.weights['click_pattern'] +
            timing_score * self.weights['timing'] +
            video_score * self.weights['video_interaction'] +
            keystroke_score * self.weights['keystroke_rhythm']
        )
        
        results['human_confidence'] = round(overall_score, 1)
        results['detailed_scores'] = {
            'mouse_movement': round(mouse_score, 1),
            'click_pattern': round(click_score, 1),
            'timing': round(timing_score, 1),
            'video_interaction': round(video_score, 1),
            'keystroke_rhythm': round(keystroke_score, 1)
        }
        
        # Collect all suspicious flags
        all_flags = mouse_flags + click_flags + timing_flags + video_flags + keystroke_flags
        results['suspicious_reasons'] = all_flags
        
        # Mark as suspicious if score is too low
        results['is_suspicious'] = overall_score < 50 or len(all_flags) >= 3
        
        return results
    
    def _analyze_mouse_movement(self, moves: List[Dict]) -> Tuple[float, List[str]]:
        """
        Analyze mouse movement patterns for human-like characteristics
        
        Humans: curved movements, variable velocity, natural acceleration
        Bots: straight lines, constant velocity, instant movements
        """
        if len(moves) < 10:
            return 30.0, ['Insufficient mouse movement data']
        
        score = 100.0
        flags = []
        
        # Calculate velocities between consecutive points
        velocities = []
        for i in range(1, len(moves)):
            dx = moves[i]['x'] - moves[i-1]['x']
            dy = moves[i]['y'] - moves[i-1]['y']
            dt = (moves[i]['t'] - moves[i-1]['t']) / 1000.0  # Convert to seconds
            
            if dt > 0:
                velocity = math.sqrt(dx**2 + dy**2) / dt
                velocities.append(velocity)
        
        if velocities:
            # Check velocity variance (humans have variable speed)
            velocity_variance = statistics.variance(velocities) if len(velocities) > 1 else 0
            
            if velocity_variance < 100:
                score -= 20
                flags.append('Constant velocity pattern')
            
            # Check for extremely high velocities (teleporting cursor)
            max_velocity = max(velocities)
            if max_velocity > 10000:
                score -= 15
                flags.append('Unrealistic cursor speed')
        
        # Calculate path curvature (humans make curves, bots make straight lines)
        curvature_score = self._calculate_path_curvature(moves)
        if curvature_score < 0.3:
            score -= 15
            flags.append('Unnaturally straight paths')
        
        # Check for movement pauses (humans hesitate, bots don't)
        pause_count = self._count_movement_pauses(moves)
        if pause_count < 2 and len(moves) > 50:
            score -= 10
            flags.append('No natural hesitation')
        
        return max(0, score), flags
    
    def _calculate_path_curvature(self, moves: List[Dict]) -> float:
        """
        Calculate average curvature of mouse path
        Higher values = more curved (human-like)
        Lower values = straighter (bot-like)
        """
        if len(moves) < 3:
            return 0.5  # Neutral score
        
        curvatures = []
        for i in range(1, len(moves) - 1):
            # Calculate angle between three consecutive points
            p1 = (moves[i-1]['x'], moves[i-1]['y'])
            p2 = (moves[i]['x'], moves[i]['y'])
            p3 = (moves[i+1]['x'], moves[i+1]['y'])
            
            angle = self._calculate_angle(p1, p2, p3)
            curvatures.append(abs(angle))
        
        return statistics.mean(curvatures) if curvatures else 0.5
    
    def _calculate_angle(self, p1: Tuple, p2: Tuple, p3: Tuple) -> float:
        """Calculate angle formed by three points"""
        v1 = (p1[0] - p2[0], p1[1] - p2[1])
        v2 = (p3[0] - p2[0], p3[1] - p2[1])
        
        dot = v1[0]*v2[0] + v1[1]*v2[1]
        mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
        mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
        
        if mag1 == 0 or mag2 == 0:
            return 0
        
        cos_angle = dot / (mag1 * mag2)
        cos_angle = max(-1, min(1, cos_angle))  # Clamp to [-1, 1]
        
        return math.acos(cos_angle)
    
    def _count_movement_pauses(self, moves: List[Dict], pause_threshold_ms: int = 200) -> int:
        """Count number of pauses in mouse movement"""
        pauses = 0
        for i in range(1, len(moves)):
            time_gap = moves[i]['t'] - moves[i-1]['t']
            if time_gap > pause_threshold_ms:
                pauses += 1
        return pauses
    
    def _analyze_click_pattern(self, clicks: List[Dict]) -> Tuple[float, List[str]]:
        """Analyze click patterns for human-like behavior"""
        if len(clicks) < 2:
            return 60.0, []  # Neutral score if few clicks
        
        score = 100.0
        flags = []
        
        # Check click timing intervals
        intervals = []
        for i in range(1, len(clicks)):
            interval = (clicks[i]['t'] - clicks[i-1]['t']) / 1000.0
            intervals.append(interval)
        
        if intervals:
            # Bots often have very consistent timing
            interval_variance = statistics.variance(intervals) if len(intervals) > 1 else 0
            
            if interval_variance < 0.01:
                score -= 20
                flags.append('Robotic click timing')
            
            # Check for suspiciously fast clicking
            min_interval = min(intervals)
            if min_interval < 0.1:  # Less than 100ms between clicks
                score -= 15
                flags.append('Superhuman click speed')
        
        # Check if clicks are on appropriate targets
        button_clicks = sum(1 for c in clicks if c.get('target') == 'BUTTON')
        input_clicks = sum(1 for c in clicks if c.get('target') == 'INPUT')
        
        if button_clicks == 0 and len(clicks) > 3:
            score -= 10
            flags.append('No button interactions')
        
        return max(0, score), flags
    
    def _analyze_timing(self, timings: Dict, moves: List[Dict]) -> Tuple[float, List[str]]:
        """Analyze overall timing patterns"""
        score = 100.0
        flags = []
        
        first_interaction = timings.get('firstInteraction')
        page_load = timings.get('pageLoadTime')
        total_time = timings.get('totalTime', 0) / 1000.0  # Convert to seconds
        
        # Check time to first interaction (humans need time to read)
        if first_interaction and page_load:
            time_to_interact = (first_interaction - page_load) / 1000.0
            
            if time_to_interact < 0.5:  # Less than 500ms
                score -= 20
                flags.append('Instant interaction (no reading time)')
            elif time_to_interact > 120:  # More than 2 minutes
                score -= 10
                flags.append('Suspiciously long delay')
        
        # Check total time spent (should be reasonable)
        if total_time < 5:
            score -= 15
            flags.append('Completed too quickly')
        elif total_time > 300:  # More than 5 minutes
            score -= 10
            flags.append('Unusually long completion time')
        
        # Check interaction density (moves per second)
        if total_time > 0 and len(moves) > 0:
            moves_per_second = len(moves) / total_time
            
            if moves_per_second > 100:
                score -= 15
                flags.append('Excessive mouse activity')
            elif moves_per_second < 0.5 and total_time > 10:
                score -= 10
                flags.append('Insufficient mouse activity')
        
        return max(0, score), flags
    
    def _analyze_video_interaction(self, video_events: List[Dict], timings: Dict) -> Tuple[float, List[str]]:
        """Analyze how user interacted with the video"""
        score = 100.0
        flags = []
        
        if len(video_events) == 0:
            return 30.0, ['No video interaction detected']
        
        play_count = sum(1 for e in video_events if e['type'] == 'play')
        pause_count = sum(1 for e in video_events if e['type'] == 'pause')
        seek_count = sum(1 for e in video_events if e['type'] == 'seeked')
        
        # Humans often replay or pause to count
        if play_count == 1 and pause_count == 0 and seek_count == 0:
            score -= 10
            flags.append('No replay or pause (unusual for counting task)')
        
        # Check if video was actually watched
        watch_time = timings.get('videoWatchTime', 0) / 1000.0
        if watch_time < 3:  # Less than 3 seconds
            score -= 20
            flags.append('Video not properly watched')
        
        # Too many replays might indicate bot confusion or scripted behavior
        if play_count > 10:
            score -= 10
            flags.append('Excessive replays')
        
        return max(0, score), flags
    
    def _analyze_keystroke_rhythm(self, keystrokes: List[Dict]) -> Tuple[float, List[str]]:
        """Analyze keystroke timing patterns"""
        if len(keystrokes) < 2:
            return 70.0, []  # Neutral score for short input
        
        score = 100.0
        flags = []
        
        # Calculate intervals between keystrokes
        intervals = []
        for i in range(1, len(keystrokes)):
            interval = (keystrokes[i]['t'] - keystrokes[i-1]['t']) / 1000.0
            intervals.append(interval)
        
        if intervals:
            # Humans have variable typing rhythm
            interval_variance = statistics.variance(intervals) if len(intervals) > 1 else 0
            
            if interval_variance < 0.001:
                score -= 15
                flags.append('Robotic typing rhythm')
            
            # Check for suspiciously fast typing
            avg_interval = statistics.mean(intervals)
            if avg_interval < 0.05:  # Less than 50ms per keystroke
                score -= 10
                flags.append('Superhuman typing speed')
        
        return max(0, score), flags


# Convenience function for easy import
def analyze_behavior(behavioral_data: Dict) -> Dict:
    """Convenience function to analyze behavioral data"""
    analyzer = BehavioralAnalyzer()
    return analyzer.analyze(behavioral_data)
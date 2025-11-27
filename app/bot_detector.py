"""
Bot Detection Module
Analyzes browser fingerprints to detect Selenium, Puppeteer, and other automation tools
"""


def analyze_bot_fingerprint(fingerprint):
    """
    Analyze browser fingerprint data to detect bot/automation characteristics

    Args:
        fingerprint (dict): Browser fingerprint data from client

    Returns:
        dict: Analysis results with bot confidence score and detected issues
    """
    if not fingerprint:
        return {
            'is_bot': False,
            'bot_confidence': 0,
            'issues': ['No fingerprint data received'],
            'analysis': 'Unable to analyze - missing fingerprint'
        }

    issues = []
    bot_score = 0
    critical_flags = []
    warning_flags = []

    # ===== HIGH CONFIDENCE BOT INDICATORS =====

    # 1. WebDriver property (definitive Selenium indicator)
    if fingerprint.get('webdriver'):
        bot_score += 25
        critical_flags.append('navigator.webdriver = true')

    # 2. Selenium-specific properties
    selenium = fingerprint.get('selenium', {})

    if selenium.get('hasWebdriver'):
        bot_score += 25
        critical_flags.append('Selenium webdriver detected')

    if selenium.get('documentHasWebdriver'):
        bot_score += 20
        critical_flags.append('Chrome Driver detected ($cdc variable)')

    if selenium.get('hasSelenium'):
        bot_score += 20
        critical_flags.append('_Selenium_IDE_Recorder found')

    if selenium.get('hasCallSelenium'):
        bot_score += 20
        critical_flags.append('callSelenium function detected')

    if selenium.get('domAutomation') or selenium.get('domAutomationController'):
        bot_score += 20
        critical_flags.append('DOM automation detected')

    if selenium.get('hasChromeDriver'):
        bot_score += 15
        critical_flags.append('$chrome automation object detected')

    # 3. Headless browser detection
    browser = fingerprint.get('browser', {})
    if browser.get('isHeadless'):
        bot_score += 25
        critical_flags.append('Headless browser detected')

    # 4. Puppeteer/Playwright indicators
    automation = fingerprint.get('automation', {})
    if automation.get('hasPuppeteer'):
        bot_score += 20
        critical_flags.append('Puppeteer/Phantom indicators detected')

    # ===== MEDIUM CONFIDENCE INDICATORS =====

    # 5. Missing or suspicious plugins
    plugins = fingerprint.get('plugins', {})
    plugin_count = plugins.get('count', 0)
    user_agent = browser.get('userAgent', '').lower()

    # Real browsers typically have plugins (except mobile)
    if plugin_count == 0 and 'mobile' not in user_agent and 'android' not in user_agent:
        bot_score += 12
        warning_flags.append('No browser plugins detected')

    # 6. Suspicious language settings
    if automation.get('languages'):
        bot_score += 10
        warning_flags.append('Empty or missing language settings')

    # 7. Permission API tampering
    if not automation.get('permissions'):
        bot_score += 8
        warning_flags.append('Permissions API shows signs of tampering')

    # 8. Red flags from client-side detection
    red_flags = fingerprint.get('redFlags', {})

    if red_flags.get('webdriverProperty'):
        bot_score += 15
        critical_flags.append('WebDriver property = true')

    if red_flags.get('zeroOuterDimensions'):
        bot_score += 10
        warning_flags.append('Window has zero outer dimensions')

    if red_flags.get('missingChrome'):
        bot_score += 8
        warning_flags.append('Chrome user-agent but no window.chrome object')

    if red_flags.get('perfectInnerOuterMatch'):
        # This is actually sometimes normal for maximized windows
        bot_score += 3
        warning_flags.append('Perfect inner/outer window size match')

    # 9. Testing frameworks detected
    frameworks = fingerprint.get('frameworks', {})
    detected_frameworks = [k for k, v in frameworks.items() if v]

    if detected_frameworks:
        bot_score += 15
        critical_flags.append(f'Testing frameworks detected: {", ".join(detected_frameworks)}')

    # 10. Canvas fingerprint issues
    canvas = fingerprint.get('canvas', {})
    if canvas.get('error'):
        bot_score += 8
        warning_flags.append('Canvas fingerprinting failed')

    # 11. WebGL issues
    webgl = fingerprint.get('webgl', {})
    if webgl.get('error'):
        bot_score += 8
        warning_flags.append('WebGL fingerprinting failed')
    elif not webgl.get('supported'):
        bot_score += 5
        warning_flags.append('WebGL not supported')

    # 12. Screen size anomalies
    screen = browser.get('screen', {})
    window_obj = browser.get('window', {})

    # Check for common bot screen sizes
    screen_width = screen.get('width', 0)
    screen_height = screen.get('height', 0)

    # Common headless defaults
    if (screen_width, screen_height) in [(800, 600), (1024, 768), (1280, 1024)]:
        bot_score += 5
        warning_flags.append(f'Common automation screen size: {screen_width}x{screen_height}')

    # 13. Hardware inconsistencies
    if browser.get('hardwareConcurrency', 0) == 0:
        bot_score += 5
        warning_flags.append('Hardware concurrency = 0')

    # 14. Chrome runtime anomaly
    if browser.get('chromeRuntime'):
        bot_score += 10
        warning_flags.append('Chrome runtime exists but id is undefined')

    # ===== CALCULATE FINAL SCORES =====

    # Cap bot score at 100
    bot_score = min(bot_score, 100)

    # Determine if likely bot (threshold: 40+)
    is_likely_bot = bot_score >= 40

    # Confidence categories
    if bot_score >= 70:
        confidence_level = 'Very High - Definitive bot indicators'
    elif bot_score >= 50:
        confidence_level = 'High - Multiple bot indicators'
    elif bot_score >= 30:
        confidence_level = 'Medium - Some suspicious patterns'
    elif bot_score >= 15:
        confidence_level = 'Low - Minor anomalies detected'
    else:
        confidence_level = 'Very Low - Appears human'

    # Compile all issues
    all_issues = critical_flags + warning_flags

    # Build analysis summary
    analysis_parts = []

    if critical_flags:
        analysis_parts.append(f"CRITICAL: {len(critical_flags)} definitive bot indicators detected")

    if warning_flags:
        analysis_parts.append(f"WARNING: {len(warning_flags)} suspicious patterns detected")

    if not critical_flags and not warning_flags:
        analysis_parts.append("No significant bot indicators detected")

    analysis_summary = '. '.join(analysis_parts)

    # ===== DETAILED BREAKDOWN FOR DEBUGGING =====

    breakdown = {
        'selenium_detected': any([
            selenium.get('hasWebdriver'),
            selenium.get('documentHasWebdriver'),
            selenium.get('hasSelenium')
        ]),
        'headless_detected': browser.get('isHeadless', False),
        'automation_framework': len(detected_frameworks) > 0,
        'plugin_anomaly': plugin_count == 0 and 'mobile' not in user_agent,
        'webdriver_property': fingerprint.get('webdriver', False),
        'canvas_issues': canvas.get('error', False),
        'webgl_issues': webgl.get('error', False),
    }

    # Return comprehensive analysis
    return {
        'is_bot': is_likely_bot,
        'bot_confidence': bot_score,
        'confidence_level': confidence_level,
        'issues': all_issues,
        'critical_flags': critical_flags,
        'warning_flags': warning_flags,
        'analysis': analysis_summary,
        'breakdown': breakdown,
        'fingerprint_received': True,
        'selenium_indicators': sum([
            selenium.get('hasWebdriver', 0),
            selenium.get('documentHasWebdriver', 0),
            selenium.get('hasSelenium', 0),
            selenium.get('hasCallSelenium', 0),
            selenium.get('domAutomation', 0)
        ]),
        'recommendation': get_recommendation(bot_score, critical_flags)
    }


def get_recommendation(bot_score, critical_flags):
    """
    Get recommendation for how to handle this request based on bot score

    Args:
        bot_score (int): Bot confidence score (0-100)
        critical_flags (list): List of critical bot indicators

    Returns:
        str: Recommendation
    """
    if bot_score >= 70:
        return 'BLOCK - Very high confidence bot detection'
    elif bot_score >= 50:
        return 'ESCALATE - High confidence, require additional verification'
    elif bot_score >= 30:
        return 'CHALLENGE - Medium confidence, monitor closely'
    elif critical_flags:
        return 'CHALLENGE - Critical indicators present despite low score'
    else:
        return 'ALLOW - Appears to be legitimate human user'


def combine_behavioral_and_bot_scores(behavioral_analysis, bot_analysis):
    """
    Combine behavioral analysis with bot detection for final verdict

    Args:
        behavioral_analysis (dict): Results from behavioral analyzer
        bot_analysis (dict): Results from bot detector

    Returns:
        dict: Combined analysis with final verdict
    """
    # Weight the scores (adjust as needed)
    BEHAVIORAL_WEIGHT = 0.50  # 50% weight to behavioral patterns
    BOT_WEIGHT = 0.50  # 50% weight to bot fingerprint

    behavioral_score = behavioral_analysis.get('human_confidence', 50)
    bot_score = bot_analysis.get('bot_confidence', 0)

    # Bot score is inverted (100 = definitely bot, 0 = definitely human)
    # So we need to invert it for combination: human_score = 100 - bot_score
    human_score_from_bot = 100 - bot_score

    # Combined human confidence score
    combined_human_confidence = (
            (behavioral_score * BEHAVIORAL_WEIGHT) +
            (human_score_from_bot * BOT_WEIGHT)
    )

    # Determine final verdict
    is_suspicious = behavioral_analysis.get('is_suspicious', False)
    is_bot = bot_analysis.get('is_bot', False)

    # If bot detection is very confident (>=70), that overrides behavioral
    if bot_score >= 70:
        final_verdict = 'bot'
        confidence = 'very_high'
    # If either system flags as suspicious
    elif is_bot or is_suspicious:
        final_verdict = 'suspicious'
        confidence = 'high' if bot_score >= 50 else 'medium'
    # If combined score is low
    elif combined_human_confidence < 50:
        final_verdict = 'suspicious'
        confidence = 'medium'
    else:
        final_verdict = 'human'
        confidence = 'high' if combined_human_confidence >= 80 else 'medium'

    # Compile all issues
    all_issues = []
    all_issues.extend(behavioral_analysis.get('suspicious_reasons', []))
    all_issues.extend(bot_analysis.get('issues', []))

    return {
        'final_verdict': final_verdict,
        'confidence': confidence,
        'combined_human_confidence': round(combined_human_confidence, 1),
        'behavioral_score': round(behavioral_score, 1),
        'bot_score': round(bot_score, 1),
        'human_score_from_bot': round(human_score_from_bot, 1),
        'is_suspicious': is_suspicious or is_bot,
        'all_issues': all_issues,
        'behavioral_analysis': behavioral_analysis,
        'bot_analysis': bot_analysis,
        'recommendation': get_combined_recommendation(
            final_verdict,
            confidence,
            bot_score,
            combined_human_confidence
        )
    }


def get_combined_recommendation(verdict, confidence, bot_score, human_confidence):
    """Get final recommendation based on combined analysis"""

    if verdict == 'bot' and confidence == 'very_high':
        return 'REJECT - Definitive bot detection'

    if verdict == 'bot' or (verdict == 'suspicious' and bot_score >= 60):
        return 'ESCALATE - Require secondary verification (illusion CAPTCHA)'

    if verdict == 'suspicious' and human_confidence < 40:
        return 'ESCALATE - Low human confidence, additional verification required'

    if verdict == 'suspicious':
        return 'CHALLENGE - Monitor closely, allow retry'

    if verdict == 'human' and human_confidence >= 70:
        return 'ALLOW - High confidence human user'

    return 'CHALLENGE - Borderline case, proceed with caution'


# Example usage and testing
if __name__ == '__main__':
    # Test with a Selenium-like fingerprint
    selenium_fingerprint = {
        'webdriver': True,
        'selenium': {
            'hasWebdriver': True,
            'documentHasWebdriver': True,
            'hasSelenium': False
        },
        'browser': {
            'isHeadless': False,
            'userAgent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            'plugins': {'count': 0}
        },
        'redFlags': {
            'webdriverProperty': True,
            'missingPlugins': True
        }
    }

    result = analyze_bot_fingerprint(selenium_fingerprint)
    print("Selenium Test Result:")
    print(f"Is Bot: {result['is_bot']}")
    print(f"Bot Score: {result['bot_confidence']}")
    print(f"Confidence: {result['confidence_level']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Issues: {result['issues']}")
    print()

    # Test with a normal user fingerprint
    human_fingerprint = {
        'webdriver': False,
        'selenium': {
            'hasWebdriver': False,
            'documentHasWebdriver': False,
            'hasSelenium': False
        },
        'browser': {
            'isHeadless': False,
            'userAgent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            'plugins': {'count': 5}
        },
        'redFlags': {
            'webdriverProperty': False,
            'missingPlugins': False
        },
        'canvas': {'hash': 'abc123'},
        'webgl': {'supported': True}
    }

    result = analyze_bot_fingerprint(human_fingerprint)
    print("Human Test Result:")
    print(f"Is Bot: {result['is_bot']}")
    print(f"Bot Score: {result['bot_confidence']}")
    print(f"Confidence: {result['confidence_level']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Issues: {result['issues']}")
"""
Bot Detection Module - ULTIMATE VERSION
Combines fingerprint-based detection with automation detection
Integrates best practices from multiple detection approaches
Main Author: Rakesh Lakshmanan
"""


def analyze_bot_fingerprint(fingerprint):
    """..."""
    if not fingerprint:
        return {}

    # ADD THIS AT THE TOP:
    # If client already calculated bot score, use it (with validation)
    client_bot_score = fingerprint.get('botScore', None)
    if client_bot_score is not None and isinstance(client_bot_score, (int, float)):
        # Client calculated the score - trust it but validate
        print(f"📊 Using client-calculated bot score: {client_bot_score}")

        # Build minimal response using client score
        is_likely_bot = client_bot_score >= 40

        if client_bot_score >= 80:
            confidence_level = 'Critical - Definitive bot/automation detected'
        elif client_bot_score >= 70:
            confidence_level = 'Very High - Strong bot indicators'
        elif client_bot_score >= 50:
            confidence_level = 'High - Multiple bot indicators'
        elif client_bot_score >= 30:
            confidence_level = 'Medium - Suspicious patterns detected'
        else:
            confidence_level = 'Low - Minor anomalies'

        return {
            'is_bot': is_likely_bot,
            'bot_confidence': client_bot_score,
            'confidence_level': confidence_level,
            'issues': ['Client-calculated bot score used'],
            'critical_flags': ['High bot score from client'] if client_bot_score >= 70 else [],
            'warning_flags': [],
            'inconsistencies': [],
            'analysis': f'Client-side detection score: {client_bot_score}',
            'breakdown': {'client_score_used': True},
            'fingerprint_received': True,
            'selenium_indicators': 0,
            'recommendation': get_recommendation(client_bot_score, [], is_likely_bot)
        }

    # Otherwise, continue with server-side calculation

    bot_score = 0
    critical_flags = []
    warning_flags = []
    inconsistencies = []

    # ADD THESE DEBUG LINES:


    # ===== PHASE 1: CRITICAL AUTOMATION DETECTION =====

    # Get all fingerprint components
    selenium = fingerprint.get('selenium', {})
    browser = fingerprint.get('browser', {})
    automation = fingerprint.get('automation', {})
    plugins = fingerprint.get('plugins', {})
    red_flags = fingerprint.get('redFlags', {})
    timing = fingerprint.get('timing', {})
    webgl = fingerprint.get('webgl', {})
    canvas = fingerprint.get('canvas', {})

    user_agent = browser.get('userAgent', '').lower()
    is_mobile = 'mobile' in user_agent or 'android' in user_agent
    is_chrome = 'chrome' in user_agent and 'edge' not in user_agent

    # 1. Direct WebDriver Detection (30 points)
    if fingerprint.get('webdriver') or selenium.get('hasWebdriver'):
        bot_score += 30
        critical_flags.append('navigator.webdriver = true')

    # 2. Chrome Driver Detection (35 points) - VERY RELIABLE
    if selenium.get('documentHasChromeDriver'):
        bot_score += 35
        critical_flags.append('Chrome Driver $cdc_ variable detected')

    # 3. WebDriver Override Detection (40 points) - KEY FOR STEALTH BOTS
    if selenium.get('webdriverOverridden'):
        bot_score += 40
        critical_flags.append('WebDriver override attempt detected (STEALTH BOT)')

    # 4. Selenium Properties (25 points each)
    if selenium.get('seleniumDocumentProperties'):
        bot_score += 25
        critical_flags.append('Selenium document properties detected')

    if selenium.get('hasSelenium'):
        bot_score += 25
        critical_flags.append('_Selenium_IDE_Recorder detected')

    if selenium.get('hasCallSelenium'):
        bot_score += 25
        critical_flags.append('callSelenium function detected')

    if selenium.get('domAutomation') or selenium.get('domAutomationController'):
        bot_score += 25
        critical_flags.append('DOM automation detected')

    # 5. Headless Browser Detection (30 points)
    if browser.get('isHeadless'):
        bot_score += 30
        critical_flags.append('Headless browser detected')

    # 6. Automation Framework Detection (25 points)
    if automation.get('hasPuppeteer'):
        bot_score += 25
        critical_flags.append('Puppeteer/Phantom indicators detected')

    frameworks = fingerprint.get('frameworks', {})
    detected_frameworks = [k for k, v in frameworks.items() if v]
    if detected_frameworks:
        bot_score += 30
        critical_flags.append(f'Testing frameworks: {", ".join(detected_frameworks)}')

    # ===== PHASE 2: CHROME FEATURE CONSISTENCY =====

    if is_chrome:
        missing_features = []

        # Chrome.app missing (20 points)
        if browser.get('chromeMissingApp'):
            missing_features.append('chrome.app')
            bot_score += 20

        # Chrome.runtime.connect missing (20 points)
        if browser.get('chromeRuntimeConnect'):
            missing_features.append('chrome.runtime.connect')
            bot_score += 20

        # Chrome runtime anomaly (15 points)
        if browser.get('chromeRuntime'):
            missing_features.append('chrome.runtime.id')
            bot_score += 15

        if missing_features:
            warning_flags.append(f'Chrome features missing: {", ".join(missing_features)}')
            inconsistencies.append('chrome_features_missing')

    # ===== PHASE 3: AUTOMATION PATTERN DETECTION =====

    pattern_score = red_flags.get('automationPattern', 0)

    if pattern_score >= 5:
        bot_score += 50
        critical_flags.append(f'{pattern_score}/6 automation patterns (CRITICAL)')
    elif pattern_score >= 4:
        bot_score += 40
        critical_flags.append(f'{pattern_score}/6 automation patterns (HIGH)')
    elif pattern_score >= 3:
        bot_score += 30
        warning_flags.append(f'{pattern_score}/6 automation patterns (MEDIUM)')
    elif pattern_score >= 2:
        bot_score += 20
        warning_flags.append(f'{pattern_score}/6 automation patterns (LOW)')

    # ===== PHASE 4: PLUGIN & FEATURE CONSISTENCY =====

    plugin_count = plugins.get('count', 0)
    plugin_array_type = plugins.get('pluginArray', 'real')

    # Desktop with no plugins (20 points)
    if plugin_count == 0 and not is_mobile:
        bot_score += 20
        warning_flags.append('No plugins on desktop browser')
        inconsistencies.append('no_plugins_desktop')

    # Plugin array anomalies (15 points)
    if plugin_array_type in ['empty', 'fake_proto', 'no_proto']:
        bot_score += 15
        warning_flags.append(f'Plugin array anomaly: {plugin_array_type}')
        inconsistencies.append('plugin_array_anomaly')

    # Too many plugins is also suspicious (10 points)
    if plugin_count > 30:
        bot_score += 10
        warning_flags.append(f'Unusually high plugin count: {plugin_count}')
        inconsistencies.append('too_many_plugins')

    # ===== PHASE 5: HARDWARE & ENVIRONMENT PLAUSIBILITY =====

    # Hardware concurrency
    hw_cores = browser.get('hardwareConcurrency', 0)
    if hw_cores == 0:
        bot_score += 10
        warning_flags.append('Hardware concurrency = 0')
        inconsistencies.append('zero_cores')
    elif hw_cores not in [2, 4, 6, 8, 10, 12, 16, 20, 24, 32]:
        bot_score += 5
        warning_flags.append(f'Unusual core count: {hw_cores}')
        inconsistencies.append('unusual_core_count')

    # Device memory
    device_mem = browser.get('deviceMemory', 0)
    if device_mem and device_mem not in [2, 4, 8, 16, 32]:
        bot_score += 5
        warning_flags.append(f'Unusual memory: {device_mem}GB')
        inconsistencies.append('unusual_memory')

    # Screen resolution
    screen = browser.get('screen', {})
    screen_width = screen.get('width', 0)
    screen_height = screen.get('height', 0)

    # Common automation defaults
    if (screen_width, screen_height) in [(800, 600), (1024, 768), (1280, 720)]:
        bot_score += 15
        warning_flags.append(f'Common automation screen size: {screen_width}x{screen_height}')
        inconsistencies.append('automation_screen_size')

    # Check if resolution is too uncommon
    common_resolutions = [
        (1920, 1080), (1366, 768), (1440, 900), (1536, 864),
        (1280, 720), (2560, 1440), (3840, 2160), (1280, 800),
        (1600, 900), (1680, 1050), (2560, 1600), (2880, 1800)
    ]

    if screen_width > 0 and screen_height > 0:
        is_common = False
        for (w, h) in common_resolutions:
            if abs(screen_width - w) < 50 and abs(screen_height - h) < 50:
                is_common = True
                break

        if not is_common:
            bot_score += 8
            warning_flags.append('Uncommon screen resolution')
            inconsistencies.append('uncommon_resolution')

    # ===== PHASE 6: WEBGL & CANVAS ANALYSIS =====

    # WebGL checks
    if webgl.get('error'):
        bot_score += 12
        warning_flags.append('WebGL fingerprinting failed')
        inconsistencies.append('webgl_error')
    elif not webgl.get('supported'):
        bot_score += 10
        warning_flags.append('WebGL not supported')
        inconsistencies.append('no_webgl')
    elif webgl.get('isSwiftShader'):
        bot_score += 25
        warning_flags.append('SwiftShader renderer (headless indicator)')
        inconsistencies.append('swiftshader_detected')

    # Check for suspicious WebGL renderers
    webgl_renderer = ''
    if isinstance(webgl.get('renderer'), str):
        webgl_renderer = webgl.get('renderer', '').lower()
    elif isinstance(webgl.get('unmaskedRenderer'), str):
        webgl_renderer = webgl.get('unmaskedRenderer', '').lower()

    suspicious_renderers = ['swiftshader', 'llvmpipe', 'software', 'mesa offscreen']
    if any(r in webgl_renderer for r in suspicious_renderers):
        bot_score += 20
        warning_flags.append(f'Suspicious WebGL renderer: {webgl_renderer}')
        inconsistencies.append('suspicious_renderer')

    # Canvas checks
    if canvas.get('error'):
        bot_score += 10
        warning_flags.append('Canvas fingerprinting failed')
        inconsistencies.append('canvas_error')

    # ===== PHASE 7: TIMING ANOMALIES =====

    native_timing = timing.get('nativeFunctionTiming', -1)

    if native_timing > 20:
        bot_score += 30
        warning_flags.append(f'Very slow execution: {native_timing:.2f}ms (automation overhead)')
        inconsistencies.append('very_slow_timing')
    elif native_timing > 15:
        bot_score += 25
        warning_flags.append(f'Slow execution: {native_timing:.2f}ms (likely automation)')
        inconsistencies.append('slow_timing')
    elif native_timing > 10:
        bot_score += 18
        warning_flags.append(f'Moderate overhead: {native_timing:.2f}ms (possible automation)')
        inconsistencies.append('moderate_timing_overhead')
    elif native_timing > 7:
        bot_score += 10
        warning_flags.append(f'Minor overhead: {native_timing:.2f}ms')
        inconsistencies.append('minor_timing_overhead')

    # ===== PHASE 8: RED FLAGS FROM CLIENT =====

    if red_flags.get('webdriverProperty'):
        bot_score += 25
        critical_flags.append('WebDriver property = true (client-detected)')

    if red_flags.get('chromeDriverDetected'):
        bot_score += 35
        critical_flags.append('Chrome Driver detected in DOM')

    if red_flags.get('suspiciousUserAgent'):
        bot_score += 18
        warning_flags.append('Suspicious user agent pattern')
        inconsistencies.append('suspicious_ua')

    if red_flags.get('zeroOuterDimensions'):
        bot_score += 15
        warning_flags.append('Zero outer window dimensions')
        inconsistencies.append('zero_dimensions')

    if red_flags.get('missingChrome') and is_chrome:
        bot_score += 12
        warning_flags.append('Chrome UA but missing window.chrome')
        inconsistencies.append('missing_chrome_object')

    if red_flags.get('perfectInnerOuterMatch'):
        bot_score += 10
        warning_flags.append('Perfect inner/outer window match')
        inconsistencies.append('perfect_window_match')

    # ===== PHASE 9: LANGUAGE & PERMISSION CONSISTENCY =====

    # Empty languages array
    if automation.get('languages'):
        bot_score += 12
        warning_flags.append('Empty or missing language settings')
        inconsistencies.append('no_languages')

    # Permission API tampering
    if not automation.get('permissions'):
        bot_score += 10
        warning_flags.append('Permissions API tampering detected')
        inconsistencies.append('permissions_tampering')

    # Notification permission + no plugins combo (desktop only)
    notification_perm = browser.get('notificationPermission', '')
    if notification_perm == 'default' and plugin_count == 0 and not is_mobile:
        bot_score += 18
        warning_flags.append('Default notifications + no plugins (automation pattern)')
        inconsistencies.append('notification_plugin_combo')

    # ===== PHASE 10: ERROR STACK & FUNCTION ANALYSIS =====

    error_stack = fingerprint.get('errorStackTrace', {})
    if error_stack.get('hasSelenium') or error_stack.get('hasAutomation'):
        bot_score += 25
        critical_flags.append('Automation traces in error stack')

    func_to_string = fingerprint.get('functionToString', {})
    if func_to_string.get('isNative') == False:
        bot_score += 18
        warning_flags.append('Function.prototype.toString tampered')
        inconsistencies.append('function_toString_tampered')

    # ===== PHASE 11: PLATFORM & UA CONSISTENCY =====

    platform = browser.get('platform', '').lower()

    # Platform vs UA mismatches
    if 'mac' in user_agent and 'mac' not in platform:
        bot_score += 15
        warning_flags.append('UA/platform mismatch: Mac')
        inconsistencies.append('mac_platform_mismatch')

    if ('win' in user_agent or 'windows' in user_agent) and 'win' not in platform:
        bot_score += 15
        warning_flags.append('UA/platform mismatch: Windows')
        inconsistencies.append('win_platform_mismatch')

    if 'linux' in user_agent and 'linux' not in platform:
        bot_score += 15
        warning_flags.append('UA/platform mismatch: Linux')
        inconsistencies.append('linux_platform_mismatch')

    # ===== PHASE 12: SPECIAL COMBINED CHECKS =====

    # Failed override attempt (very high confidence bot)
    if selenium.get('webdriverOverridden') and (selenium.get('hasWebdriver') or fingerprint.get('webdriver')):
        bot_score += 30
        critical_flags.append('Failed webdriver hiding (DEFINITE BOT)')

    # Multiple automation properties
    automation_prop_count = automation.get('automationProperties', 0)
    if automation_prop_count >= 3:
        bot_score += 35
        critical_flags.append(f'{automation_prop_count} automation properties detected')
    elif automation_prop_count >= 1:
        bot_score += 15
        warning_flags.append(f'{automation_prop_count} automation property detected')

    # Chrome missing multiple features
    if is_chrome and browser.get('chromeMissingApp') and notification_perm == 'default':
        bot_score += 25
        critical_flags.append('Chrome with multiple missing features (HIGH CONFIDENCE BOT)')

    # ===== CALCULATE FINAL SCORES =====

    # Cap bot score at 100
    bot_score = min(bot_score, 100)

    # Additional penalty for many inconsistencies
    inconsistency_penalty = min(len(inconsistencies) * 2, 15)
    bot_score = min(bot_score + inconsistency_penalty, 100)

    # Determine if likely bot (threshold: 40+)
    is_likely_bot = bot_score >= 40

    # Confidence categories
    if bot_score >= 80:
        confidence_level = 'Critical - Definitive bot/automation detected'
    elif bot_score >= 70:
        confidence_level = 'Very High - Strong bot indicators'
    elif bot_score >= 50:
        confidence_level = 'High - Multiple bot indicators'
    elif bot_score >= 30:
        confidence_level = 'Medium - Suspicious patterns detected'
    elif bot_score >= 15:
        confidence_level = 'Low - Minor anomalies'
    else:
        confidence_level = 'Very Low - Appears human'

    # Build analysis summary
    analysis_parts = []
    if critical_flags:
        analysis_parts.append(f"CRITICAL: {len(critical_flags)} definitive bot indicators")
    if warning_flags:
        analysis_parts.append(f"WARNING: {len(warning_flags)} suspicious patterns")
    if inconsistencies:
        analysis_parts.append(f"INCONSISTENCIES: {len(inconsistencies)} detected")
    if not critical_flags and not warning_flags:
        analysis_parts.append("No significant bot indicators detected")

    analysis_summary = '. '.join(analysis_parts)

    # Detailed breakdown
    breakdown = {
        'selenium_detected': any([
            selenium.get('hasWebdriver'),
            selenium.get('documentHasChromeDriver'),
            selenium.get('hasSelenium')
        ]),
        'stealth_attempt': selenium.get('webdriverOverridden', False),
        'headless': browser.get('isHeadless', False),
        'automation_framework': len(detected_frameworks) > 0,
        'chrome_features_missing': browser.get('chromeMissingApp', False),
        'automation_pattern_score': pattern_score,
        'plugin_anomaly': plugin_count == 0 and not is_mobile,
        'timing_anomaly': native_timing > 10 if native_timing > 0 else False,
        'inconsistency_count': len(inconsistencies),
        'total_flags': len(critical_flags) + len(warning_flags)
    }
    print(f"\n{'=' * 60}")
    print(f"DEBUG: Client Bot Score = {fingerprint.get('botScore', 'NOT PROVIDED')}")
    print(f"DEBUG: webdriverOverridden = {selenium.get('webdriverOverridden')}")
    print(f"DEBUG: automationPattern = {red_flags.get('automationPattern')}")
    print(f"DEBUG: chromeMissingApp = {browser.get('chromeMissingApp')}")
    print(f"DEBUG: nativeFunctionTiming = {timing.get('nativeFunctionTiming')}")
    print(f"{'=' * 60}\n")

    return {
        'is_bot': is_likely_bot,
        'bot_confidence': bot_score,
        'confidence_level': confidence_level,
        'issues': critical_flags + warning_flags,
        'critical_flags': critical_flags,
        'warning_flags': warning_flags,
        'inconsistencies': inconsistencies,
        'analysis': analysis_summary,
        'breakdown': breakdown,
        'fingerprint_received': True,
        'selenium_indicators': sum([
            1 if selenium.get('hasWebdriver') else 0,
            1 if selenium.get('documentHasChromeDriver') else 0,
            1 if selenium.get('hasSelenium') else 0,
            1 if selenium.get('hasCallSelenium') else 0,
            1 if selenium.get('domAutomation') else 0,
            1 if selenium.get('webdriverOverridden') else 0
        ]),
        'recommendation': get_recommendation(bot_score, critical_flags, is_likely_bot)
    }


def get_recommendation(bot_score, critical_flags, is_bot):
    """Get recommendation based on bot score and flags"""
    if bot_score >= 80:
        return 'BLOCK - Critical: Definitive automation detected'
    elif bot_score >= 70:
        return 'BLOCK - Very high confidence bot detection'
    elif bot_score >= 50:
        return 'ESCALATE - High confidence, require additional verification'
    elif bot_score >= 30:
        return 'CHALLENGE - Medium confidence, monitor closely'
    elif critical_flags:
        return 'CHALLENGE - Critical indicators despite low score'
    else:
        return 'ALLOW - Appears legitimate'


def combine_behavioral_and_bot_scores(behavioral_analysis, bot_analysis):
    """
    Combine behavioral analysis with bot detection for final verdict
    Updated with stricter thresholds
    """
    # Adjusted weights - MORE emphasis on bot detection
    BEHAVIORAL_WEIGHT = 0.70  # 50% behavioral
    BOT_WEIGHT = 0.30  # 50% bot fingerprint (increased)

    behavioral_score = behavioral_analysis.get('human_confidence', 50)
    bot_score = bot_analysis.get('bot_confidence', 0)

    # Invert bot score for combination
    human_score_from_bot = 100 - bot_score

    # Combined human confidence
    combined_human_confidence = (
        (behavioral_score * BEHAVIORAL_WEIGHT) +
        (human_score_from_bot * BOT_WEIGHT)
    )

    is_suspicious = behavioral_analysis.get('is_suspicious', False)
    is_bot = bot_analysis.get('is_bot', False)

    # ENHANCED VERDICT LOGIC
    if bot_score >= 80:
        final_verdict = 'bot'
        confidence = 'critical'
    elif bot_score >= 70:
        final_verdict = 'bot'
        confidence = 'very_high'
    elif bot_score >= 50 and bot_analysis.get('breakdown', {}).get('stealth_attempt'):
        final_verdict = 'bot'
        confidence = 'high'
    elif bot_score >= 50:
        final_verdict = 'suspicious'
        confidence = 'high'
    elif is_bot or is_suspicious:
        final_verdict = 'suspicious'
        confidence = 'high' if bot_score >= 40 else 'medium'
    elif combined_human_confidence < 40:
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
            combined_human_confidence,
            bot_analysis.get('critical_flags', [])
        )
    }


def get_combined_recommendation(verdict, confidence, bot_score, human_confidence, critical_flags):
    """Get final recommendation with stricter thresholds"""
    if verdict == 'bot' and confidence in ['critical', 'very_high']:
        return 'REJECT - Definitive bot/automation detected'

    if verdict == 'bot':
        return 'REJECT - High confidence bot detection'

    if verdict == 'suspicious' and bot_score >= 60:
        return 'ESCALATE - Require secondary verification (illusion CAPTCHA)'

    if verdict == 'suspicious' and (human_confidence < 40 or len(critical_flags) > 0):
        return 'ESCALATE - Critical flags or low confidence'

    if verdict == 'suspicious':
        return 'CHALLENGE - Monitor closely, allow retry'

    if verdict == 'human' and human_confidence >= 70:
        return 'ALLOW - High confidence human user'

    return 'CHALLENGE - Borderline case'


# Test with AttackerA profile
if __name__ == '__main__':
    print("=" * 70)
    print("TESTING ULTIMATE BOT DETECTOR")
    print("=" * 70)

    # AttackerA profile (stealth bot)
    attacker_a = {
        'webdriver': False,
        'selenium': {
            'hasWebdriver': False,
            'documentHasChromeDriver': False,
            'webdriverOverridden': True,  # KEY INDICATOR
            'hasSelenium': False
        },
        'browser': {
            'userAgent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            'platform': 'Win32',
            'isHeadless': False,
            'chromeMissingApp': True,  # Missing chrome.app
            'chromeRuntime': True,  # Runtime exists but id undefined
            'notificationPermission': 'default',
            'hardwareConcurrency': 4,
            'deviceMemory': 8,
            'screen': {'width': 1920, 'height': 1080}
        },
        'plugins': {
            'count': 0,  # No plugins
            'pluginArray': 'empty'
        },
        'automation': {
            'hasPuppeteer': False,
            'languages': False,  # Languages present
            'permissions': True,  # Permissions OK
            'automationProperties': 0
        },
        'redFlags': {
            'automationPattern': 4,  # HIGH pattern score
            'webdriverProperty': False,
            'chromeDriverDetected': False,
            'missingPlugins': True,
            'suspiciousUserAgent': False,
            'perfectInnerOuterMatch': False
        },
        'timing': {
            'nativeFunctionTiming': 12.5  # Slow timing
        },
        'webgl': {
            'supported': True,
            'renderer': 'ANGLE',
            'isSwiftShader': False
        },
        'canvas': {},
        'frameworks': {}
    }

    result = analyze_bot_fingerprint(attacker_a)
    print("\n🤖 ATTACKER A (STEALTH BOT) TEST:")
    print(f"Bot Score: {result['bot_confidence']}")
    print(f"Is Bot: {result['is_bot']}")
    print(f"Confidence Level: {result['confidence_level']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"\nCritical Flags: {result['critical_flags']}")
    print(f"Warning Flags: {result['warning_flags'][:5]}")  # First 5
    print(f"Inconsistencies: {len(result['inconsistencies'])}")

    print("\n" + "=" * 70)
    print("✅ Expected: Bot Score 70-100 → SHOULD BE BLOCKED")
    print("=" * 70)
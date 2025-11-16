# Behavioral Tracking Integration - Handover Document

## 🎯 Overview
This branch adds **behavioral tracking** as a complementary layer to the video CAPTCHA. It silently monitors user interactions (mouse movements, clicks, timing, video behavior) and combines this with the video answer to detect bots.

---

## 📁 Files Changed/Added

### **1. NEW FILE: `app/behavioral_analyzer.py`**
**Purpose:** Analyzes behavioral data to compute human-likeness confidence score (0-100%)

**What it does:**
- Analyzes mouse movement patterns (curvature, velocity, pauses)
- Checks click patterns (timing, targets)
- Analyzes overall timing (too fast/slow, instant interactions)
- Monitors video interaction (replays, watch time)
- Checks keystroke rhythm

**Key Functions:**
- `analyze_behavior(behavioral_data)` - Main function to call
- Returns dict with `human_confidence`, `suspicious_reasons`, `detailed_scores`

---

### **2. MODIFIED: `app/templates/verify.html`**
**Changes:**
- Added JavaScript for behavioral tracking (silent, runs in background)
- Added "Replay Video" button
- Added result display area (`<div id="result-message">`)
- Changed form submission from POST to JavaScript fetch (sends JSON)
- Collects: mouse moves, clicks, keystrokes, scrolls, focus events, video events, timings

**Key additions:**
```javascript
// Behavioral data structure
const behavioralData = {
    mouseMoves: [],
    clicks: [],
    keystrokes: [],
    scrolls: [],
    focusEvents: [],
    videoEvents: [],
    timings: {...},
    sessionId: "..."
};
```

---

### **3. MODIFIED: `app/routes.py`**
**Changes:**
- Added `from .behavioral_analyzer import analyze_behavior`
- Modified `/validate-captcha` endpoint to:
  - Accept JSON instead of form data
  - Extract `answer` and `behavioral` data
  - Call `analyze_behavior()` on behavioral data
  - Combine video correctness (60%) + behavioral confidence (40%)
  - Return detailed JSON response with scores

**Decision Logic:**
| Video Answer | Behavioral Score | Result |
|--------------|------------------|--------|
| ✓ Correct | High (≥60%) | ✅ Pass |
| ✓ Correct | Low (<50%) | ❌ Suspicious behavior |
| ✗ Wrong | High (≥60%) | 🔄 Retry allowed |
| ✗ Wrong | Low (<50%) | ❌ Fail |

---

### **4. MODIFIED: `app/__init__.py`**
**Changes:**
- Added `app.secret_key = 'your-secret-key-here-change-this-in-production'`
- Required for Flask session management

---

### **5. MODIFIED: `app/static/style.css`**
**Changes:**
- Changed `overflow: hidden;` to `overflow-y: auto;` on body
- Allows page scrolling to see full results

---

## 🚀 How to Test

### **Setup:**
```bash
# 1. Pull the branch
git pull origin [branch-name]

# 2. Make sure you have the project structure:
Anti-AI-Captchas-System/
├── app/
│   ├── __init__.py              (modified)
│   ├── routes.py                (modified)
│   ├── behavioral_analyzer.py   (NEW)
│   ├── templates/
│   │   └── verify.html          (modified)
│   └── static/
│       └── style.css            (modified)
└── run.py

# 3. No new dependencies needed - uses Python standard library only

# 4. Start Flask
python run.py
```

---

## 🧪 Testing Instructions

### **Test 1: Normal Human Behavior** ✅
**Goal:** Verify humans pass with high confidence

**Steps:**
1. Go to `http://127.0.0.1:5000/`
2. Enter any email/password → Submit
3. On verify page:
   - Move mouse naturally around the page
   - Watch the video (maybe replay once)
   - Hover over different areas
   - Take 10-15 seconds total
   - Enter "4" in answer field
   - Click "Verify Access"

**Expected Result:**
- ✅ Success message appears
- Human Confidence: **70-90%**
- Video Answer: ✓ Correct
- Final Score: **80-95%**
- Status: Pass

---

### **Test 2: Bot Behavior - Minimal Interaction** 🤖
**Goal:** Verify bots fail with low confidence

**Steps:**
1. Refresh page
2. **DON'T move mouse at all**
3. Wait exactly 2 seconds
4. Click directly in answer field (one precise click)
5. Type "4" immediately
6. Click Submit (total time ~5 seconds)

**Expected Result:**
- ❌ Error message
- Human Confidence: **20-40%**
- Suspicious flags: "Insufficient mouse movement", "Instant interaction"
- Status: Fail (suspicious behavior)

---

### **Test 3: Bot Behavior - Too Fast** ⚡
**Goal:** Detect suspiciously fast completion

**Steps:**
1. Refresh page
2. Within 0.5 seconds, click answer field
3. Type "4" instantly
4. Click Submit (total time ~3 seconds)
5. Don't watch video at all

**Expected Result:**
- ❌ Error message  
- Human Confidence: **25-35%**
- Suspicious flags: "Instant interaction", "Completed too quickly", "Video not properly watched"
- Status: Fail

---

### **Test 4: Bot Behavior - Straight Line Mouse** 📏
**Goal:** Detect unnatural mouse patterns

**Steps:**
1. Refresh page
2. Move mouse ONLY in perfectly straight lines (horizontal/vertical)
3. No curves, no pauses
4. Click elements with robotic precision
5. Submit

**Expected Result:**
- Human Confidence: **40-60%** (borderline)
- Suspicious flags: "Unnaturally straight paths"
- Status: May fail if combined with other suspicious signals

---

### **Test 5: Wrong Answer, Human Behavior** 🔄
**Goal:** Verify retry logic for humans who make mistakes

**Steps:**
1. Act completely natural (mouse movement, watch video)
2. Enter WRONG answer (e.g., "5" instead of "4")
3. Submit

**Expected Result:**
- ❌ Error message (but friendly)
- Human Confidence: **70-90%** (still high)
- Video Answer: ✗ Incorrect
- Message: "Incorrect answer. Please watch carefully and try again."
- `allow_retry: true` in response
- Status: Error but not suspicious

---

## 🤖 Testing with Your Attackers

### **For Attacker A (Classical Bot - Selenium/Puppeteer):**

**What to test:**
```python
# Typical Selenium bot behavior:
driver.get("http://127.0.0.1:5000/verify")
driver.find_element(By.ID, "captcha").send_keys("4")
driver.find_element(By.ID, "submit-btn").click()
```

**Expected behavioral flags:**
- ✗ No natural mouse movement (Selenium moves cursor in straight lines)
- ✗ Instant interaction (no reading time)
- ✗ No video watching
- ✗ Robotic click timing
- **Confidence: 20-40%**

---

### **For Attacker B (LLM + Vision Agent):**

**What to test:**
- Bot uses vision API to analyze video
- Tries to fake timing with delays
- May replay video once

**Expected behavioral flags:**
- ✗ Unusual mouse patterns (even if faked)
- ✗ Too consistent timing
- ✗ No natural hesitation
- ✗ Perfect typing rhythm
- **Confidence: 30-50%**

---

### **For Attacker C (Advanced AGI Emulator):**

**What to test:**
- Most sophisticated attacker
- May use pre-recorded human mouse movements
- Attempts to mimic human timing

**Expected behavioral flags:**
- May pass individual tests but...
- ✗ Inconsistencies between signals
- ✗ Unnatural correlation of events
- ✗ Too "perfect" in some metrics
- **Confidence: 50-70%** (borderline, may require tuning)

---

## 📊 How to View Results

### **Method 1: On-screen (if scrolling works)**
- Green box = Success
- Red box = Failure
- Shows Human Confidence, Video Answer, Final Score

### **Method 2: Browser Console**
```javascript
// Press F12, go to Console tab, paste:
document.getElementById('result-message').innerHTML
```

### **Method 3: Network Tab**
1. Press F12 → Network tab
2. Find `/validate-captcha` request
3. Click it → Response tab
4. See full JSON with all scores

---

## 🔧 Debugging

### **Common Issues:**

**Issue 1: "ModuleNotFoundError: No module named 'behavioral_analyzer'"**
- **Fix:** Make sure `app/behavioral_analyzer.py` exists
- **Fix:** Check import in routes.py: `from .behavioral_analyzer import analyze_behavior`

**Issue 2: "Network error" in browser**
- **Fix:** Check Flask is running
- **Fix:** Verify `/validate-captcha` accepts POST with JSON
- **Fix:** Check browser console for error messages

**Issue 3: Always shows 100% confidence**
- **Fix:** Verify behavioral data is being collected (check browser console)
- **Fix:** Add `console.log(behavioralData)` before submission
- **Fix:** Check if empty data returns default scores

**Issue 4: Can't see full results**
- **Fix:** Use browser console method above
- **Fix:** Check style.css has `overflow-y: auto;`

---

## 📈 What to Document for Report

### **1. Design Decisions:**
- Why behavioral tracking complements video CAPTCHA
- Which 5 behavioral dimensions chosen (mouse, clicks, timing, video, keystrokes)
- Why weighted scoring (60% video, 40% behavioral)

### **2. Implementation:**
- Architecture diagram showing data flow
- JavaScript tracking → Backend analysis → Combined scoring
- Decision matrix (correct answer + human behavior = pass)

### **3. Testing Results:**
Create a table like this:

| Test Scenario | Human Confidence | Video Answer | Final Score | Result | Flags |
|---------------|-----------------|--------------|-------------|--------|-------|
| Normal Human | 74-86% | ✓ | 89-94% | Pass | None |
| Attacker A (Selenium) | 25-35% | ✓ | 55-61% | Fail | Mouse, Timing |
| Attacker B (LLM) | 35-50% | ✓ | 61-70% | Borderline | Video, Rhythm |
| Attacker C (Advanced) | 50-70% | ✓ | 70-82% | Pass/Fail | TBD |
| Human Wrong Answer | 80% | ✗ | 32% | Retry | None |

### **4. Effectiveness Analysis:**
- Success rate: X% of humans pass
- False positive rate: Y% of humans flagged
- Bot detection rate: Z% of bots caught
- Which attacker type is hardest to detect

---

## 🎯 Tuning Parameters

If scores are too strict/lenient, adjust in `behavioral_analyzer.py`:

```python
# Line 12-18: Component weights
self.weights = {
    'mouse_movement': 0.25,    # Increase if mouse patterns important
    'click_pattern': 0.20,
    'timing': 0.25,
    'video_interaction': 0.20,  # Increase for video-heavy attacks
    'keystroke_rhythm': 0.10
}

# Line 278: Suspicion threshold
results['is_suspicious'] = overall_score < 50  # Adjust threshold

# Line 93: Velocity variance threshold
if velocity_variance < 100:  # Lower = stricter

# Line 163: Time to first interaction
if time_to_interact < 0.5:  # Increase for more lenient
```

And in `routes.py`:

```python
# Line 54-55: Combined scoring weights
final_score = (video_score * 0.6) + (human_confidence * 0.4)

# Line 58: Pass threshold  
if final_score >= 70 and video_correct:  # Adjust 70
```

---

## 📝 Quick Reference

### **Key Metrics Collected:**
- Mouse: position, velocity, curvature, pauses
- Clicks: timing, location, target elements
- Timing: first interaction, total time, activity density
- Video: play/pause/replay events, watch time
- Keystrokes: timing intervals, rhythm

### **Scoring Logic:**
```
Final Score = (Video Correctness × 60%) + (Human Confidence × 40%)

Pass if: Final Score ≥ 70% AND Video Correct
```

### **Key Files to Review:**
1. `behavioral_analyzer.py` - All detection logic
2. `verify.html` - Data collection JavaScript (line 93-263)
3. `routes.py` - Combined validation (line 43-113)

---

## ✅ Checklist for Testing

- [ ] Pulled branch and verified all files present
- [ ] Flask server starts without errors
- [ ] Can access login page (/)
- [ ] Can access verify page (/verify)
- [ ] Normal human test passes (70-90% confidence)
- [ ] Fast bot test fails (20-40% confidence)
- [ ] Minimal interaction test fails (suspicious flags)
- [ ] Wrong answer + human behavior allows retry
- [ ] Attacker A tested (document results)
- [ ] Attacker B tested (document results)
- [ ] Attacker C tested (document results)
- [ ] Screenshots of results saved
- [ ] Scores documented in spreadsheet

---

## 🆘 Need Help?

**Contact me if:**
- Scores don't make sense
- Attackers are passing when they shouldn't
- Humans are failing when they shouldn't
- Need help adjusting thresholds
- Questions about the analysis logic

**Debug first by:**
1. Checking browser console for JavaScript errors
2. Checking Flask terminal for Python errors
3. Using Network tab to see actual data sent/received
4. Logging behavioral data: `console.log(behavioralData)`

---

## 🎓 For Final Report

**Key points to emphasize:**
1. Behavioral tracking is **complementary**, not primary defense
2. Combined approach is more robust than either alone
3. Adaptive response based on confidence levels
4. Privacy-preserving (no actual content logged)
5. Tunable thresholds for different security levels
6. Clear separation between human and bot patterns

Good luck testing! 🚀
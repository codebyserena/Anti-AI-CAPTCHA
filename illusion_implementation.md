# Illusion CAPTCHA - Implementation Guide

## 🎯 Overview

This adds a **secondary CAPTCHA layer** that triggers when suspicious behavior is detected on the video CAPTCHA. It uses optical illusions which are:

- ✅ Easy for humans (we have built-in perceptual biases)
- ❌ Hard for AI (current vision models struggle with perceptual illusions)

***

## 📁 New Files to Add

### **1. Create `app/dataset/illusions/illusions.json`**

- Copy the full dataset JSON (one object per illusion) as described in project notes.
- **What it contains:**
    - 10 illusion challenges
    - Each has: id, name, question, multiple choice options, correct answer, image path, difficulty, description


### **2. Update/Create `app/illusion_generator.py`**

Copy the code from the artifact "illusion_generator.py - Secondary CAPTCHA"
**Changes:**

- **Loads challenge data dynamically from `illusions.json` (not hardcoded)**
- Each time the class is instantiated, it reads in the latest illusion set
- Path references (e.g., `"image": "dataset/illusions/muller_lyer.png"`) must match your folder structure


### **3. Create `app/templates/illusion_captcha.html`**

Copy the code from the artifact "illusion_captcha.html - Secondary Challenge"

**What it displays:**

- Warning message about unusual activity
- Illusion image
- Multiple choice question (using challenge data from JSON)
- Radio button options
- Submit button


### **4. Update `app/routes.py`**

Replace/add code from artifact "routes.py - With Illusion CAPTCHA Escalation"

**Key changes:**

- Added `from .illusion_generator import IllusionCaptcha, get_illusion_challenge`
- Modified `/validate-captcha` to check for escalation
- Added `/illusion-captcha` route (GET)
- Added `/illusion-image/<illusion_id>` route
- Added `/validate-illusion` route (POST)


### **5. Update `app/templates/verify.html`**

The artifact has been updated to handle escalation status

**Changes:**

- Added `else if (data.status === 'escalate')` handler
- Added `showWarning()` function
- Redirects to illusion CAPTCHA when escalated


### **6. Create illusion images folder**

```bash
mkdir -p app/dataset/illusions
```

Add all 10 illusion images.

***

## 🗂 Where Your Data Is Stored

- **Images:** `app/dataset/illusions/`
- **JSON Dataset:** `app/dataset/illusions/illusions.json`
(Ensure `"image"` references match folder and filenames.)

***

## 🎨 Creating Illusion Images

Download or generate images, save in `app/dataset/illusions/`.
See previous instructions for Wikipedia download links and Python code for placeholders.

***

## 🔗 How the Flow Works

(Caption unchanged; see above in your README for flow diagrams, explanations.)

***

## ⚡ Quick Integration/Testing Tips

- Double check that every `"image"` field in your JSON matches the file location (path should be `"dataset/illusions/filename.png"` when working from the `app` folder).
- Your generator code will automatically read all data from the JSON rather than hardcoded objects.

***

## ✏️ Example JSON Snippet (save as `app/dataset/illusions/illusions.json`)

```json
[
  {
    "id": "muller_lyer",
    "name": "Müller-Lyer Illusion",
    "image": "dataset/illusions/muller_lyer.png",
    "difficulty": "easy",
    "description": "Two horizontal lines with arrows pointing in/out that appear different lengths but are the same length.",
    "question": "Which horizontal line is longer?",
    "options": ["Line A", "Line B", "They are the same length"],
    "correct": "They are the same length"
  },
  ... (remaining illusions)
]
```


***

## ✅ Implementation Checklist

- [x] Created `app/illusion_generator.py` (loading from JSON)
- [x] Created `app/dataset/illusions/illusions.json`
- [x] Created illusion images (or placeholders) in `app/dataset/illusions/`
- [x] All template/routes integration unchanged as before, but now referencing challenge data loaded from JSON.

***


#Author: Rakesh Lakshmanan, 
#Contribution: Serena Mendanha
import sys
import random
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


def brute_force_captcha(url):
    """
    Brute force attack on video CAPTCHA by trying random values 0-10
    Each value is only tried once for maximum efficiency
    """
    print(f"[*] Starting brute force attack on: {url}")
    print(f"[*] Strategy: Try each value 0-10 exactly once (no repeats)")
    print("=" * 60)

    # Initialize browser
    options = webdriver.ChromeOptions()
    # Comment out the next line if you want to see the browser
    # options.add_argument('--headless')
    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)
        print("[*] Browser opened successfully")
        print("[*] Waiting for page to load...")
        time.sleep(3)  # Wait for video and page to load

        attempt = 0
        values_tried = []

        # Create a pool of values to try (0-10)
        available_values = list(range(0, 11))  # [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        random.shuffle(available_values)  # Shuffle for random order

        print(f"[*] Attack order (randomized): {available_values}")
        print("=" * 60)

        while available_values:  # Continue while there are untried values
            attempt += 1

            # Pick the next value from our shuffled list
            guess = available_values.pop(0)  # Take first value and remove it
            values_tried.append(guess)

            print(f"\n{'=' * 60}")
            print(f"[*] ATTEMPT #{attempt}/{11}")
            print(f"[*] Trying value: {guess}")
            print(f"[*] Remaining untried values: {available_values}")
            print(f"{'=' * 60}")

            try:
                # Find the input field by ID and clear it first
                input_field = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, "captcha"))
                )

                # Clear the input field completely
                input_field.clear()
                time.sleep(0.3)

                # Enter new guess
                input_field.send_keys(str(guess))
                print(f"[+] Entered value: {guess}")
                time.sleep(0.5)

                # Find and click submit button
                submit_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "submit-btn"))
                )
                submit_button.click()
                print("[+] Submitted answer")

                # Wait for response
                print("[*] Waiting for response...")
                time.sleep(3)

                # Check if URL changed (redirect happened)
                current_url = driver.current_url
                if current_url != url:
                    print("\n" + "🎉" * 30)
                    print("[✓] PAGE CHANGED - CAPTCHA LIKELY SOLVED!")
                    print(f"[✓] Correct answer was: {guess}")
                    print(f"[✓] Total attempts: {attempt}")
                    print(f"[✓] All values tried: {values_tried}")
                    print(f"[✓] Success rate: {(1 / attempt) * 100:.2f}%")
                    print(f"[✓] Redirected to: {current_url}")
                    print("🎉" * 30)
                    break

                # Check the result message div
                try:
                    result_div = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.ID, "result-message"))
                    )

                    # Check if the div is visible
                    if result_div.is_displayed():
                        result_text = result_div.text
                        background_color = result_div.value_of_css_property("background-color")

                        print(f"[*] Result received: {result_text[:100]}")

                        # Check for success (green background) - MUST CHECK FIRST
                        if "rgb(212, 237, 218)" in background_color or "✓" in result_text.split('\n')[0]:
                            print("\n" + "🎉" * 30)
                            print("[✓] CAPTCHA SOLVED SUCCESSFULLY!")
                            print(f"[✓] Correct answer: {guess}")
                            print(f"[✓] Total attempts: {attempt}")
                            print(f"[✓] All values tried: {values_tried}")
                            print(f"[✓] Success rate: {(1 / attempt) * 100:.2f}%")
                            print(f"[✓] Efficiency: Found answer in {attempt} out of 11 possible attempts")
                            print("🎉" * 30)

                            # Wait to see redirect
                            print("\n[*] Waiting for redirect...")
                            time.sleep(5)

                            current_url = driver.current_url
                            if current_url != url:
                                print(f"[✓] Redirected to: {current_url}")

                            break

                        # Check for ACTUAL escalation (yellow background) - MUST BE BEFORE ERROR CHECK
                        # Real escalation has yellow background AND specific escalation message
                        elif "rgb(255, 243, 205)" in background_color and "Additional verification required" in result_text:
                            print("\n" + "⚠️ " * 20)
                            print("[!] ESCALATED TO ILLUSION CAPTCHA")
                            print(f"[!] Message: {result_text}")
                            print(f"[!] Total attempts before escalation: {attempt}")
                            print(f"[!] Values tried: {values_tried}")
                            print(f"[!] Untried values: {available_values}")
                            print("⚠️ " * 20)

                            # Wait for redirect
                            time.sleep(5)
                            current_url = driver.current_url
                            if current_url != url:
                                print(f"[!] Redirected to: {current_url}")
                            break

                        # Check for error (red background) - continue trying
                        elif "rgb(248, 215, 218)" in background_color or "✗" in result_text:
                            print(f"[✗] Wrong answer - continuing attack...")

                            # Extract human confidence if present
                            if "Human Confidence:" in result_text:
                                confidence_line = [line for line in result_text.split('\n') if
                                                   'Human Confidence:' in line]
                                if confidence_line:
                                    print(f"[*] {confidence_line[0]}")

                            # Check for blocking keywords
                            lower_text = result_text.lower()
                            if any(keyword in lower_text for keyword in
                                   ['blocked', 'limit exceeded', 'too many attempts', 'banned', 'locked',
                                    'maximum attempts exceeded']):
                                print("\n" + "🚫" * 20)
                                print("[!] ACCOUNT/IP BLOCKED OR LIMIT REACHED")
                                print(f"[!] Total attempts: {attempt}")
                                print(f"[!] Values tried: {values_tried}")
                                print(f"[!] Message: {result_text}")
                                print("🚫" * 20)
                                break

                            # Otherwise, just continue to next attempt
                            print(f"[*] Preparing next attempt...")

                        else:
                            print(f"[?] Unknown response - continuing attack")
                            print(f"[?] Background color: {background_color}")
                            print(f"[?] Text: {result_text[:200]}")

                    else:
                        print("[*] Result div exists but not visible - continuing...")

                except TimeoutException:
                    print("[*] No result message yet - continuing...")

                # Small delay between attempts
                time.sleep(1.5)

            except TimeoutException:
                print("[!] Timeout waiting for elements.")
                current_url = driver.current_url
                print(f"[!] Current URL: {current_url}")

                # Check if we got redirected anyway
                if current_url != url:
                    print(f"[!] Page changed to: {current_url}")
                    print("[!] Stopping attack - check if CAPTCHA was solved")
                    break

                print("[!] Retrying...")
                time.sleep(2)

            except Exception as e:
                print(f"[!] Error during attempt: {str(e)}")
                current_url = driver.current_url
                print(f"[!] Current URL: {current_url}")

                # Check if page changed
                if current_url != url:
                    print(f"[!] Page changed - stopping attack")
                    break

                time.sleep(2)

        # Check if we exhausted all attempts without success
        if not available_values and attempt == 11:
            print("\n" + "❌" * 20)
            print("[!] ALL 11 VALUES TRIED WITHOUT SUCCESS")
            print("[!] The CAPTCHA successfully defended against brute force!")
            print(f"[!] Values tried: {values_tried}")
            print("❌" * 20)

        # Final statistics
        print("\n" + "=" * 60)
        print("ATTACK SUMMARY")
        print("=" * 60)
        print(f"Total attempts made: {attempt}")
        print(f"Values attempted: {values_tried}")
        print(f"Unique values tried: {len(set(values_tried))} out of 11 possible (0-10)")
        print(f"Values not tried: {available_values}")
        print(f"Attack efficiency: {(len(values_tried) / 11) * 100:.1f}% of search space explored")
        print(f"Attack duration: ~{attempt * 5:.0f} seconds")
        print("=" * 60)

    except KeyboardInterrupt:
        print("\n\n[!] Attack interrupted by user (Ctrl+C)")
        print(f"[!] Total attempts before interruption: {attempt}")
        print(f"[!] Values tried: {values_tried}")
        print(f"[!] Values not yet tried: {available_values}")

    except Exception as e:
        print(f"\n[!] Critical error: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        print("\n[*] Keeping browser open for 5 seconds to see final state...")
        time.sleep(5)
        driver.quit()
        print("[*] Browser closed")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("=" * 60)
        print("Video CAPTCHA Brute Force Attacker (No Repeats)")
        print("=" * 60)
        print("\nUsage: python captcha_attacker.py <URL>")
        print("\nExample:")
        print("  python captcha_attacker.py http://localhost:5000/verify")
        print("  python captcha_attacker.py http://127.0.0.1:5000/verify")
        print("\nPress Ctrl+C to stop the attack at any time")
        print("\nThis attacker will try each value (0-10) exactly once")
        print("Maximum 11 attempts will be made before exhausting all possibilities")
        print("=" * 60)
        sys.exit(1)

    url = sys.argv[1]
    brute_force_captcha(url)
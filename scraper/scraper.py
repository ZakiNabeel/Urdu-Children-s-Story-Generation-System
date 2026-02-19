from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import time
import os

# UPDATED TARGET: The Main "Urdu Stories" Category
# This contains all subcategories (Kids, Social, Moral, etc.)
# This ensures we get enough volume to hit the 200 mark.
BASE_URL = "https://www.urduzone.net/category/urdu-stories/page/{}/"

def main():
    print("--- Launching Chrome (Expanded Search) ---")
    
    options = webdriver.ChromeOptions()
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.maximize_window()
    
    all_story_links = []

    try:
        # --- PHASE 1: COLLECT LINKS ---
        print("\n--- Phase 1: Collecting Links ---")
        
        # Increased range: Pages 1 to 20
        # This should yield 20 * 10 = ~200+ stories
        for page_num in range(1, 21):
            url = BASE_URL.format(page_num)
            print(f"visiting: {url}")
            driver.get(url)
            time.sleep(3) 
            
            # Find links
            articles = driver.find_elements(By.CLASS_NAME, 'entry-title')
            
            found_on_page = 0
            for article in articles:
                try:
                    link_element = article.find_element(By.TAG_NAME, 'a')
                    href = link_element.get_attribute('href')
                    if href and href not in all_story_links:
                        all_story_links.append(href)
                        found_on_page += 1
                except:
                    continue
            
            print(f" -> Found {found_on_page} stories. Total: {len(all_story_links)}")
            
            # Stop if we have enough
            if len(all_story_links) >= 250:
                print("Target link count reached!")
                break

        # --- PHASE 2: SCRAPE CONTENT ---
        print(f"\n--- Phase 2: Scraping {len(all_story_links)} Stories ---")
        
        new_stories = []
        
        for i, link in enumerate(all_story_links):
            # Cap at 250 to be safe
            if len(new_stories) >= 250:
                break
                
            print(f"[{i+1}/{len(all_story_links)}] {link}")
            try:
                driver.get(link)
                time.sleep(1.5) # Slightly faster
                
                # Brute Force Extraction
                all_paragraphs = driver.find_elements(By.TAG_NAME, 'p')
                
                story_fragments = []
                for p in all_paragraphs:
                    text = p.text.strip()
                    # Filter for Urdu and Length
                    if len(text) > 30 and any('\u0600' <= char <= '\u06FF' for char in text):
                        story_fragments.append(text)
                
                full_text = "\n".join(story_fragments)
                
                if len(full_text) > 500: # Ensure it's a substantial story
                    new_stories.append(full_text)
                    print(f" -> Success! ({len(full_text)} chars)")
                else:
                    print(" -> Skipped (Too short)")
                    
            except Exception as e:
                print(f" -> Error: {e}")

        # --- SAVE (APPEND MODE) ---
        # We use "a" (append) so we add to your existing 32 stories instead of deleting them.
        print(f"\nSaving {len(new_stories)} NEW stories...")
        
        # Check if file exists to handle the separator correctly
        file_mode = "a" if os.path.exists("raw_urdu_stories.txt") else "w"
        prefix = "\n<STORY_BOUNDARY>\n" if file_mode == "a" else ""
        
        with open("raw_urdu_stories.txt", file_mode, encoding="utf-8") as f:
            f.write(prefix + "\n<STORY_BOUNDARY>\n".join(new_stories))
            
        print(f"DONE! You should now have plenty of stories in raw_urdu_stories.txt")

    finally:
        driver.quit()

if __name__ == "__main__":
    main()
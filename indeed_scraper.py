import asyncio
import pandas as pd
from playwright.async_api import async_playwright
import random

async def scrape_jobs():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,  # Set to True once working
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
            ]
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
        )
        
        page = await context.new_page()
        
        job_title_query = "Data Analyst"
        search_url = f"https://www.indeed.com/jobs?q={job_title_query.replace(' ', '+')}"
        
        print(f"Navigating to {search_url}...")
        
        try:
            await page.goto(search_url, timeout=30000)
            await asyncio.sleep(random.uniform(2, 4))
            
            all_jobs = []
            page_count = 0
            max_pages = 3  # Start with fewer pages
            
            while page_count < max_pages:
                try:
                    print(f"Scraping page {page_count + 1}...")
                    
                    # Wait for job listings using the working selector
                    await page.wait_for_selector('.job_seen_beacon', timeout=15000)
                    
                    # Get all job cards using the working selector
                    job_cards = await page.locator('.job_seen_beacon').all()
                    print(f"Found {len(job_cards)} job cards")
                    
                    for i, job_card in enumerate(job_cards):
                        try:
                            title = None
                            company = None
                            location = None
                            salary = None
                            
                            # Extract job title - try multiple approaches
                            try:
                                # Method 1: Look for jobTitle class within the card
                                title_element = job_card.locator('.jobTitle a').first
                                if await title_element.count() > 0:
                                    title = await title_element.get_attribute('title')
                                    if not title:
                                        title = await title_element.inner_text()
                            except:
                                try:
                                    # Method 2: Look for any h2 with a link
                                    title_element = job_card.locator('h2 a').first
                                    if await title_element.count() > 0:
                                        title = await title_element.get_attribute('title') or await title_element.inner_text()
                                except:
                                    pass
                            
                            # Extract company name
                            try:
                                # Method 1: Look for company name span
                                company_element = job_card.locator('span[data-testid="company-name"]').first
                                if await company_element.count() > 0:
                                    company = await company_element.inner_text()
                                else:
                                    # Method 2: Look for companyName class
                                    company_element = job_card.locator('.companyName').first
                                    if await company_element.count() > 0:
                                        company = await company_element.inner_text()
                            except:
                                pass
                            
                            # Extract location
                            try:
                                # Method 1: Look for location test id
                                location_element = job_card.locator('[data-testid="job-location"]').first
                                if await location_element.count() > 0:
                                    location = await location_element.inner_text()
                                else:
                                    # Method 2: Look for companyLocation class
                                    location_element = job_card.locator('.companyLocation').first
                                    if await location_element.count() > 0:
                                        location = await location_element.inner_text()
                            except:
                                pass
                            
                            # Extract salary (if available)
                            try:
                                salary_element = job_card.locator('.salary-snippet, .estimated-salary').first
                                if await salary_element.count() > 0:
                                    salary = await salary_element.inner_text()
                            except:
                                pass
                            
                            # Only add if we have at least title
                            if title and title.strip():
                                job_data = {
                                    'Job Title': title.strip(),
                                    'Company': company.strip() if company else 'Not specified',
                                    'Location': location.strip() if location else 'Not specified',
                                    'Salary': salary.strip() if salary else 'Not specified'
                                }
                                all_jobs.append(job_data)
                                print(f"✓ Job {len(all_jobs)}: {title} at {company or 'Unknown Company'}")
                            else:
                                print(f"✗ Skipped job {i+1}: No title found")
                            
                        except Exception as e:
                            print(f"✗ Error scraping job {i+1}: {str(e)[:100]}")
                            continue
                    
                    print(f"Scraped {len([j for j in all_jobs if 'page' not in j])} jobs from page {page_count + 1}")
                    
                    # Look for next page button
                    next_button_found = False
                    next_selectors = [
                        'a[aria-label="Next Page"]',
                        'a[aria-label="Next"]', 
                        '.np:last-child'
                    ]
                    
                    for selector in next_selectors:
                        try:
                            next_button = page.locator(selector).first
                            if await next_button.count() > 0 and await next_button.is_visible():
                                print("Clicking next page...")
                                await next_button.click()
                                await asyncio.sleep(random.uniform(3, 5))
                                next_button_found = True
                                break
                        except Exception as e:
                            continue
                    
                    if not next_button_found:
                        print("No next page button found. Ending scrape.")
                        break
                    
                    page_count += 1
                    
                except Exception as e:
                    print(f"Error on page {page_count + 1}: {e}")
                    break
            
        except Exception as e:
            print(f"Navigation error: {e}")
        
        finally:
            await browser.close()
        
        # Save and display results
        if all_jobs:
            df = pd.DataFrame(all_jobs)
            # Remove duplicates based on title and company
            df = df.drop_duplicates(subset=['Job Title', 'Company'], keep='first')
            
            # Save to CSV
            df.to_csv("data_analyst_jobs.csv", index=False, encoding='utf-8-sig')
            
            print(f"\n🎉 SUCCESS! Scraped {len(df)} unique jobs")
            print("📁 Data saved to: data_analyst_jobs.csv")
            
            # Display summary
            print(f"\n📊 SUMMARY:")
            print(f"Total jobs scraped: {len(df)}")
            print(f"Jobs with salary info: {len(df[df['Salary'] != 'Not specified'])}")
            print(f"Unique companies: {df['Company'].nunique()}")
            
            # Show first few jobs
            print(f"\n📋 First 5 jobs:")
            for idx, row in df.head().iterrows():
                print(f"{idx+1}. {row['Job Title']} at {row['Company']} - {row['Location']}")
        else:
            print("❌ No jobs were scraped")

if __name__ == "__main__":
    asyncio.run(scrape_jobs())
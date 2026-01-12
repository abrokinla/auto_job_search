#!/usr/bin/env python3
"""
Job scraping script to run locally.
Scrapes job boards and sends results to the Job Search API.
"""

import requests
import json
import time
from datetime import datetime
from typing import List, Dict
from bs4 import BeautifulSoup
import re
from dataclasses import dataclass

@dataclass
class ScrapedJob:
    title: str
    company: str
    url: str
    location: str = ""
    description: str = ""
    visa_sponsor: bool = False
    is_remote: bool = False
    region_support: str = ""

class JobScraper:
    def __init__(self, api_base_url: str = "https://your-render-app.onrender.com/api/v1"):
        self.api_base_url = api_base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def scrape_all_sources(self) -> List[ScrapedJob]:
        """Scrape jobs from all configured sources"""
        all_jobs = []

        # LinkedIn Jobs
        try:
            linkedin_jobs = self.scrape_linkedin()
            all_jobs.extend(linkedin_jobs)
            print(f"Found {len(linkedin_jobs)} jobs from LinkedIn")
        except Exception as e:
            print(f"LinkedIn scraping failed: {e}")

        # Indeed
        try:
            indeed_jobs = self.scrape_indeed()
            all_jobs.extend(indeed_jobs)
            print(f"Found {len(indeed_jobs)} jobs from Indeed")
        except Exception as e:
            print(f"Indeed scraping failed: {e}")

        # We Work Remotely
        try:
            wwr_jobs = self.scrape_we_work_remotely()
            all_jobs.extend(wwr_jobs)
            print(f"Found {len(wwr_jobs)} jobs from We Work Remotely")
        except Exception as e:
            print(f"We Work Remotely scraping failed: {e}")

        return all_jobs

    def scrape_linkedin(self) -> List[ScrapedJob]:
        """Scrape LinkedIn Jobs"""
        jobs = []
        # Note: LinkedIn scraping is complex due to anti-bot measures
        # This is a simplified example - you may need Selenium for full implementation

        search_url = "https://www.linkedin.com/jobs/search/?keywords=data%20scientist&location=Remote"
        response = self.session.get(search_url)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            job_cards = soup.find_all('div', class_='job-search-card')

            for card in job_cards[:10]:  # Limit to 10 for demo
                try:
                    title_elem = card.find('h3', class_='job-search-card__title')
                    company_elem = card.find('h4', class_='job-search-card__subtitle')
                    link_elem = card.find('a', class_='job-search-card__link')

                    if title_elem and company_elem and link_elem:
                        title = title_elem.get_text().strip()
                        company = company_elem.get_text().strip()
                        url = link_elem['href']

                        # Check for our criteria
                        job_text = f"{title} {company}".lower()
                        visa_sponsor = 'visa' in job_text or 'sponsor' in job_text
                        is_remote = 'remote' in job_text

                        jobs.append(ScrapedJob(
                            title=title,
                            company=company,
                            url=url,
                            visa_sponsor=visa_sponsor,
                            is_remote=is_remote,
                            region_support="Worldwide" if 'worldwide' in job_text else ""
                        ))
                except Exception as e:
                    continue

        return jobs

    def scrape_indeed(self) -> List[ScrapedJob]:
        """Scrape Indeed jobs"""
        jobs = []

        search_url = "https://ng.indeed.com/jobs?q=data+scientist&remotejob=1"
        response = self.session.get(search_url)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            job_cards = soup.find_all('div', class_='job_seen_beacon')

            for card in job_cards[:10]:
                try:
                    title_elem = card.find('h2', class_='jobTitle')
                    company_elem = card.find('span', class_='companyName')
                    link_elem = card.find('a', class_='jcs-JobTitle')

                    if title_elem and company_elem and link_elem:
                        title = title_elem.get_text().strip()
                        company = company_elem.get_text().strip()
                        url = f"https://ng.indeed.com{link_elem['href']}"

                        # Get description snippet
                        desc_elem = card.find('div', class_='job-snippet')
                        description = desc_elem.get_text().strip() if desc_elem else ""

                        # Check criteria
                        job_text = f"{title} {company} {description}".lower()
                        visa_sponsor = 'visa' in job_text or 'sponsor' in job_text
                        is_remote = 'remote' in job_text
                        region_support = "Africa" if 'africa' in job_text or 'nigeria' in job_text else ""

                        jobs.append(ScrapedJob(
                            title=title,
                            company=company,
                            description=description,
                            url=url,
                            visa_sponsor=visa_sponsor,
                            is_remote=is_remote,
                            region_support=region_support
                        ))
                except Exception as e:
                    continue

        return jobs

    def scrape_we_work_remotely(self) -> List[ScrapedJob]:
        """Scrape We Work Remotely"""
        jobs = []

        search_url = "https://weworkremotely.com/remote-jobs/search?term=data"
        response = self.session.get(search_url)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            job_listings = soup.find_all('li', class_='feature')

            for listing in job_listings[:10]:
                try:
                    title_elem = listing.find('span', class_='title')
                    company_elem = listing.find('span', class_='company')
                    link_elem = listing.find('a')

                    if title_elem and company_elem and link_elem:
                        title = title_elem.get_text().strip()
                        company = company_elem.get_text().strip()
                        url = f"https://weworkremotely.com{link_elem['href']}"

                        # Get description
                        desc_elem = listing.find('span', class_='date')
                        description = desc_elem.get_text().strip() if desc_elem else ""

                        # We Work Remotely is all remote jobs
                        job_text = f"{title} {company} {description}".lower()
                        visa_sponsor = 'visa' in job_text or 'sponsor' in job_text
                        region_support = "Worldwide" if 'worldwide' in job_text else "Remote"

                        jobs.append(ScrapedJob(
                            title=title,
                            company=company,
                            description=description,
                            url=url,
                            visa_sponsor=visa_sponsor,
                            is_remote=True,
                            region_support=region_support
                        ))
                except Exception as e:
                    continue

        return jobs

    def send_jobs_to_api(self, jobs: List[ScrapedJob]) -> Dict:
        """Send scraped jobs to the API"""
        # Filter jobs that match our criteria
        filtered_jobs = [
            job for job in jobs
            if job.visa_sponsor or job.is_remote or ('africa' in job.region_support.lower() or 'nigeria' in job.region_support.lower() or 'emea' in job.region_support.lower())
        ]

        if not filtered_jobs:
            return {"message": "No jobs match the criteria", "count": 0}

        # Convert to API format
        job_data = [
            {
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "description": job.description,
                "url": job.url,
                "visa_sponsor": job.visa_sponsor,
                "is_remote": job.is_remote,
                "region_support": job.region_support
            }
            for job in filtered_jobs
        ]

        # Send to API
        try:
            response = self.session.post(
                f"{self.api_base_url}/jobs/bulk",
                json=job_data,
                headers={'Content-Type': 'application/json'}
            )

            if response.status_code == 200:
                result = response.json()
                print(f"Successfully sent {len(job_data)} jobs to API")
                return result
            else:
                print(f"API request failed: {response.status_code} - {response.text}")
                return {"error": f"API request failed: {response.status_code}"}

        except Exception as e:
            print(f"Error sending jobs to API: {e}")
            return {"error": str(e)}

def main():
    """Main scraping function"""
    print("Starting job scraping...")

    # Initialize scraper with your Render app URL
    scraper = JobScraper(api_base_url="https://your-render-app.onrender.com/api/v1")

    # Scrape jobs
    jobs = scraper.scrape_all_sources()
    print(f"Total jobs scraped: {len(jobs)}")

    # Send to API
    result = scraper.send_jobs_to_api(jobs)
    print(f"API response: {result}")

    print("Scraping completed!")

if __name__ == "__main__":
    main()

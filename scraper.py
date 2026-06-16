import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

def scrape_with_retry(url, max_retries=3, timeout=10):
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            return response
        except (requests.exceptions.RequestException, requests.exceptions.Timeout) as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(2 * (attempt + 1))
    return None

# Tech job sites
def scrape_remoteok(keyword):
    jobs = []
    try:
        response = scrape_with_retry("https://remoteok.com/api")
        if response:
            data = response.json()
            for job in data[1:]:
                if keyword.lower() in job['position'].lower():
                    jobs.append({
                        "Title": job["position"],
                        "Company": job["company"],
                        "Location": job.get("location", "Remote"),
                        "URL": "https://remoteok.com" + job["url"],
                        "Source": "RemoteOK",
                        "Date": datetime.now().strftime("%Y-%m-%d"),
                        "Salary": job.get("salary", "Not specified")
                    })
    except Exception as e:
        print(f"RemoteOK error: {e}")
    return jobs

def scrape_weworkremotely(keyword):
    jobs = []
    try:
        url = f"https://weworkremotely.com/remote-jobs/search?term={keyword}"
        response = scrape_with_retry(url)
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            for section in soup.find_all("section", class_="jobs"):
                for li in section.find_all("li", class_=lambda x: x != "view-all"):
                    anchor = li.find("a", href=True)
                    if anchor:
                        job_url = "https://weworkremotely.com" + anchor["href"]
                        company = li.find("span", class_="company")
                        title = li.find("span", class_="title")
                        if title and keyword.lower() in title.text.lower():
                            jobs.append({
                                "Title": title.text.strip(),
                                "Company": company.text.strip() if company else "Not specified",
                                "Location": "Remote",
                                "URL": job_url,
                                "Source": "We Work Remotely",
                                "Date": datetime.now().strftime("%Y-%m-%d"),
                                "Salary": "Not specified"
                            })
    except Exception as e:
        print(f"We Work Remotely error: {e}")
    return jobs

# General job sites
def scrape_indeed(keyword):
    jobs = []
    try:
        url = f"https://www.indeed.com/jobs?q={keyword}&l=remote"
        response = scrape_with_retry(url)
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            for job in soup.find_all("div", class_="job_seen_beacon"):
                title = job.find("h2", class_="jobTitle")
                company = job.find("span", class_="companyName")
                location = job.find("div", class_="companyLocation")
                salary = job.find("div", class_="salary-snippet")
                link = job.find("a")
                if title:
                    jobs.append({
                        "Title": title.text.strip(),
                        "Company": company.text.strip() if company else "Not specified",
                        "Location": location.text.strip() if location else "Remote",
                        "URL": "https://www.indeed.com" + link["href"],
                        "Source": "Indeed",
                        "Date": datetime.now().strftime("%Y-%m-%d"),
                        "Salary": salary.text.strip() if salary else "Not specified"
                    })
    except Exception as e:
        print(f"Indeed error: {e}")
    return jobs

def scrape_linkedin(keyword):
    jobs = []
    try:
        url = f"https://www.linkedin.com/jobs/search/?keywords={keyword}&location=Remote"
        response = scrape_with_retry(url)
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            for job in soup.find_all("div", class_="base-card"):
                title = job.find("h3", class_="base-search-card__title")
                company = job.find("h4", class_="base-search-card__subtitle")
                location = job.find("span", class_="job-search-card__location")
                link = job.find("a", class_="base-card__full-link")
                if title and link:
                    jobs.append({
                        "Title": title.text.strip(),
                        "Company": company.text.strip() if company else "Not specified",
                        "Location": location.text.strip() if location else "Remote",
                        "URL": link["href"],
                        "Source": "LinkedIn",
                        "Date": datetime.now().strftime("%Y-%m-%d"),
                        "Salary": "Not specified"
                    })
    except Exception as e:
        print(f"LinkedIn error: {e}")
    return jobs

# Creative jobs
def scrape_creativejobs(keyword):
    jobs = []
    try:
        url = "https://creativejobs.com/gig-listings/"
        response = scrape_with_retry(url)
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            for job in soup.find_all("article", class_="job-card"):
                title = job.find("h3", class_="job-card__title")
                company = job.find("div", class_="job-card__company")
                location = job.find("div", class_="job-card__location")
                link = job.find("a", class_="job-card__link")
                if title and keyword.lower() in title.text.lower():
                    jobs.append({
                        "Title": title.text.strip(),
                        "Company": company.text.strip() if company else "Not specified",
                        "Location": location.text.strip() if location else "Remote",
                        "URL": "https://creativejobs.com" + link["href"],
                        "Source": "Creative Jobs",
                        "Date": datetime.now().strftime("%Y-%m-%d"),
                        "Salary": "Not specified"
                    })
    except Exception as e:
        print(f"Creative Jobs error: {e}")
    return jobs

# Healthcare jobs
def scrape_healthcareers(keyword):
    jobs = []
    try:
        url = f"https://www.healthcareers.nhs.uk/job-search?keywords={keyword}&location=remote"
        response = scrape_with_retry(url)
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            for job in soup.find_all("div", class_="nhsuk-card"):
                title = job.find("h3", class_="nhsuk-card__heading")
                company = job.find("p", class_="nhsuk-card__metadata")
                location = job.find("li", class_="nhsuk-tag")
                link = job.find("a")
                if title:
                    jobs.append({
                        "Title": title.text.strip(),
                        "Company": company.text.strip() if company else "NHS",
                        "Location": location.text.strip() if location else "Remote",
                        "URL": "https://www.healthcareers.nhs.uk" + link["href"],
                        "Source": "NHS Health Careers",
                        "Date": datetime.now().strftime("%Y-%m-%d"),
                        "Salary": "Not specified"
                    })
    except Exception as e:
        print(f"Health Careers error: {e}")
    return jobs

def scrape_all_jobs(keyword="python"):
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [
            executor.submit(scrape_remoteok, keyword),
            executor.submit(scrape_weworkremotely, keyword),
            executor.submit(scrape_indeed, keyword),
            executor.submit(scrape_linkedin, keyword),
            executor.submit(scrape_creativejobs, keyword),
            executor.submit(scrape_healthcareers, keyword)
        ]
        
        results = []
        for future in futures:
            try:
                results.extend(future.result())
            except Exception as e:
                print(f"Error in scraping thread: {e}")
                
    return results
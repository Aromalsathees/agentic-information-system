import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

URL = "https://technopark.in/job-search"


def fetch_technopark_jobs():

    jobs = []

    try:
        response = requests.get(URL, timeout=20)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        links = soup.find_all("a", href=True)

        for link in links:

            title = link.get_text(strip=True)

            if not title:
                continue

            job_url = urljoin(URL, link["href"])

            jobs.append({
                "title": title,
                "company": "Not specified",
                "location": "Trivandrum, Kerala",
                "description": "",
                "source": "Technopark",
                "phase": "Technopark",
                "category": "OLDER",
                "status": "ACTIVE",
                "job_link": job_url
            })

        return jobs

    except Exception as error:
        print("Technopark error:", error)
        return []
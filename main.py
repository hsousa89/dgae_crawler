#!/usr/bin/env python3

import argparse
import csv
import logging
import os
import random
import time

from pathlib import Path
from urllib.parse import urljoin, urldefrag, urlparse

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ------------------------------------------------------------
# Configuration
# ------------------------------------------------------------

BASE = "https://www.dgae.medu.pt"

LANDING_PAGES = {
    "concurso-interno":
        "/informacao-consolidada/concurso-interno",

    "concurso-externo":
        "/informacao-consolidada/concurso-externo",

    "concurso-externo-extraordinario":
        "/informacao-consolidada/concurso-externo-extraordinario",

    "contratacao-inicial":
        "/informacao-consolidada/contratacao-inicial",

    "mobilidade-interna":
        "/informacao-consolidada/mobilidade-interna",

    "reserva-de-recrutamento":
        "/informacao-consolidada/reserva-de-recrutamento",
}


CSV_FILE = Path("dgae_pdfs.csv")
DONE_FILE = Path("processed_sections.txt")
FAILED_FILE = Path("failed_urls.csv")
LOG_FILE = Path("crawler.log")


REQUEST_DELAY = (0.5, 1.5)

TIMEOUT = 30


# ------------------------------------------------------------
# Logging
# ------------------------------------------------------------

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


# ------------------------------------------------------------
# HTTP
# ------------------------------------------------------------

session = requests.Session()

session.headers.update({
    "User-Agent":
        "Mozilla/5.0 (DGAE archival crawler)"
})


retry = Retry(
    total=4,
    backoff_factor=2,
    status_forcelist=[
        429,
        500,
        502,
        503,
        504,
    ],
    allowed_methods=[
        "GET",
    ],
)


adapter = HTTPAdapter(
    max_retries=retry
)


session.mount(
    "https://",
    adapter
)


def request(url):

    time.sleep(
        random.uniform(*REQUEST_DELAY)
    )

    try:

        r = session.get(
            url,
            timeout=TIMEOUT,
            allow_redirects=True,
            verify=True,
        )

        r.raise_for_status()

        return r.url, r.text


    except requests.exceptions.SSLError:

        # Old archive links
        if "dgae.mec.pt" in url:

            r = session.get(
                url,
                timeout=TIMEOUT,
                allow_redirects=True,
                verify=False,
            )

            r.raise_for_status()

            return r.url, r.text

        raise



    except Exception as e:

        logging.error(
            "FAILED %s : %s",
            url,
            e
        )

        save_failure(
            url,
            str(e)
        )

        return None, None



# ------------------------------------------------------------
# Persistence
# ------------------------------------------------------------

def load_done():

    if not DONE_FILE.exists():
        return set()

    return {
        x.strip()
        for x in DONE_FILE.read_text().splitlines()
        if x.strip()
    }


def mark_done(url):

    with DONE_FILE.open(
        "a",
        encoding="utf-8"
    ) as f:

        f.write(url + "\n")



def load_existing_pdf_urls():

    if not CSV_FILE.exists():
        return set()

    with CSV_FILE.open(
        encoding="utf-8"
    ) as f:

        return {
            row["resolved_pdf_url"]
            for row in csv.DictReader(f)
        }



def save_failure(url, error):

    exists = FAILED_FILE.exists()

    with FAILED_FILE.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.writer(f)

        if not exists:
            writer.writerow(
                [
                    "url",
                    "error"
                ]
            )

        writer.writerow(
            [
                url,
                error
            ]
        )



# ------------------------------------------------------------
# URL helpers
# ------------------------------------------------------------

def normalize_url(url):

    url, _ = urldefrag(
        url.strip()
    )

    parsed = urlparse(url)

    return parsed._replace(
        path=parsed.path.rstrip("/")
    ).geturl()



# ------------------------------------------------------------
# HTML extraction
# ------------------------------------------------------------

def links(url):

    final, html = request(url)

    if not html:
        return []


    soup = BeautifulSoup(
        html,
        "html.parser"
    )


    result = []


    for a in soup.find_all(
        "a",
        href=True
    ):

        text = " ".join(
            a.get_text(
                " ",
                strip=True
            ).split()
        )


        href = normalize_url(
            urljoin(
                final,
                a["href"]
            )
        )


        result.append(
            (
                text,
                href
            )
        )


    return result



def pdf_links(url):

    result = []

    for text, href in links(url):

        if ".pdf" in href.lower():

            result.append(
                (
                    text,
                    href
                )
            )

    return result



# ------------------------------------------------------------
# Discovery
# ------------------------------------------------------------

def find_year_pages(url):

    found = set()

    for text, href in links(url):

        if (
            "/informacao-consolidada/"
            in href
            and href != url
        ):

            found.add(
                (
                    text,
                    href
                )
            )

    return found



def find_list_pages(
    category,
    url
):

    found = set()


    for text, href in links(url):

        low = text.lower()


        if category == "reserva-de-recrutamento":

            if (
                "reserva de recrutamento"
                in low
            ):

                found.add(
                    (
                        text,
                        href
                    )
                )


        else:

            if (
                "lista definitiva"
                in low
            ):

                found.add(
                    (
                        text,
                        href
                    )
                )


    return found



# ------------------------------------------------------------
# Main crawl
# ------------------------------------------------------------

def crawl():

    processed = load_done()

    seen_pdf = load_existing_pdf_urls()


    new_csv = not CSV_FILE.exists()


    with CSV_FILE.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as f:


        writer = csv.DictWriter(
            f,
            fieldnames=[
                "category",
                "school_year",
                "section",
                "source_page",
                "resolved_page",
                "pdf_text",
                "pdf_url",
                "resolved_pdf_url",
            ]
        )


        if new_csv:

            writer.writeheader()



        for category, path in LANDING_PAGES.items():

            landing = urljoin(
                BASE,
                path
            )


            print(
                "\nCATEGORY:",
                category
            )


            for year_text, year_url in find_year_pages(landing):


                print(
                    " YEAR:",
                    year_text
                )


                for section_text, section_url in find_list_pages(
                    category,
                    year_url
                ):


                    if section_url in processed:

                        print(
                            "  SKIP:",
                            section_text
                        )

                        continue



                    print(
                        "  SECTION:",
                        section_text
                    )


                    resolved, _ = request(
                        section_url
                    )


                    if not resolved:
                        continue



                    for pdf_text, pdf_url in pdf_links(
                        section_url
                    ):


                        pdf_url = normalize_url(
                            pdf_url
                        )


                        final_pdf, _ = request(
                            pdf_url
                        )


                        if not final_pdf:
                            continue


                        final_pdf = normalize_url(
                            final_pdf
                        )


                        if final_pdf in seen_pdf:

                            continue



                        writer.writerow({

                            "category":
                                category,

                            "school_year":
                                year_text,

                            "section":
                                section_text,

                            "source_page":
                                section_url,

                            "resolved_page":
                                resolved,

                            "pdf_text":
                                pdf_text,

                            "pdf_url":
                                pdf_url,

                            "resolved_pdf_url":
                                final_pdf,

                        })


                        f.flush()


                        seen_pdf.add(
                            final_pdf
                        )


                    mark_done(
                        section_url
                    )

                    processed.add(
                        section_url
                    )



# ------------------------------------------------------------
# Entry point
# ------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--fresh",
        action="store_true",
        help="ignore previous checkpoints"
    )

    args = parser.parse_args()


    if args.fresh:

        if DONE_FILE.exists():
            DONE_FILE.unlink()

        if CSV_FILE.exists():
            CSV_FILE.unlink()


    crawl()



if __name__ == "__main__":

    main()
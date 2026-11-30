from playwright.sync_api import sync_playwright
import os
import time
import logging

logger = logging.getLogger(__name__)

# Set Playwright browsers path for container environments
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/ms-playwright")


def save_html_as_pdf(html_content, output_path, max_retries=3):
    """Render an HTML string to PDF using Playwright (no HTTP round-trip needed)."""
    last_error = None
    total_start = time.time()

    for attempt in range(max_retries):
        attempt_start = time.time()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=[
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-gpu',
                        '--no-first-run',
                        '--no-zygote',
                        '--single-process'
                    ]
                )
                page = browser.new_page()

                # Set base URL so relative links to static assets resolve
                page.set_content(
                    html_content,
                    wait_until="networkidle",
                    timeout=30000
                )

                page.pdf(
                    path=output_path,
                    format="A4",
                    print_background=True,
                    margin={
                        "top": "10mm",
                        "bottom": "10mm",
                        "left": "10mm",
                        "right": "10mm"
                    }
                )
                browser.close()

                # Verify PDF was generated and is not empty
                if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
                    logger.info(f"PDF generation success: {output_path}, attempt={attempt+1}, duration={time.time() - attempt_start:.2f}s, size={os.path.getsize(output_path)} bytes")
                    return  # Success
                else:
                    raise ValueError(f"Generated PDF is empty or too small: {output_path}")

        except Exception as e:
            last_error = e
            logger.warning(f"PDF generation attempt {attempt + 1} failed: duration={time.time() - attempt_start:.2f}s, error={type(e).__name__}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            continue

    total_duration = time.time() - total_start
    logger.error(f"PDF generation failed after {max_retries} attempts: {output_path}, total_duration={total_duration:.2f}s, last_error={last_error}")
    raise last_error


def generate_telugu_pdf(filename, complaint_id, html_content):
    """Generate Telugu PDF for a complaint from rendered HTML."""
    logger.info(f"Starting Telugu PDF generation: complaint_id={complaint_id}, output={filename}")
    return save_html_as_pdf(html_content, filename)


def generate_english_pdf(filename, complaint_id, html_content):
    """Generate English PDF for a complaint from rendered HTML."""
    logger.info(f"Starting English PDF generation: complaint_id={complaint_id}, output={filename}")
    return save_html_as_pdf(html_content, filename)

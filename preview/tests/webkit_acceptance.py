"""Run the generated citizen preview in Playwright WebKit (Linux, not Safari)."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"
with sync_playwright() as p, TemporaryDirectory() as temp:
    browser = p.webkit.launch(headless=True)
    context = browser.new_context(accept_downloads=True, viewport={"width": 1280, "height": 900})
    page = context.new_page()
    requests = []
    context.on("request", lambda r: requests.append((r.method, r.url)))
    # Observe requests without routing blob URLs through Playwright; page CSP blocks external data connections.
    page.goto(BASE + "preview/tests/browser.html?standalone=1", wait_until="load")
    page.wait_for_function("['passed','failed'].includes(document.querySelector('#summary')?.dataset.status)", timeout=60000)
    print(page.locator("#results").inner_text())
    print(page.locator("#summary").inner_text())
    assert page.locator("#summary").get_attribute("data-status") == "passed", "WebKit browser acceptance failed"
    # Use real browser gestures for download behavior, separate from the in-page harness.
    citizen = page.frame_locator("#preview")
    citizen.locator('#nav [data-go="tools"]').click()
    citizen.locator('#view [data-go="tool:image"]').click()
    fixture = citizen.locator("#file")
    png = page.evaluate("""async () => {
        const c = document.createElement('canvas'); c.width = 1600; c.height = 800;
        const x = c.getContext('2d'); x.fillStyle = '#006b60'; x.fillRect(0,0,1600,800);
        const b = await new Promise(r => c.toBlob(r,'image/png'));
        return Array.from(new Uint8Array(await b.arrayBuffer()));
    }""")
    fixture.set_input_files({"name": "synthetic.png", "mimeType": "image/png", "buffer": bytes(png)})
    citizen.locator("#compress").click()
    citizen.locator("#saveimg").wait_for(state="visible")
    with page.expect_download() as download:
        citizen.locator("#saveimg").click()
    jpeg = Path(temp) / download.value.suggested_filename
    download.value.save_as(jpeg)
    raw = jpeg.read_bytes()
    assert raw[:2] == b"\xff\xd8" and raw[-2:] == b"\xff\xd9" and len(raw) > 100
    print("PASS: WebKit actual JPEG download bytes")
    with page.expect_download() as download:
        citizen.locator("#savepdf").click()
    pdf = Path(temp) / download.value.suggested_filename
    download.value.save_as(pdf)
    subprocess.run([sys.executable, "preview/tests/validate_image_pdf.py", str(pdf)], check=True)
    # National referrals now live under Citizen Services, with contextual navigation.
    citizen.locator('#nav .shell-primary [data-go="kirtipur"]').click()
    citizen.locator('#shellTabs [data-go="sewa"]').click()
    citizen.locator('#record-birth').locator('..').locator('summary').click()
    citizen.locator('#prep-birth-0').check()
    with page.expect_download() as download:
        citizen.locator('[data-prep="sewa:birth"]').click()
    checklist = Path(temp) / download.value.suggested_filename
    download.value.save_as(checklist)
    assert "[x] Which office" in checklist.read_text() and "Questions only" in checklist.read_text()
    print("PASS: WebKit actual preparation checklist download")
    citizen.locator("#feedbackNav").click()
    citizen.locator("#rating").select_option("5")
    citizen.locator("#feedbacktext").fill("Synthetic WebKit QA")
    citizen.locator("#prepare").click()
    with page.expect_download() as download:
        citizen.locator("#downloadFeedback").click()
    feedback = Path(temp) / download.value.suggested_filename
    download.value.save_as(feedback)
    assert "Ease: 5/5" in feedback.read_text() and "Synthetic WebKit QA" in feedback.read_text()
    print("PASS: WebKit actual anonymous feedback file")
    for mode in ("merge", "extract", "rotate", "reorder", "remove", "compress"):
        page.evaluate("(mode) => window.prepareEditedPdf(mode)", mode)
        with page.expect_download() as download:
            citizen.locator("#pdfDownload").click()
        download.value.save_as(Path(temp) / download.value.suggested_filename)
    subprocess.run([sys.executable, "preview/tests/validate_edited_pdfs.py", temp], check=True)
    page.evaluate("window.prepareOutcomeSample()")
    with page.expect_download() as download:
        citizen.locator("#impactDownload").click()
    download.value.save_as(Path(temp) / download.value.suggested_filename)
    page.evaluate("window.prepareCorrectionSample()")
    with page.expect_download() as download:
        citizen.locator("#correctionDownload").click()
    download.value.save_as(Path(temp) / download.value.suggested_filename)
    with page.expect_download() as download:
        citizen.locator("#sourceExport").click()
    download.value.save_as(Path(temp) / download.value.suggested_filename)
    page.evaluate("window.prepareKirtipurChecklist()")
    with page.expect_download() as download:
        citizen.locator("#ktDownload").click()
    download.value.save_as(Path(temp) / download.value.suggested_filename)
    subprocess.run([sys.executable, "preview/tests/validate_reports.py", temp], check=True)
    page.evaluate("window.prepareVisitPlan()")
    with page.expect_download() as download:
        citizen.locator("#ktPlanDownload").click()
    download.value.save_as(Path(temp) / download.value.suggested_filename)
    subprocess.run([sys.executable, "preview/tests/validate_visit_plan.py", temp], check=True)
    page.evaluate("window.prepareEvidenceExport()")
    with page.expect_download() as download:
        citizen.locator("#ktEvidenceExport").click()
    download.value.save_as(Path(temp) / download.value.suggested_filename)
    subprocess.run([sys.executable, "preview/tests/validate_evidence_export.py", temp], check=True)
    page.evaluate("window.prepareApplicationWorksheet()")
    with page.expect_download() as download:
        citizen.locator("#ktFormDownload").click()
    download.value.save_as(Path(temp) / download.value.suggested_filename)
    subprocess.run([sys.executable, "preview/tests/validate_application_worksheet.py", temp], check=True)
    page.evaluate("window.prepareMunicipalReview()")
    with page.expect_download() as download:
        citizen.locator("#ktReviewDownload").click()
    download.value.save_as(Path(temp) / download.value.suggested_filename)
    subprocess.run([sys.executable, "preview/tests/validate_review_draft.py", temp], check=True)
    page.evaluate("window.prepareIssueSample()")
    with page.expect_download() as download:
        citizen.locator("#issueDownload").click()
    issue_file = Path(temp) / download.value.suggested_filename
    download.value.save_as(issue_file)
    assert issue_file.name == "janataos-kirtipur-issue-draft.txt"
    issue_text = issue_file.read_text(encoding="utf-8")
    assert "Synthetic pothole at public landmark" in issue_text and "Not submitted" in issue_text and "[ward-8]" in issue_text
    print("PASS: WebKit actual local issue draft download")
    # Tab from a fresh page to the skip link, then activate it.
    page.goto(BASE + "preview/dist/index.html", wait_until="load")
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.classList.contains('skip')"), "Skip link not first tab stop"
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id === 'main'"), "Skip link did not move focus"
    print("PASS: WebKit keyboard skip-link navigation")
    unexpected = [(m,u) for m,u in requests if not u.startswith(BASE) and not u.startswith(("blob:","data:"))]
    writes = [(m,u) for m,u in requests if m not in ("GET","HEAD")]
    assert not unexpected and not writes, (unexpected,writes)
    print("PASS: No external page requests or network writes")
    # Linux WebKit rejects file URL navigation in offline emulation itself.
    # Test file access in a separate context, observing all HTTP(S) requests.
    local=browser.new_context()
    local_requests=[]
    local.on('request',lambda r:local_requests.append(r.url))
    local_page=local.new_page()
    local_page.goto(Path("preview/dist/index.html").resolve().as_uri(),wait_until="load")
    print(local_page.evaluate(Path("preview/tests/local_file.js").read_text()))
    assert not any(u.startswith(('http:','https:')) for u in local_requests),local_requests
    local.close()
    context.close()
    browser.close()

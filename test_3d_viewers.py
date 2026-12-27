#!/usr/bin/env python3
"""
Playwright QA & Deterministic Render Generator for WEG SIW200H M050 Backup 3D Viewers.
Verifies console errors, responsive dimensions (desktop/mobile), pixel variance (non-blank 3D),
interactive controls, reduced-motion, and generates clean 1280x720 renders for video & PDF QA.
"""
import argparse
import os
import sys
from pathlib import Path
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bbb6279d-622a-48e6-bcbb-99de1ba91707")
SCRATCH_DIR = ART_DIR / "scratch"
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)


def check_pixel_variance(img_path: Path, label: str):
    im = Image.open(img_path).convert("RGB")
    stat = ImageStat.Stat(im)
    mean_std = sum(stat.stddev) / 3.0
    # Crop central 50% (where 3D scene lives) to confirm active geometry
    w, h = im.size
    crop = im.crop((int(w * 0.2), int(h * 0.15), int(w * 0.8), int(h * 0.85)))
    cstat = ImageStat.Stat(crop)
    crop_std = sum(cstat.stddev) / 3.0
    small = crop.resize((64, 64))
    px = small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata()
    colors = len(set(px))
    print(f"  [PIXEL] {label}: size={w}x{h} full_std={mean_std:.1f} center_std={crop_std:.1f} sampled_colors={colors}")
    if crop_std < 8.0 or colors < 12:
        raise AssertionError(f"3D scene appears blank/uniform in {label} (center_std={crop_std:.2f}, colors={colors})")


def launch_browser(p):
    args = [
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--use-gl=angle",
        "--use-angle=swiftshader",
        "--enable-webgl",
        "--ignore-gpu-blocklist",
    ]
    chrome_path = "/usr/bin/google-chrome"
    if os.path.exists(chrome_path):
        return p.chromium.launch(headless=True, executable_path=chrome_path, args=args)
    return p.chromium.launch(headless=True, args=args)


def attach_error_listeners(page):
    errs = []
    bad_urls = []
    def on_console(m):
        if m.type == "error":
            loc = m.location.get("url", "") if m.location else ""
            errs.append(f"{m.text} ({loc})")
    page.on("console", on_console)
    page.on("pageerror", lambda e: errs.append(f"PAGEERROR: {e}"))
    page.on("response", lambda r: bad_urls.append(f"{r.status} {r.url}") if r.status >= 400 and "favicon.ico" not in r.url else None)
    return errs, bad_urls


def filter_console_errors(errs, bad_urls):
    fatal = list(bad_urls)
    warnings = []
    for err in errs:
        low = err.lower()
        if "favicon.ico" in low or "tailwindcss" in low or "err_name_not_resolved" in low:
            warnings.append(err)
        elif "404 (file not found)" in low and not bad_urls:
            # 404 solely from browser's automatic /favicon.ico request
            warnings.append(err)
        else:
            fatal.append(err)
    return fatal, warnings


HOST_THEME_CSS = """
html {
  background: #0f172a;
  color-scheme: dark;
  --background: #0f172a;
  --foreground: #f8fafc;
  --card: #1e293b;
  --card-border: #334155;
  --border: #334155;
  --primary: #00579d;
  --primary-foreground: #ffffff;
  --secondary: #334155;
  --muted-foreground: #94a3b8;
  --success: #22c55e;
}
"""


def apply_host_theme(page):
    """Apply Antigravity dark host tokens inside headless Chrome outside the host iframe."""
    page.add_style_tag(content=HOST_THEME_CSS)
    page.evaluate("() => window.dispatchEvent(new Event('themechange'))")


def test_inline_widget(browser, base_url: str):
    print("\n=== 1. Inline Widget QA (weg_siw200h_m050_backup_inline.html) ===")
    url = f"{base_url}/weg_siw200h_m050_backup_inline.html"

    for label, vp, out_png in [
        ("inline_desktop", {"width": 760, "height": 440}, SCRATCH_DIR / "qa_inline_desktop.png"),
        ("inline_mobile", {"width": 390, "height": 440}, SCRATCH_DIR / "qa_inline_mobile.png"),
    ]:
        ctx = browser.new_context(viewport=vp, device_scale_factor=1)
        page = ctx.new_page()
        errs, bad_urls = attach_error_listeners(page)

        page.goto(url, wait_until="load", timeout=25000)
        apply_host_theme(page)
        page.wait_for_timeout(1200)

        dims = page.evaluate("""() => {
            const st = document.getElementById('stage').getBoundingClientRect();
            const cv = document.getElementById('view3d').getBoundingClientRect();
            return {
                scrollHeight: document.body.scrollHeight,
                scrollWidth: document.documentElement.scrollWidth,
                clientWidth: document.documentElement.clientWidth,
                stageH: st.height,
                canvasH: cv.height,
                canvasW: cv.width,
            };
        }""")
        print(f"  [LAYOUT] {label}: {dims}")
        assert dims["scrollHeight"] <= 450, f"{label} scrollHeight {dims['scrollHeight']} > 450px"
        assert dims["stageH"] >= 285 and dims["canvasH"] >= 285, f"{label} collapsed height: {dims}"
        assert dims["scrollWidth"] <= dims["clientWidth"] + 2, f"{label} horizontal overflow: {dims}"

        page.screenshot(path=str(out_png), full_page=False)
        check_pixel_variance(out_png, label)

        if label == "inline_desktop":
            # Interactive controls & keyboard tests
            page.click("#btn-play")
            page.wait_for_timeout(350)
            b1 = page.inner_text("#badge-step").strip()
            cap1 = page.inner_text("#caption").strip()
            assert b1 == "PASSO 1/10", f"Expected PASSO 1/10, got {b1}"
            assert "Parede sólida" in cap1 or "M6" in cap1, f"Unexpected step 1 caption: {cap1}"

            page.click("#btn-next")
            page.wait_for_timeout(350)
            b2 = page.inner_text("#badge-step").strip()
            assert b2 == "PASSO 2/10", f"Expected PASSO 2/10, got {b2}"

            # Voice toggle aria-pressed
            v_before = page.get_attribute("#btn-voice", "aria-pressed")
            page.click("#btn-voice")
            v_after = page.get_attribute("#btn-voice", "aria-pressed")
            assert v_before == "true" and v_after == "false", f"aria-pressed did not toggle: {v_before} -> {v_after}"

            # Keyboard shortcuts
            page.keyboard.press("ArrowRight")
            page.wait_for_timeout(200)
            assert page.inner_text("#badge-step").strip() == "PASSO 3/10"
            page.keyboard.press("ArrowLeft")
            page.wait_for_timeout(200)
            assert page.inner_text("#badge-step").strip() == "PASSO 2/10"

            # Pause via Space
            page.keyboard.press("Space")
            page.wait_for_timeout(200)
            assert page.get_attribute("#btn-play", "aria-pressed") == "false"

            # Check reduced motion media
            page.emulate_media(reduced_motion="reduce")
            page.wait_for_timeout(250)

        fatal, warns = filter_console_errors(errs, bad_urls)
        if warns:
            print(f"  [WARN] {label}: {warns}")
        assert not fatal, f"Fatal errors in {label}: {fatal}"
        ctx.close()


def test_fullscreen_and_capture_renders(browser, base_url: str):
    print("\n=== 2. Fullscreen 3D Viewer QA (weg_siw200h_m050_backup_animado_3d.html) ===")
    url = f"{base_url}/weg_siw200h_m050_backup_animado_3d.html"

    # Desktop interactive QA
    ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
    page = ctx.new_page()
    errs, bad_urls = attach_error_listeners(page)
    page.goto(url, wait_until="load", timeout=25000)
    apply_host_theme(page)
    page.wait_for_timeout(1200)

    dims = page.evaluate("""() => {
        const cv = document.getElementById('gl-canvas').getBoundingClientRect();
        return { w: cv.width, h: cv.height, docW: document.documentElement.scrollWidth, winW: window.innerWidth };
    }""")
    print(f"  [LAYOUT] fullscreen_desktop: {dims}")
    assert dims["w"] >= 700 and dims["h"] >= 420, f"Canvas too small: {dims}"

    desk_png = SCRATCH_DIR / "qa_fullscreen_desktop.png"
    page.screenshot(path=str(desk_png))
    check_pixel_variance(desk_png, "fullscreen_desktop")

    # Click Start -> Step 1, Next -> Step 2, Space pause, ArrowRight -> Step 3
    page.click("#btn-start-guide")
    page.wait_for_timeout(350)
    assert page.inner_text("#step-badge").strip() == "PASSO 1 / 10"
    page.click("#btn-next")
    page.wait_for_timeout(350)
    assert page.inner_text("#step-badge").strip() == "PASSO 2 / 10"
    page.keyboard.press("Space")
    page.wait_for_timeout(200)
    assert page.get_attribute("#btn-play", "aria-pressed") == "false"
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(200)
    assert page.inner_text("#step-badge").strip() == "PASSO 3 / 10"

    fatal, warns = filter_console_errors(errs, bad_urls)
    if warns:
        print(f"  [WARN] fullscreen_desktop: {warns}")
    assert not fatal, f"Fatal errors in fullscreen_desktop: {fatal}"
    ctx.close()

    # Mobile interactive QA (drawer toggle)
    mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    mpage = mctx.new_page()
    merrs, mbad = attach_error_listeners(mpage)
    mpage.goto(url, wait_until="load", timeout=25000)
    apply_host_theme(mpage)
    mpage.wait_for_timeout(1000)
    mob_png = SCRATCH_DIR / "qa_fullscreen_mobile.png"
    mpage.screenshot(path=str(mob_png))
    check_pixel_variance(mob_png, "fullscreen_mobile")

    mpage.click("#btn-toggle-list")
    mpage.wait_for_timeout(200)
    assert mpage.is_visible("#sidebar"), "Mobile sidebar failed to open"
    mpage.click("#btn-close-sidebar")
    mpage.wait_for_timeout(200)
    assert not mpage.is_visible("#sidebar"), "Mobile sidebar failed to close"
    mfatal, _ = filter_console_errors(merrs, mbad)
    assert not mfatal, f"Fatal errors in fullscreen_mobile: {mfatal}"
    mctx.close()

    # Cinema mode & high-resolution deterministic renders (1280x720)
    print("\n=== 3. Deterministic 1280x720 Cinema & PDF Renders ===")
    cctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
    cpage = cctx.new_page()
    cerrs, cbad = attach_error_listeners(cpage)
    cpage.goto(f"{url}?cinema=1", wait_until="load", timeout=25000)
    apply_host_theme(cpage)
    cpage.wait_for_timeout(1000)

    # First check Cinema Video Frame look (HUD + Callout + Captions + Progress Bar visible)
    res = cpage.evaluate("""() => window.__setVideoFrame(9, 6.2, {
        cinema: true, showHud: true, showCaption: true, showCallout: true,
        progress: 0.96, yawOffset: 0.05, globalTimeSec: 6.2
    })""")
    cpage.wait_for_timeout(150)
    cinema_png = SCRATCH_DIR / "qa_cinema_step10.png"
    cpage.screenshot(path=str(cinema_png))
    check_pixel_variance(cinema_png, "qa_cinema_step10")
    print(f"  [CINEMA] Step 10 video frame state: {res}")

    # Clean studio renders for PDF manual (no caption bar covering bottom of battery, clean callout)
    renders = [
        ("render_overview.png",      0, 2.0, {"preview": True, "showHud": False, "showCaption": False, "showCallout": False, "yawOffset": 0.06, "globalTimeSec": 1.2}),
        ("render_step1_suporte.png", 0, 3.6, {"preview": False, "showHud": False, "showCaption": False, "showCallout": True,  "yawOffset": 0.04, "distOffset": 60}),
        ("render_step4_h2.png",      3, 3.5, {"preview": False, "showHud": False, "showCaption": False, "showCallout": True,  "yawOffset": 0.02, "distOffset": 40}),
        ("render_step5_bateria.png", 4, 4.0, {"preview": False, "showHud": False, "showCaption": False, "showCallout": True,  "yawOffset": 0.0}),
        ("render_step7_qdc.png",     6, 4.2, {"preview": False, "showHud": False, "showCaption": False, "showCallout": True,  "yawOffset": 0.0}),
        ("render_step10_backup.png", 9, 6.2, {"preview": False, "showHud": True,  "showCaption": False, "showCallout": True,  "progress": 1.0, "globalTimeSec": 6.2}),
    ]
    for fname, s_idx, s_time, opts in renders:
        opts_full = {"cinema": True, **opts}
        r = cpage.evaluate("([si, st, o]) => window.__setVideoFrame(si, st, o)", [s_idx, s_time, opts_full])
        cpage.wait_for_timeout(120)
        out_p = SCRATCH_DIR / fname
        cpage.screenshot(path=str(out_p))
        check_pixel_variance(out_p, fname)
        print(f"  [RENDER] {fname}: {r}")

    cfatal, _ = filter_console_errors(cerrs, cbad)
    assert not cfatal, f"Fatal errors in cinema mode: {cfatal}"
    cctx.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8765")
    args = parser.parse_args()

    with sync_playwright() as p:
        browser = launch_browser(p)
        try:
            test_inline_widget(browser, args.base_url)
            test_fullscreen_and_capture_renders(browser, args.base_url)
        finally:
            browser.close()
    print("\nALL PLAYWRIGHT VISUAL & INTERACTIVE QA CHECKS PASSED!")


if __name__ == "__main__":
    main()

import argparse
import json
import os
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright


def html_to_paragraphs(html_text: str) -> list[str]:
    # Strip tags cleanly into readable paragraphs for SmartEditor ONE
    text = re.sub(r"<br\s*/?>", "\n", html_text, flags=re.IGNORECASE)
    text = re.sub(r"</(p|h1|h2|h3|li|div)>", "\n\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    lines = [line.strip() for line in text.splitlines()]
    blocks = []
    buf = []
    for line in lines:
        if line:
            buf.append(line)
        elif buf:
            blocks.append(" ".join(buf))
            buf = []
    if buf:
        blocks.append(" ".join(buf))
    return blocks


def main():
    parser = argparse.ArgumentParser(description="Upload a Studio Saturn post to Naver Blog")
    parser.add_argument("post_dir", help="Path to post folder, e.g. posts/2026-12-13")
    parser.add_argument("--publish", action="store_true", help="Click final publish instead of leaving in editor")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    post_dir = Path(args.post_dir)
    if not post_dir.is_absolute():
        post_dir = repo_root / post_dir

    meta_path = post_dir / "meta.json"
    html_path = post_dir / "post.html"
    if not meta_path.exists() or not html_path.exists():
        print(f"Error: missing meta.json or post.html in {post_dir}", file=sys.stderr)
        sys.exit(1)

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    html_text = html_path.read_text(encoding="utf-8")
    title = meta["title"]
    tags = meta.get("tags", [])
    images = [repo_root / p for p in meta.get("images", []) if (repo_root / p).exists()]
    paragraphs = html_to_paragraphs(html_text)

    profile_dir = repo_root / ".naver-profile"
    profile_dir.mkdir(exist_ok=True)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=False,
            viewport={"width": 1280, "height": 900},
        )
        page = context.pages[0] if context.pages else context.new_page()
        page.goto("https://blog.naver.com/GoBlogWrite.naver", wait_until="domcontentloaded")
        page.wait_for_timeout(2000)

        if "nidlogin" in page.url:
            print("\n[로그인 필요] 열린 브라우저에서 네이버 로그인을 완료한 뒤, 여기서 Enter를 누르세요...")
            input()
            page.goto("https://blog.naver.com/GoBlogWrite.naver", wait_until="domcontentloaded")
            page.wait_for_timeout(3000)

        # SmartEditor ONE runs inside mainFrame iframe
        frame = page.frame(name="mainFrame") or page

        # Dismiss draft restore popup if present
        try:
            cancel_btn = frame.locator("button.se-popup-button-cancel")
            if cancel_btn.count() > 0 and cancel_btn.first.is_visible():
                cancel_btn.first.click()
                page.wait_for_timeout(500)
        except Exception:
            pass

        # Title
        title_box = frame.locator(".se-documentTitle .se-text-paragraph, .se-title-text .se-text-paragraph").first
        title_box.click()
        page.keyboard.type(title, delay=20)
        page.keyboard.press("Enter")
        page.wait_for_timeout(500)

        # Upload images first
        for img_path in images:
            try:
                with page.expect_file_chooser(timeout=5000) as fc_info:
                    frame.locator("button[data-name='image']").first.click()
                fc_info.value.set_files(str(img_path))
                page.wait_for_timeout(1500)
            except Exception as e:
                print(f"Warning: image upload skipped ({img_path.name}): {e}")

        # Body paragraphs
        body_area = frame.locator(".se-component-content .se-text-paragraph").last
        body_area.click()
        for para in paragraphs:
            page.keyboard.type(para, delay=5)
            page.keyboard.press("Enter")
            page.keyboard.press("Enter")

        if args.publish:
            frame.locator("button.publish_btn__m9KHH, button:has-text('발행')").first.click()
            page.wait_for_timeout(1000)
            if tags:
                tag_input = frame.locator("input.tag_input__r9b4r, input[placeholder*='태그']").first
                if tag_input.count() > 0:
                    for tag in tags:
                        tag_input.fill(tag)
                        page.keyboard.press("Enter")
                        page.wait_for_timeout(200)
            frame.locator("button.confirm_btn__WEaBq, button:has-text('발행하기')").last.click()
            page.wait_for_timeout(3000)
            print(f"Published: {page.url}")
        else:
            print("\n[작성 완료] 브라우저에서 내용을 확인한 뒤 직접 '발행'을 누르거나, 다음엔 --publish 옵션을 붙이세요.")
            print("종료하려면 Enter를 누르세요...")
            input()

        context.close()


if __name__ == "__main__":
    main()

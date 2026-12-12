import argparse
import html as html_lib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from playwright.sync_api import sync_playwright


class PostBlockParser(HTMLParser):
    """Parse post.html <body> into ordered blocks of rich HTML text and images."""

    def __init__(self):
        super().__init__()
        self.in_body = False
        self.blocks = []
        self.current_tag = None
        self.buf = []
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        tag_l = tag.lower()
        if tag_l == "body":
            self.in_body = True
            return
        if not self.in_body:
            return

        attr_dict = dict(attrs)
        if tag_l == "img":
            self._flush_buf()
            src = attr_dict.get("src", "").strip()
            if src:
                self.blocks.append({"type": "image", "src": src, "alt": attr_dict.get("alt", "")})
            return

        if tag_l in ("h1", "h2", "h3", "p", "div", "ul", "ol") and self.current_tag is None:
            self.current_tag = tag_l
            self.depth = 1
            if tag_l != "div":
                self.buf.append(f"<{tag_l}>")
        elif self.current_tag is not None:
            self.depth += 1
            attr_str = "".join(f' {k}="{html_lib.escape(v)}"' for k, v in attrs if k in ("href",))
            self.buf.append(f"<{tag_l}{attr_str}>")

    def handle_endtag(self, tag):
        tag_l = tag.lower()
        if tag_l == "body":
            self._flush_buf()
            self.in_body = False
            return
        if not self.in_body or self.current_tag is None:
            return

        if not (tag_l == "div" and self.depth == 1):
            self.buf.append(f"</{tag_l}>")
        self.depth -= 1
        if self.depth <= 0:
            self._flush_buf()
            self.current_tag = None
            self.depth = 0

    def handle_data(self, data):
        if self.in_body and self.current_tag is not None:
            self.buf.append(html_lib.escape(data))

    def _flush_buf(self):
        raw = "".join(self.buf).strip()
        self.buf = []
        if raw:
            plain = re.sub(r"<[^>]+>", "", raw).strip()
            if plain:
                self.blocks.append({"type": "html", "html": raw, "text": html_lib.unescape(plain)})


def paste_html_block(page, html_fragment: str, plain_text: str):
    """Copy rich HTML + plain text to clipboard in browser and paste into SmartEditor."""
    ok = page.evaluate(
        """async ({ html, text }) => {
            try {
                const htmlBlob = new Blob([html], { type: 'text/html' });
                const textBlob = new Blob([text], { type: 'text/plain' });
                await navigator.clipboard.write([
                    new ClipboardItem({ 'text/html': htmlBlob, 'text/plain': textBlob })
                ]);
                return true;
            } catch (e) {
                return false;
            }
        }""",
        {"html": html_fragment, "text": plain_text},
    )
    if ok:
        page.keyboard.press("Control+v")
        page.wait_for_timeout(350)
    else:
        page.keyboard.type(plain_text, delay=5)
        page.keyboard.press("Enter")
    page.keyboard.press("Enter")
    page.wait_for_timeout(200)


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

    block_parser = PostBlockParser()
    block_parser.feed(html_text)
    blocks = block_parser.blocks

    # Skip leading <h1> if it duplicates the post title
    if blocks and blocks[0]["type"] == "html" and blocks[0]["html"].startswith("<h1>"):
        blocks = blocks[1:]

    profile_dir = repo_root / ".naver-profile"
    profile_dir.mkdir(exist_ok=True)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=False,
            viewport={"width": 1280, "height": 900},
            permissions=["clipboard-read", "clipboard-write"],
        )
        page = context.pages[0] if context.pages else context.new_page()

        try:
            page.goto("https://blog.naver.com/GoBlogWrite.naver", wait_until="domcontentloaded")
            page.wait_for_timeout(2500)

            if "nidlogin" in page.url:
                print("\n[로그인 필요] 열린 브라우저에서 네이버 로그인을 완료한 뒤, 여기서 Enter를 누르세요...")
                input()
                page.goto("https://blog.naver.com/GoBlogWrite.naver", wait_until="domcontentloaded")
                page.wait_for_timeout(3000)

            frame = page.frame(name="mainFrame") or page

            # Dismiss draft restore popup if present
            try:
                cancel_btn = frame.locator("button.se-popup-button-cancel")
                if cancel_btn.count() > 0 and cancel_btn.first.is_visible():
                    cancel_btn.first.click()
                    page.wait_for_timeout(500)
            except Exception:
                pass

            # Fill title
            title_box = frame.locator(".se-documentTitle .se-text-paragraph, .se-title-text .se-text-paragraph").first
            title_box.click()
            page.keyboard.type(title, delay=15)
            page.keyboard.press("Enter")
            page.wait_for_timeout(500)

            # Focus body area
            body_area = frame.locator(".se-component-content .se-text-paragraph").last
            body_area.click()
            page.wait_for_timeout(300)

            # Insert ordered blocks (rich text + inline images at exact positions)
            for block in blocks:
                if block["type"] == "image":
                    img_path = (post_dir / block["src"]).resolve()
                    if not img_path.exists():
                        img_path = (repo_root / block["src"]).resolve()
                    if not img_path.exists():
                        print(f"Warning: image not found: {block['src']}")
                        continue
                    with page.expect_file_chooser(timeout=8000) as fc_info:
                        frame.locator("button[data-name='image']").first.click()
                    fc_info.value.set_files(str(img_path))
                    page.wait_for_timeout(2500)
                    # Move cursor below inserted image
                    page.keyboard.press("Enter")
                    page.wait_for_timeout(300)
                else:
                    paste_html_block(page, block["html"], block["text"])

            if args.publish:
                frame.locator("button.publish_btn__m9KHH, button:has-text('발행')").first.click()
                page.wait_for_timeout(1200)
                if tags:
                    tag_input = frame.locator("input.tag_input__r9b4r, input[placeholder*='태그']").first
                    if tag_input.count() > 0:
                        for tag in tags:
                            tag_input.fill(tag)
                            page.keyboard.press("Enter")
                            page.wait_for_timeout(200)
                frame.locator("button.confirm_btn__WEaBq, button:has-text('발행하기')").last.click()
                page.wait_for_timeout(3500)
                print(f"Published: {page.url}")
            else:
                print("\n[작성 완료] 브라우저에서 내용을 확인한 뒤 직접 '발행'을 누르거나, 다음엔 --publish 옵션을 붙이세요.")
                print("종료하려면 Enter를 누르세요...")
                input()

        except Exception as e:
            err_shot = repo_root / "debug_last_error.png"
            try:
                page.screenshot(path=str(err_shot))
                print(f"Error screenshot saved to: {err_shot}", file=sys.stderr)
            except Exception:
                pass
            raise e
        finally:
            context.close()


if __name__ == "__main__":
    main()

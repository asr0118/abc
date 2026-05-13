import html
import re
import tkinter as tk
import webbrowser
from tkinter import messagebox
from urllib.error import URLError
from urllib.request import Request, urlopen


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

SECTION_URLS = {
    "정치": "https://news.naver.com/section/100",
    "경제": "https://news.naver.com/section/101",
    "사회": "https://news.naver.com/section/102",
    "생활": "https://news.naver.com/section/103",
    "세계": "https://news.naver.com/section/104",
    "it": "https://news.naver.com/section/105",
}


def fetch_html(url: str, timeout: int = 10) -> str:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "ignore")


def clean_text(raw: str) -> str:
    text = re.sub(r"<[^>]+>", "", raw)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def scrape_naver_news(section: str = "정치", limit: int = 10):
    if section not in SECTION_URLS:
        raise ValueError(f"지원하지 않는 섹션입니다: {section}")
    if limit < 1 or limit > 50:
        raise ValueError("limit은 1~50 사이여야 합니다.")

    html_text = fetch_html(SECTION_URLS[section])

    pattern = re.compile(
        r'<a[^>]+href="(https://n\.news\.naver\.com/mnews/article/[^"]+)"[^>]*>(.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )
    matches = pattern.findall(html_text)

    items = []
    seen = set()
    for link, inner in matches:
        if link in seen:
            continue
        title = clean_text(inner)
        if not title:
            continue
        seen.add(link)
        items.append((title, link))
        if len(items) >= limit:
            break

    if not items:
        raise ValueError("뉴스 제목을 찾지 못했습니다. 페이지 구조가 변경되었을 수 있습니다.")

    return items


class NaverNewsApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("네이버 뉴스 스크래핑 앱")
        self.root.geometry("980x620")

        self.items = []

        top = tk.Frame(root, padx=12, pady=10)
        top.pack(fill="x")

        tk.Label(top, text="섹션", font=("맑은 고딕", 11)).pack(side="left")
        self.section_var = tk.StringVar(value="정치")
        self.section_menu = tk.OptionMenu(top, self.section_var, *SECTION_URLS.keys())
        self.section_menu.config(font=("맑은 고딕", 10))
        self.section_menu.pack(side="left", padx=(6, 12))

        tk.Label(top, text="개수", font=("맑은 고딕", 11)).pack(side="left")
        self.limit_var = tk.StringVar(value="10")
        tk.Entry(top, textvariable=self.limit_var, width=6, font=("맑은 고딕", 11)).pack(
            side="left", padx=(6, 10)
        )

        self.fetch_btn = tk.Button(
            top,
            text="뉴스 가져오기",
            font=("맑은 고딕", 11, "bold"),
            command=self.fetch_news,
        )
        self.fetch_btn.pack(side="left")

        self.status_var = tk.StringVar(value="상태: 대기 중")
        tk.Label(root, textvariable=self.status_var, anchor="w", padx=12, font=("맑은 고딕", 10)).pack(
            fill="x"
        )

        list_frame = tk.Frame(root, padx=12, pady=8)
        list_frame.pack(fill="both", expand=True)

        self.listbox = tk.Listbox(list_frame, font=("맑은 고딕", 10))
        self.listbox.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        self.listbox.bind("<<ListboxSelect>>", self.show_selected_link)
        self.listbox.bind("<Double-Button-1>", self.open_selected_link)

        self.link_var = tk.StringVar(value="선택한 링크: -")
        tk.Label(
            root,
            textvariable=self.link_var,
            anchor="w",
            justify="left",
            wraplength=940,
            padx=12,
            pady=8,
            font=("맑은 고딕", 10),
        ).pack(fill="x")

        tk.Label(
            root,
            text="* 기사 항목을 더블클릭하면 브라우저에서 열립니다.",
            anchor="w",
            padx=12,
            pady=0,
            fg="#555",
            font=("맑은 고딕", 9),
        ).pack(fill="x")

    def fetch_news(self):
        section = self.section_var.get()
        raw_limit = self.limit_var.get().strip()

        try:
            limit = int(raw_limit)
            if limit < 1 or limit > 50:
                raise ValueError
        except ValueError:
            messagebox.showwarning("입력 오류", "개수는 1~50 사이 숫자로 입력해주세요.")
            return

        self.fetch_btn.config(state="disabled", text="가져오는 중...")
        self.status_var.set(f"상태: {section} 뉴스 불러오는 중...")
        self.root.update_idletasks()

        try:
            self.items = scrape_naver_news(section=section, limit=limit)
            self.listbox.delete(0, tk.END)
            for idx, (title, _link) in enumerate(self.items, start=1):
                self.listbox.insert(tk.END, f"{idx:02d}. {title}")
            self.link_var.set("선택한 링크: -")
            self.status_var.set(f"상태: 완료 ({len(self.items)}건)")
        except (URLError, TimeoutError):
            self.status_var.set("상태: 실패")
            messagebox.showerror("네트워크 오류", "네트워크 문제로 뉴스를 가져오지 못했습니다.")
        except ValueError as e:
            self.status_var.set("상태: 실패")
            messagebox.showerror("파싱 오류", str(e))
        except Exception as e:
            self.status_var.set("상태: 실패")
            messagebox.showerror("알 수 없는 오류", str(e))
        finally:
            self.fetch_btn.config(state="normal", text="뉴스 가져오기")

    def show_selected_link(self, _event=None):
        if not self.listbox.curselection():
            return
        idx = self.listbox.curselection()[0]
        if idx < len(self.items):
            _title, link = self.items[idx]
            self.link_var.set(f"선택한 링크: {link}")

    def open_selected_link(self, _event=None):
        if not self.listbox.curselection():
            return
        idx = self.listbox.curselection()[0]
        if idx < len(self.items):
            _title, link = self.items[idx]
            webbrowser.open(link)


def main():
    root = tk.Tk()
    NaverNewsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
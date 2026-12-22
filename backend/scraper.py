import json
import re
import sys

from playwright.sync_api import sync_playwright


class Scraper:
    """Reads attendance from the eCampus student portal."""

    URL = "http://ecampus.hicet.ac.in/ecampus/"
    # The dropdown lists every year twice: I Year, I Year, II Year, II Year, ...
    SEMESTERS = {1: "I Year", 2: "II Year", 3: "III Year", 4: "IV Year"}
    POPUP_TITLE = "Feedback about hostel food"
    CLOSE_BUTTONS = (
        "#fancybox-close, .fancybox-close, #cboxClose, #TB_closeWindowButton, "
        '[class*="close" i], [id*="close" i], [title="Close" i]'
    )
    SEMESTER_BOX = 'select[name="data[TrnStudentAttendance][mst_semester_id]"]'
    # The page shows "Label : value" groups, e.g. Worked(Hrs) : 428
    FIELDS = {
        "working_hours": re.compile(r"worked|working", re.I),
        "attendance_percentage": re.compile(r"%|percent", re.I),
        "academic_year": re.compile(r"academic\s*year", re.I),
    }

    def __init__(self, headless=True):
        self.headless = headless
        self.page = None

    def get_attendance(self, username, password, dob, semester, phase):
        """
        username, password: eCampus login
        dob: "22022006" or "22/02/2006" (day, month, year)
        semester: 1 to 4, which year in the dropdown (3 = III Year)
        phase: 1 or 2, the first or second entry of that year
               (semester=3, phase=2 -> the second "III Year")
        """
        digits = re.sub(r"\D", "", str(dob))
        if len(digits) != 8:
            return {"success": False, "error": "dob must be like 22022006"}
        if semester not in self.SEMESTERS or phase not in (1, 2):
            return {"success": False, "error": "semester must be 1-4 and phase 1 or 2"}
        dob = f"{digits[:2]}/{digits[2:4]}/{digits[4:]}"

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            try:
                self.page = browser.new_page(viewport={"width": 1280, "height": 900})
                self.page.on("dialog", lambda d: d.accept() if d.type == "alert" else d.dismiss())
                self._login(username, password, dob)
                self._close_popup()
                self._open_attendance()
                selected = self._select_semester(semester, phase)
                return {
                    "success": True,
                    "semester": semester,
                    "phase": phase,
                    "selected": selected,
                    **self._extract(),
                }
            except Exception as error:
                return {"success": False, "error": str(error).splitlines()[0]}
            finally:
                browser.close()

    # ---------- login and popup ----------

    def _login(self, username, password, dob):
        self.page.goto(self.URL, wait_until="domcontentloaded")
        form = self.page.locator("form").filter(has_text="Roll No")

        def field(label):
            row = form.locator("tr").filter(has_text=label)
            return row.locator('input:not([type="hidden"])').first

        field("Roll No").fill(username)
        field("Password").fill(password)
        field("Date of Birth").evaluate(
            """(el, value) => {
                el.value = value;
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
            }""",
            dob,
        )
        form.locator(
            'input[type="submit"], input[type="image"], input[type="button"], '
            'button, a:has-text("Login")'
        ).first.click()
        self.page.wait_for_load_state("networkidle")

        if form.is_visible():
            raise RuntimeError("Login failed. Check the username, password and dob")

    def _popup_is_open(self):
        for frame in self.page.frames:
            try:
                if frame.get_by_text(self.POPUP_TITLE).first.is_visible():
                    return True
            except Exception:
                pass  # frame is loading or already gone
        return False

    def _close_popup(self, wait_seconds=6):
        """The popup is optional: wait a little and close it if it shows."""
        for _ in range(wait_seconds):
            if self._popup_is_open():
                break
            self.page.wait_for_timeout(1000)
        else:
            return

        for frame in self.page.frames:
            try:
                for button in frame.locator(self.CLOSE_BUTTONS).all():
                    if button.is_visible():
                        button.click(timeout=2000)
                        self.page.wait_for_timeout(1000)
                        if not self._popup_is_open():
                            return
            except Exception:
                pass  # try the next button or frame

        self.page.keyboard.press("Escape")  # if still open, later clicks go through it

    def _open_attendance(self):
        exact = re.compile(r"^\s*attendance\s*$", re.I)
        for frame in self.page.frames:
            for item in (frame.get_by_role("link", name=exact), frame.get_by_text(exact)):
                if item.count():
                    item.first.dispatch_event("click")
                    return
        raise RuntimeError("Attendance menu not found")

    # ---------- semester selection ----------

    def _find_semester_box(self, seconds=20):
        """Look in every tab and frame, and remember the tab that has the box."""
        first_tab = self.page
        for _ in range(seconds):
            for tab in first_tab.context.pages:
                for frame in tab.frames:
                    try:
                        box = frame.locator(self.SEMESTER_BOX)
                        if box.count():
                            self.page = tab
                            return frame, box
                    except Exception:
                        pass  # frame is still loading
            first_tab.wait_for_timeout(1000)
        raise RuntimeError("Semester selection box not found")

    @staticmethod
    def _read_selection(box):
        return box.evaluate(
            """el => ({
                index: el.selectedIndex,
                label: el.selectedIndex >= 0 ? el.options[el.selectedIndex].text.trim() : '',
                value: el.value
            })"""
        )

    def _find_view_button(self, frame, box):
        """The button that loads the data. Never Reset, Cancel or Clear."""
        buttons = frame.locator("form").filter(has=box).locator(
            'input[type="submit"], input[type="button"], input[type="image"], button'
        ).all()
        fallback = None
        for button in buttons:
            if not button.is_visible():
                continue
            text = (button.get_attribute("value") or button.inner_text() or "").strip()
            if re.search(r"reset|cancel|clear", text, re.I):
                continue
            if re.search(r"view|show|go|search|submit|get", text, re.I):
                return button
            fallback = fallback or button
        return fallback

    def _select_semester(self, semester, phase):
        frame, box = self._find_semester_box()
        labels = [t.strip() for t in box.locator("option").all_inner_texts()]

        # e.g. semester=3, phase=2 -> the 2nd "III Year" in the list
        positions = [i for i, t in enumerate(labels) if t == self.SEMESTERS[semester]]
        if len(positions) < phase:
            raise RuntimeError(f"Dropdown has no entry {phase} for {self.SEMESTERS[semester]}: {labels}")
        target = positions[phase - 1]

        box.select_option(index=target)
        self.page.wait_for_timeout(3000)  # some pages reload as soon as this changes

        try:
            if self._read_selection(box)["index"] != target:  # reload reset it
                box.select_option(index=target)
        except Exception:
            pass  # page is still reloading

        button = self._find_view_button(frame, box)
        if button:
            button.dispatch_event("click")
        self.page.wait_for_load_state("networkidle")
        self.page.wait_for_timeout(5000)

        try:
            selected = self._read_selection(box)
        except Exception:
            selected = {"index": None, "label": "unknown", "value": None}
        selected["expected_index"] = target
        selected["confirmed"] = selected["index"] == target
        return selected

    # ---------- reading the page ----------

    @staticmethod
    def _number(text):
        match = re.search(r"\d+(?:\.\d+)?", text or "")
        if not match:
            return None
        value = float(match.group())
        return int(value) if value.is_integer() else value

    def _read_rows(self):
        rows = []
        for frame in self.page.frames:
            try:
                # one call per frame: the text of every cell in every table row
                rows += frame.evaluate(
                    """() => Array.from(document.querySelectorAll('tr'))
                        .filter(r => !r.querySelector('table'))
                        .map(r => Array.from(r.children)
                            .filter(c => c.matches('th, td'))
                            .map(c => (c.innerText || c.textContent || '').replace(/\\s+/g, ' ').trim()))"""
                )
            except Exception:
                pass  # frame went away
        return [r for r in rows if any(r)]

    @staticmethod
    def _pairs(rows):
        """Turn [label, ':', value, label, ':', value, ...] rows into (label, value) pairs."""
        pairs = []
        for cells in rows:
            for i in range(len(cells) - 2):
                if cells[i + 1] == ":" and cells[i] and len(cells[i]) < 40:
                    pairs.append((cells[i], cells[i + 2]))
        return pairs

    def _extract(self):
        rows = self._read_rows()
        found = {}
        for label, value in self._pairs(rows):
            for key, pattern in self.FIELDS.items():
                if key not in found and value and pattern.search(label):
                    found[key] = value  # the first match wins

        output = {
            "academic_year": found.get("academic_year"),
            "working_hours": self._number(found.get("working_hours")),
            "attendance_percentage": self._number(found.get("attendance_percentage")),
        }
        if output["working_hours"] is None or output["attendance_percentage"] is None:
            # show what the page held (long script text cut short), for fixing the labels
            output["rows"] = [[c[:100] for c in r] for r in rows]
        return output




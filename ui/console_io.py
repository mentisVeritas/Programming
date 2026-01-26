import os
import sys

class ANSIColors:
    """Rangli chiqarish uchun ANSI kodlar"""
    GREEN = '\033[92m'      # Success
    RED = '\033[91m'        # Error/Critical
    YELLOW = '\033[93m'     # Warning/At Risk
    BLUE = '\033[94m'       # Info
    CYAN = '\033[96m'       # Highlight
    MAGENTA = '\033[95m'    # Special
    RESET = '\033[0m'       # Reset
    BOLD = '\033[1m'        # Bold
    
    @staticmethod
    def is_supported():
        """ANSI ranglar qo'llab-quvvatlashini tekshirish"""
        return sys.stdout.isatty() and os.getenv('TERM') != 'dumb'

class ConsoleIO:
    _colors_enabled = ANSIColors.is_supported()

    @staticmethod
    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def show_header(title):
        color = ANSIColors.CYAN if ConsoleIO._colors_enabled else ""
        reset = ANSIColors.RESET if ConsoleIO._colors_enabled else ""
        print("\n" + "═" * 50)
        print(f"{color}║ {title.upper():^46} ║{reset}")
        print("═" * 50)

    @staticmethod
    def show_status(message, status_type="info"):
        """ANSI ranglar bilan chiroyli xabarnomalar"""
        themes = {
            "ok": ("✅ [MUVAFFAQIYAT]", ANSIColors.GREEN),
            "error": ("❌ [XATO]", ANSIColors.RED),
            "info": ("ℹ️ [MA'LUMOT]", ANSIColors.BLUE),
            "warn": ("⚠️ [OGOHLANTIRISH]", ANSIColors.YELLOW),
            "critical": ("🔴 [KRITIK]", ANSIColors.RED + ANSIColors.BOLD)
        }
        
        prefix, color = themes.get(status_type, ("•", ""))
        reset = ANSIColors.RESET if ConsoleIO._colors_enabled else ""
        color_code = color if ConsoleIO._colors_enabled else ""
        
        print(f"\n{color_code}{prefix}{reset} {message}")

    @staticmethod
    def show_message(message):
        """Muvaffaqiyat xabarni ko'rsatadi"""
        ConsoleIO.show_status(message, "ok")

    @staticmethod
    def show_error(message):
        """Xato xabarni ko'rsatadi"""
        ConsoleIO.show_status(message, "error")

    @staticmethod
    def show_warning(message):
        """Ogohlantirish ko'rsatadi"""
        ConsoleIO.show_status(message, "warn")

    @staticmethod
    def show_critical(message):
        """Kritik xabarni ko'rsatadi"""
        ConsoleIO.show_status(message, "critical")

    @staticmethod
    def get_input(prompt):
        return input(f"  > {prompt}: ").strip()

    @staticmethod
    def confirm_action(message="Ishonchingiz komilmi?"):
        """Tasdiqlash talab qiladi (y/n)"""
        while True:
            response = ConsoleIO.get_input(f"{message} (y/n)").lower().strip()
            if response in ['y', 'yes', 'ha', 'ha']:
                return True
            elif response in ['n', 'no', 'yo\'q', 'yoq']:
                return False
            else:
                ConsoleIO.show_error("Iltimos, 'y' yoki 'n' kiriting")

    @staticmethod
    def draw_table(headers, data, highlight_rows=None):
        """Qatorlarni yoritish bilan har qanday kenglikdagi tekis jadval chizadi"""
        if not data:
            print("\n   --- Yozuvlar topilmadi ---")
            return

        # Ustunlar kengligini hisoblaymiz
        widths = [len(h) for h in headers]
        for row in data:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], len(str(cell)))

        # Ajratuvchini chizamiz
        sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

        print("\n" + sep)
        # Sarlavha
        header_color = ANSIColors.CYAN if ConsoleIO._colors_enabled else ""
        reset = ANSIColors.RESET if ConsoleIO._colors_enabled else ""
        head_str = "|" + "|".join(f" {h:<{widths[i]}} " for i, h in enumerate(headers)) + "|"
        print(f"{header_color}{head_str}{reset}")
        print(sep)

        # Ma'lumotlar
        highlight_rows = highlight_rows or []
        for idx, row in enumerate(data):
            row_str = "|" + "|".join(f" {str(cell):<{widths[i]}} " for i, cell in enumerate(row)) + "|"
            
            # Qatorlarni yoritish (masalan, talabalar uchun "At Risk")
            if idx in highlight_rows and ConsoleIO._colors_enabled:
                print(f"{ANSIColors.YELLOW}{row_str}{ANSIColors.RESET}")
            else:
                print(row_str)
        print(sep)

    @staticmethod
    def draw_progress_bar(value, max_value=100, length=20, label=""):
        """Progress bar chizadi [█████-----] 50%"""
        percent = min(100, max(0, (value / max_value) * 100))
        filled_len = int(length * percent // 100)
        bar = "█" * filled_len + "░" * (length - filled_len)
        
        # Foizga qarab rang
        if ConsoleIO._colors_enabled:
            if percent >= 80:
                color = ANSIColors.GREEN
            elif percent >= 60:
                color = ANSIColors.YELLOW
            else:
                color = ANSIColors.RED
            reset = ANSIColors.RESET
        else:
            color = reset = ""
        
        result = f"{label}{color}[{bar}]{reset} {percent:.1f}%"
        return result

    @staticmethod
    def draw_trend(old_avg, new_avg):
        """Trend ko'rsatkichini chizadi (📈/📉/↔️)"""
        if new_avg > old_avg:
            trend = "📈"
            color = ANSIColors.GREEN if ConsoleIO._colors_enabled else ""
        elif new_avg < old_avg:
            trend = "📉"
            color = ANSIColors.RED if ConsoleIO._colors_enabled else ""
        else:
            trend = "↔️"
            color = ANSIColors.YELLOW if ConsoleIO._colors_enabled else ""
        
        reset = ANSIColors.RESET if ConsoleIO._colors_enabled else ""
        return f"{color}{trend}{reset}"

    @staticmethod
    def show_notice_board(announcements):
        """E'lonlar doskasini ko'rsatadi"""
        if not announcements:
            return
        
        color = ANSIColors.YELLOW + ANSIColors.BOLD if ConsoleIO._colors_enabled else ""
        reset = ANSIColors.RESET if ConsoleIO._colors_enabled else ""
        
        print(f"\n{color}{'=' * 60}{reset}")
        elonlar_doskasi = "E'LONLAR DOSKASI"
        print(f"{color}║{elonlar_doskasi:^58}║{reset}")
        print(f"{color}{'=' * 60}{reset}")
        
        for ann in announcements:
            print(f"{color}📢 {ann.message}{reset}")
            print(f"{color}   — {ann.author} ({ann.date}){reset}")
        
        print(f"{color}{'=' * 60}{reset}\n")
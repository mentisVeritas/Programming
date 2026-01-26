import os
import sys

class ANSIColors:
    """ANSI коды для цветного вывода"""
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
        """Проверка поддержки ANSI цветов"""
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
        sys.stdout.flush()  # Принудительный вывод

    @staticmethod
    def show_status(message, status_type="info"):
        """Красивые уведомления с ANSI цветами"""
        themes = {
            "ok": ("✅ [УСПЕХ]", ANSIColors.GREEN),
            "error": ("❌ [ОШИБКА]", ANSIColors.RED),
            "info": ("ℹ️ [ИНФО]", ANSIColors.BLUE),
            "warn": ("⚠️ [ПРЕДУПРЕЖДЕНИЕ]", ANSIColors.YELLOW),
            "critical": ("🔴 [КРИТИЧНО]", ANSIColors.RED + ANSIColors.BOLD)
        }
        
        prefix, color = themes.get(status_type, ("•", ""))
        reset = ANSIColors.RESET if ConsoleIO._colors_enabled else ""
        color_code = color if ConsoleIO._colors_enabled else ""
        
        print(f"\n{color_code}{prefix}{reset} {message}")
        sys.stdout.flush()  # Принудительный вывод статуса

    @staticmethod
    def show_message(message):
        """Показывает сообщение об успехе"""
        ConsoleIO.show_status(message, "ok")

    @staticmethod
    def show_error(message):
        """Показывает сообщение об ошибке"""
        ConsoleIO.show_status(message, "error")

    @staticmethod
    def show_warning(message):
        """Показывает предупреждение"""
        ConsoleIO.show_status(message, "warn")
        sys.stdout.flush()  # Принудительный вывод

    @staticmethod
    def show_critical(message):
        """Показывает критическое сообщение"""
        ConsoleIO.show_status(message, "critical")

    @staticmethod
    def get_input(prompt):
        return input(f"  > {prompt}: ").strip()

    @staticmethod
    def confirm_action(message="Вы уверены?"):
        """Требует подтверждения (y/n) для критических операций"""
        while True:
            response = ConsoleIO.get_input(f"{message} (y/n)").lower().strip()
            if response in ['y', 'yes', 'д', 'да']:
                return True
            elif response in ['n', 'no', 'н', 'нет']:
                return False
            else:
                ConsoleIO.show_error("Пожалуйста, введите 'y' или 'n'")

    @staticmethod
    def draw_table(headers, data, highlight_rows=None):
        """Рисует ровную таблицу любой ширины с поддержкой подсветки строк"""
        if not data:
            print("\n   --- Записи не найдены ---")
            sys.stdout.flush()
            return

        # Вычисляем ширину колонок
        widths = [len(h) for h in headers]
        for row in data:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], len(str(cell)))

        # Рисуем разделитель
        sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

        print("\n" + sep)
        # Заголовок
        header_color = ANSIColors.CYAN if ConsoleIO._colors_enabled else ""
        reset = ANSIColors.RESET if ConsoleIO._colors_enabled else ""
        head_str = "|" + "|".join(f" {h:<{widths[i]}} " for i, h in enumerate(headers)) + "|"
        print(f"{header_color}{head_str}{reset}")
        print(sep)

        # Данные
        highlight_rows = highlight_rows or []
        for idx, row in enumerate(data):
            row_str = "|" + "|".join(f" {str(cell):<{widths[i]}} " for i, cell in enumerate(row)) + "|"
            
            # Подсветка строк (например, для студентов "At Risk")
            if idx in highlight_rows and ConsoleIO._colors_enabled:
                print(f"{ANSIColors.YELLOW}{row_str}{ANSIColors.RESET}")
            else:
                print(row_str)
        print(sep)
        sys.stdout.flush()  # Принудительный вывод таблицы

    @staticmethod
    def draw_progress_bar(value, max_value=100, length=20, label=""):
        """Рисует прогресс-бар [█████-----] 50%"""
        percent = min(100, max(0, (value / max_value) * 100))
        filled_len = int(length * percent // 100)
        bar = "█" * filled_len + "░" * (length - filled_len)
        
        # Цвет в зависимости от процента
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
        """Рисует индикатор тренда (📈/📉/↔️)"""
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
        """Отображает доску объявлений ярким блоком"""
        if not announcements:
            return
        
        color = ANSIColors.YELLOW + ANSIColors.BOLD if ConsoleIO._colors_enabled else ""
        reset = ANSIColors.RESET if ConsoleIO._colors_enabled else ""
        
        print(f"\n{color}{'=' * 60}{reset}")
        print(f"{color}║{'ДОСКА ОБЪЯВЛЕНИЙ':^58}║{reset}")
        print(f"{color}{'=' * 60}{reset}")
        
        for ann in announcements:
            print(f"{color}📢 {ann.message}{reset}")
            print(f"{color}   — {ann.author} ({ann.date}){reset}")
        
        print(f"{color}{'=' * 60}{reset}\n")
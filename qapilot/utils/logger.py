from rich.console import Console
from rich.theme import Theme
from rich.traceback import install

 
install(show_locals=False)


custom_theme = Theme(
    {
        "info": "bold cyan",
        "success": "bold green",
        "error": "bold red",
        "warning": "bold yellow",
        "debug": "dim white",
    }
)

console = Console(theme=custom_theme)


class Logger:
    def info(self, message: str):
        console.print(f"[info]ℹ {message}[/info]")

    def success(self, message: str):
        console.print(f"[success]✔ {message}[/success]")

    def error(self, message: str):
        console.print(f"[error]✖ {message}[/error]")

    def warning(self, message: str):
        console.print(f"[warning]⚠ {message}[/warning]")

    def debug(self, message: str):
        console.print(f"[debug]{message}[/debug]")


# Global logger instance
log = Logger()